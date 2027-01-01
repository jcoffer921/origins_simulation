"""Real places (J2a): the towns, who works where, names, hours, closing and reopening, and the library. See
docs/superpowers/specs/2026-12-31-j2-real-places.md."""
import collections
import contextlib
import dataclasses
import json
import pathlib
import re
import secrets
import shutil
import sqlite3
import tempfile
import unittest

from origin.bench.jobs import change_rules
from origin.config import default_config
from origin.engine import days, places, shifts, workplaces
from origin.engine.clock import DAY, YEAR
from origin.engine.commands import Saves
from origin.engine.occupations import OCCUPATIONS
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.engine.calendar import to_date
from origin.knowledge import developer, player, roster
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.world import lines
from origin.world import places as towns
from origin.world.region import create_world
from tests.helpers import StoreCase, engine, rust_built, same_numbers
from tests.web_case import WebCase

NUMBER = {o.name: o.id for o in OCCUPATIONS.values()}
LIBRARIAN, RETAIL, FOOD, POLICE = (NUMBER[name] for name in (
    "Librarian", "Retail worker", "Food service worker", "Police officer"))
J1 = json.loads(pathlib.Path(__file__).with_name("work_of_j1.json").read_text("utf-8"))
RULES = default_config().work["schedules"]
WHERE = ("SELECT w.id, r.name, k.kind, w.name FROM workplace w JOIN region r ON r.id = w.region_id"
         " JOIN workplace_kind k ON k.workplace_id = w.id ORDER BY w.id")

FIRST = {"Cornerstone Café": "cafe", "Riverside Kitchen": "diner", "Copper Glass": "evening restaurant", "Yesterday's Treasures": "antique shop"}
OPEN_ONLY = {("pharmacy", "Retail worker"), ("farm supply", "Retail worker"), ("bakery", "Retail worker"), ("cafe", "Restaurant manager")}
PLACE_OF = {line.code: line.place for line in lines.read().lines}


def as_j1():
    return dataclasses.replace(default_config(), work=J1)


def never_at_work_while_closed(test, conn) -> set[int]:
    """Checks the posts of OPEN_ONLY, and says which they are."""
    kinds, rules, seen = places.read(conn), shifts.read_rules(conn), set()
    for post, place, occupation, pattern, turn in conn.execute(
            "SELECT p.id, p.workplace_id, p.occupation, s.pattern, s.turn FROM post p JOIN post_shift s ON s.post_id = p.id"):
        if (kinds.kinds[place], OCCUPATIONS[occupation].name) not in OPEN_ONLY:
            continue
        seen.add(post)
        for day in range(7):
            if hours := shifts.slot(rules, pattern, turn, day):
                public = kinds.week(place)[(day + 3) % 7]
                test.assertTrue(public and public[0] <= hours[0] < hours[1] <= public[1], (kinds.kinds[place], pattern, turn, day))
    return seen


class Data(unittest.TestCase):
    def test_the_files_are_good(self):
        plan = towns.read()
        self.assertEqual({town: len(spots) for town, spots in plan.towns.items()},
                         {"Millbrook": 31, "Oakridge": 19, "Fairmont": 9})
        kinds = default_config().work["places"]["kinds"]
        self.assertEqual({spot.kind for spots in plan.towns.values() for spot in spots}, set(kinds))

    def test_a_public_place_has_one_name_and_a_private_one_a_list(self):
        plan, never = towns.read(), default_config().work["demand"]["never_close"]
        for spots in plan.towns.values():
            for spot in spots:
                self.assertEqual(spot.name is not None, spot.kind in never, spot)
                self.assertEqual(spot.kind in plan.names, spot.kind not in never, spot)

    def test_names_that_would_be_refused(self):
        good = {"cafe": ["Bluebird Café", "Red Door Café"]}
        towns.check_names(good)
        for bad in ({"cafe": ["Bluebird Café", "bluebird cafe"]}, {"cafe": ["Bluebird Café"], "diner": ["Bluebird Café"]},
                    {"cafe": [" Bluebird"]}, {"cafe": []}, {"cafe": ["Millbrook Pottery"]}, {"cafe": ["{city} Café"]}):
            with self.assertRaises(towns.PlacesError, msg=bad):
                towns.check_names(bad)

    def test_a_distinctive_name_belongs_to_one_kind_of_place(self):
        for good in ({"cafe": ["Main Street Café"], "diner": ["Main Street Diner"]}, {"bank": ["Crestwood Bank"], "depot": ["Crestwood Depot"]},
                     {"diner": ["Old Mill Diner", "Old Mill Kitchen"]}, {"cafe": ["Red Door Café"], "garage": ["Red Wrench Garage"]}):
            towns.check_names(good)
        for bad in ({"diner": ["Crossroads Diner"], "garage": ["Crossroads Garage"]}, {"diner": ["Old Mill Kitchen"], "bakery": ["The Mill Bakery"]},
                    {"hardware store": ["Red Barn Hardware"], "livestock farm": ["Red Barn Livestock"]}):
            with self.assertRaisesRegex(towns.PlacesError, "belongs to one kind", msg=bad):
                towns.check_names(bad)

    def test_the_first_names_are_in_no_list(self):
        plan = towns.read()
        first = {spot.first: spot.kind for spot in plan.towns["Millbrook"] if spot.first}
        self.assertEqual(first, FIRST)
        self.assertFalse(any(spot.first for town in ("Oakridge", "Fairmont") for spot in plan.towns[town]))
        self.assertFalse(set(first) & {name for names in plan.names.values() for name in names})

    def test_smallest_crews_come_first_and_the_rest_follows_the_proportions(self):
        """Five of one occupation for three places that share it 6 : 3 : 1, with crews of 1, 2 and 1."""
        share = towns.share
        self.assertEqual(share(0, [6, 3, 1], [1, 2, 1]), [0, 0, 0])
        self.assertEqual(share(2, [6, 3, 1], [1, 2, 1]), [1, 1, 0])
        self.assertEqual(share(4, [6, 3, 1], [1, 2, 1]), [1, 2, 1])
        self.assertEqual(share(10, [6, 3, 1], [1, 2, 1]), [6, 3, 1])
        self.assertEqual(sum(share(37, [6.1, 3.3, 1.2], [1, 2, 1])), 37)


class Placed(unittest.TestCase):
    """The same seeds by the recipe of J1 and now."""

    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(temp.cleanup)
        cls.now, cls.then = {}, {}
        for seed in (31, 104):
            for kept, config in ((cls.now, None), (cls.then, as_j1())):
                path = pathlib.Path(temp.name) / f"{seed}-{len(cls.then)}-{config is None}.save"
                create_world(path, seed=seed, social=False, config=config)
                kept[seed] = sqlite3.connect(path)
                cls.addClassCleanup(kept[seed].close)

    def test_nobodys_life_is_different_except_for_where_they_worked(self):
        for seed, now in self.now.items():
            then = self.then[seed]
            for sql in ("SELECT npc_id, started, occupation, grade, experienced_at, senior_at, ended, why FROM job ORDER BY 1, 2",
                        *(f"SELECT * FROM {table} ORDER BY 1, 2" for table in (
                            "education", "proficiency", "worker", "search", "retirement", "belief", "aspiration", "course",
                            "household_means", "npc", "person_name"))):
                self.assertEqual(now.execute(sql).fetchall(), then.execute(sql).fetchall(), sql)

    def test_every_post_is_placed_and_none_is_added(self):
        sql = ("SELECT p.occupation, p.grade, p.holder_id, v.opened_at FROM post p LEFT JOIN vacancy v ON v.post_id = p.id"
               " ORDER BY 1, 2, 3, 4")
        towned = ("SELECT r.name, p.occupation, COUNT(*) FROM post p JOIN workplace w ON w.id = p.workplace_id"
                  " JOIN region r ON r.id = w.region_id GROUP BY 1, 2")
        county = {NUMBER[name] for name in towns.read().county}
        for seed, now in self.now.items():
            then = self.then[seed]
            self.assertEqual(now.execute(sql).fetchall(), then.execute(sql).fetchall())
            a, b = ({(town, o): n for town, o, n in conn.execute(towned) if o not in county} for conn in (now, then))
            moved = {key: a.get(key, 0) - b.get(key, 0) for key in a | b if a.get(key, 0) != b.get(key, 0)}
            self.assertEqual(moved, {("Millbrook", NUMBER["Mechanic"]): -1, ("Fairmont", NUMBER["Mechanic"]): 1})

    def test_everybody_works_where_their_work_is_done(self):
        plan = towns.read()
        for now in self.now.values():
            staff = {}
            for spot, (place, town, kind, _) in zip((s for t in plan.towns.values() for s in t), now.execute(WHERE)):
                self.assertEqual(kind, spot.kind)
                staff[place] = set(spot.staff)
            for table in ("job", "post"):
                for place, occupation in now.execute(f"SELECT workplace_id, occupation FROM {table}"):
                    self.assertIn(occupation, staff[place])

    def test_the_smallest_crews(self):
        for now in self.now.values():
            have = collections.Counter({(kind, o): n for kind, o, n in now.execute(
                "SELECT k.kind, p.occupation, COUNT(*) FROM post p JOIN workplace_kind k ON k.workplace_id = p.workplace_id"
                " GROUP BY 1, 2")})
            for kind, name, least in (("hospital", "Physician", 5), ("hospital", "Nurse", 4), ("hospital", "Paramedic", 4),
                                      ("police headquarters", "Police officer", 4), ("police station", "Police officer", 3),
                                      ("clinic", "Physician", 2), ("clinic", "Nurse", 2), ("pharmacy", "Pharmacist", 2)):
                self.assertGreaterEqual(have[kind, NUMBER[name]], least, (kind, name))
            librarians, = now.execute("SELECT COUNT(*) FROM post WHERE occupation = ?", (LIBRARIAN,)).fetchone()
            self.assertEqual(have["library", LIBRARIAN], librarians)

    def test_moving_to_another_employer_means_another_place_where_there_is_one(self):
        """Somebody who changed jobs without leaving the kind of work stays only where no other place has it."""
        for now in self.now.values():
            places_with = collections.Counter(o for spots in towns.read().towns.values() for spot in spots for o in spot.staff)
            last = {}
            for npc_id, place, occupation in now.execute("SELECT npc_id, workplace_id, occupation FROM job ORDER BY npc_id, started"):
                before, there = last.get(npc_id, (None, None))
                if there == place:
                    self.assertEqual(places_with[before], 1, (npc_id, OCCUPATIONS[before].name))
                last[npc_id] = occupation, place

    def test_public_places_are_the_same_and_private_names_vary(self):
        one, two = (now.execute(WHERE).fetchall() for now in self.now.values())
        never, private = default_config().work["demand"]["never_close"], 0
        for a, b in zip(one, two, strict=True):
            self.assertEqual(a[:3], b[:3])
            if a[2] in never:
                self.assertEqual(a[3], b[3])
            else:
                private += a[3] != b[3]
        self.assertGreater(private, 20)
        for those in (one, two):
            self.assertEqual(len({name for *_, name in those}), len(those))
            self.assertNotIn("{", repr(those))

    def test_a_property_is_not_the_place_that_uses_it(self):
        for now in self.now.values():
            rows = now.execute("SELECT k.workplace_id, k.kind, k.property_id, k.ownership, p.region_id = w.region_id FROM"
                               " workplace_kind k JOIN property p ON p.id = k.property_id JOIN workplace w ON"
                               " w.id = k.workplace_id").fetchall()
            self.assertEqual(len({row[2] for row in rows}), 59)
            for _, kind, _, owner, same in rows:
                self.assertIn(owner, default_config().work["places"]["kinds"][kind]["owners"])
                self.assertTrue(same)

    def test_a_name_never_changes_anything_else(self):
        work = json.loads(json.dumps(default_config().work))
        work["places"]["names"] = {kind: [f"{kind.title()} {n}" for n in range(9)] for kind in towns.read().names}
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
            path = pathlib.Path(temp) / "w.save"
            create_world(path, seed=31, social=False, config=dataclasses.replace(default_config(), work=work))
            with contextlib.closing(sqlite3.connect(path)) as other:
                for table in ("post", "job", "post_shift", "service", "workplace_need", "workplace_kind", "queue"):
                    sql = f"SELECT * FROM {table} ORDER BY 1, 2, 3"
                    self.assertEqual(other.execute(sql).fetchall(), self.now[31].execute(sql).fetchall(), table)

    def test_the_four_first_names_are_in_every_millbrook(self):
        for seed in (31, 32, 33, *range(101, 121)):
            county = towns.names(seed)
            self.assertEqual({name: kind for town, kind, name in county if name in FIRST}, FIRST)
            self.assertEqual({town for town, _, name in county if name in FIRST}, {"Millbrook"})
            self.assertEqual(len({name for *_, name in county}), 59)
        for seed, now in self.now.items():
            self.assertEqual([row[1:] for row in now.execute(WHERE)], towns.names(seed))

    def test_staff_who_serve_have_no_shift_outside_opening_hours(self):
        self.assertGreater(len(never_at_work_while_closed(self, self.now[31])), 10)

    def test_services_follow_the_place(self):
        for now in self.now.values():
            found = collections.defaultdict(set)
            for kind, service in now.execute("SELECT k.kind, s.kind FROM service s JOIN workplace_kind k USING (workplace_id)"):
                found[kind].add(service)
            self.assertEqual(found["police headquarters"], {"Police desk", "Police patrol"})
            self.assertEqual(found["clinic"], {"Consultations", "Clinic nursing", "Reception"})
            self.assertEqual(found["library"], {"Library desk"})
            for office in ("business office", "bank", "law office", "distribution center"):
                self.assertNotIn(office, found)

    def test_hours_follow_the_place(self):
        found = collections.defaultdict(set)
        for now in self.now.values():
            for kind, occupation, pattern in now.execute("SELECT k.kind, p.occupation, s.pattern FROM post p JOIN post_shift s ON"
                                                         " s.post_id = p.id JOIN workplace_kind k USING (workplace_id)"):
                found[kind, OCCUPATIONS[occupation].name].add(pattern)
        for (kind, name), patterns in {
                ("elementary school", "Food service worker"): {"school"}, ("cafe", "Food service worker"): {"early day, any days"},
                ("evening restaurant", "Food service worker"): {"evening, any days"}, ("clinic", "Nurse"): {"standard"},
                ("clinic", "Physician"): {"standard"}, ("pottery shop", "Retail worker"): {"Tuesday to Saturday"},
                ("freight sorting", "Warehouse worker"): {"overnight"}, ("distribution center", "Warehouse worker"): {"early day"},
                ("police station", "Police officer"): {"desk"}, ("elementary school", "Teacher"): {"school"}}.items():
            self.assertEqual(found[kind, name], patterns, (kind, name))
        self.assertEqual(found["diner", "Food service worker"], {"early day, any days", "evening, any days"})
        self.assertLessEqual({"three on, days", "three on, nights"}, found["hospital", "Nurse"])


def closed(conn, seed, now, place, kind="workplace_closed"):
    """What the rule does on one date of one place, right now."""
    rules = json.loads(conn.execute("SELECT settings FROM world_policy").fetchone()[0])["work"]
    return workplaces.step(conn, seed, rules, now, workplaces.Served(conn, rules["demand"]), kind, place)


class Kept(StoreCase):
    """Copies of one new world, without a social life."""
    social, seed = False, 31

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(temp.cleanup)
        cls.kept = pathlib.Path(temp.name) / "start"
        create_world(cls.kept, seed=cls.seed, social=cls.social)

    def world(self):
        path = self.directory / f"{len(list(self.directory.iterdir()))}.save"
        shutil.copyfile(self.kept, path)
        return self.track(open_save(path))

    def those(self, store):
        """kind and town -> workplaces"""
        found = collections.defaultdict(list)
        for place, town, kind, _ in store.conn.execute(WHERE):
            found[kind, town].append(place)
        return found


class Closing(Kept):
    def needs(self, store):
        found = collections.defaultdict(dict)
        for place, occupation, share in store.conn.execute("SELECT workplace_id, occupation, share FROM workplace_need"):
            found[place][occupation] = share
        return found

    def test_public_places_never_close_and_private_ones_may(self):
        store, never = self.world(), default_config().work["demand"]["never_close"]
        rules = json.loads(json.dumps(default_config().work))
        rules["demand"]["closing"] = 2.0  # every place, at its next review
        served = workplaces.Served(store.conn, rules["demand"])
        with store.transaction():
            for place, _, kind, _ in store.conn.execute(WHERE).fetchall():
                posts, = store.conn.execute("SELECT COUNT(*) FROM post WHERE workplace_id = ?", (place,)).fetchone()
                found = workplaces.step(store.conn, store.seed, rules, store.sim_time, served, "workplace_review", place)
                self.assertEqual("closure" in {event[0] for event in found.events}, bool(posts) and kind not in never, kind)

    def test_its_need_goes_to_the_same_kind_in_the_same_town_only(self):
        store, tried = self.world(), 0
        for (kind, town), those in self.those(store).items():
            if len(those) < 2 or kind in default_config().work["demand"]["never_close"]:
                continue
            tried += 1
            before = self.needs(store)
            with store.transaction():
                store.conn.execute("UPDATE workplace SET closing_at = 0 WHERE id = ?", (those[0],))
                found = closed(store.conn, store.seed, store.sim_time, those[0])
            after = self.needs(store)
            self.assertEqual(found.later, [])
            self.assertEqual({p for p in before | after if before.get(p) != after.get(p)}, set(those), (kind, town))
            for occupation, share in before[those[0]].items():
                self.assertEqual(sum(after[p].get(occupation, 0) for p in those),
                                 sum(before[p].get(occupation, 0) for p in those))
        self.assertGreater(tried, 0)

    def test_the_only_one_in_town_waits_and_then_reopens_there(self):
        store, tried = self.world(), 0
        rules = default_config().work
        for (kind, town), those in self.those(store).items():
            if len(those) > 1 or kind in rules["demand"]["never_close"] or not self.needs(store)[those[0]]:
                continue
            old, before, now = those[0], self.needs(store), store.sim_time
            with store.transaction():
                store.conn.execute("UPDATE workplace SET closing_at = 0 WHERE id = ?", (old,))
                found = closed(store.conn, store.seed, now, old)
                self.assertEqual(self.needs(store), before)
                self.assertEqual([one[2:] for one in found.later], [("workplace_missing", old)])
                self.assertEqual(found.later[0][0], now + rules["demand"]["unserved_days"] * DAY)
                names = {row[3] for row in store.conn.execute(WHERE)}
                found = closed(store.conn, store.seed, now, old, "workplace_missing")
            tried += 1
            new, = [row for row in store.conn.execute(WHERE) if row[0] > 59 and row[3] not in names]
            self.assertEqual(new[1:3], (town, kind))
            self.assertNotRegex(new[3], r" \d+$|\{")
            self.assertEqual(*(store.conn.execute("SELECT property_id FROM workplace_kind WHERE workplace_id = ?",
                                                  (place,)).fetchone() for place in (old, new[0])))
            self.assertEqual(*(store.conn.execute("SELECT kind FROM service WHERE workplace_id = ? ORDER BY rank",
                                                  (place,)).fetchall() for place in (old, new[0])))
            likes = rules["schedules"]["by_kind"].get(kind, {})
            for occupation, pattern in store.conn.execute(
                    "SELECT p.occupation, s.pattern FROM post p JOIN post_shift s ON s.post_id = p.id WHERE workplace_id = ?",
                    (new[0],)).fetchall():
                if (name := OCCUPATIONS[occupation].name) in likes:
                    self.assertIn(pattern, likes[name])
            self.assertEqual(len(found.opened), store.conn.execute(
                "SELECT COUNT(*) FROM post WHERE workplace_id = ?", (new[0],)).fetchone()[0])
        self.assertGreater(tried, 15)

    def test_until_then_its_service_is_not_covered(self):
        store = self.world()
        grocery = next(those[0] for (kind, town), those in self.those(store).items() if kind == "general store" and len(those) == 1)
        with store.transaction():
            store.conn.execute("UPDATE workplace SET closing_at = 0 WHERE id = ?", (grocery,))
            store.conn.execute("UPDATE job SET ended = 0, why = 5 WHERE workplace_id = ? AND ended IS NULL", (grocery,))
            store.conn.execute("UPDATE post SET cut_at = 0, holder_id = NULL WHERE workplace_id = ?", (grocery,))
            store.conn.execute("UPDATE world SET sim_time = ?", (30 * DAY,))
        service, = roster.day(days.Days(store.conn), grocery, 5)
        self.assertGreater(service["required"], 0)
        self.assertEqual(service["uncovered"], service["required"])
        self.assertIn("its workplace has closed", {one["reason"] for one in service["intervals"]})
        with store.transaction():
            closed(store.conn, store.seed, 10 * DAY, grocery, "workplace_missing")
            new, = store.conn.execute("SELECT MAX(id) FROM workplace").fetchone()
            store.conn.execute("INSERT INTO event (sim_time, kind, payload) VALUES (?, 'workplace_opened', ?)",
                               (10 * DAY, json.dumps({"workplace": new})))
        rule = days.Days(store.conn)
        self.assertEqual(roster.day(rule, grocery, 9)[0]["uncovered"], service["required"])
        self.assertEqual(roster.day(rule, grocery, 11), [])


    def test_the_exact_second_it_closes(self):
        """A shop that closes at 1:07 PM and 11 seconds has customers up to 1 PM, and nobody the day after."""
        store = self.world()
        shop = next(those[0] for (kind, _), those in self.those(store).items() if kind == "general store")
        store.conn.execute("UPDATE world SET sim_time = ?", (30 * DAY,))
        monday = 18
        open_ = days.Days(store.conn).hours(shop, monday)
        self.assertTrue(open_[0][0] < 52 < open_[-1][1])
        last = monday * DAY + 13 * 3600 + 7 * 60 + 11
        store.conn.execute("UPDATE workplace SET closing_at = ? WHERE id = ?", (last, shop))
        store.conn.execute("UPDATE job SET ended = ?, why = 5 WHERE workplace_id = ? AND ended IS NULL", (last, shop))
        rule = days.Days(store.conn)
        self.assertEqual(rule.hours(shop, monday)[-1][1], 52)
        self.assertEqual(rule.hours(shop, monday + 1), [])
        for npc_id in rule.people:
            for one in rule.day(npc_id, monday) or ():
                self.assertFalse(one.place == shop and one.end > 52)
        store.conn.rollback()


class ManyClosures(Kept):
    """A world where a third of the private places close each year."""

    def played(self, version, step=None, reopen=False):
        with engine(version):
            store = self.world()
            same_numbers(store)
            self.last = store.conn.execute("SELECT MAX(id) FROM post").fetchone()[0]  # of those at the start
            with store.transaction():
                change_rules(store, demand=default_config().work["demand"] | {"closing": 0.35})
            for at in range(step or 900, 901, step or 900):
                advance(store, default_config(), at * DAY)
                if reopen:
                    path = store.path
                    store.close()
                    store = self.track(open_save(path))
            return store

    def test_one_world_and_every_place_is_sound(self):
        one = self.played("python")
        kinds = default_config().work["places"]["kinds"]
        rows = one.conn.execute(WHERE).fetchall()
        self.assertGreater(len(rows), 62)
        self.assertTrue(any(post > self.last for post in never_at_work_while_closed(self, one.conn)))  # opened later
        for name in FIRST:  # also where one of them closed
            self.assertEqual(sum(row[3].startswith(name) for row in rows), 1)
        self.assertEqual(len(rows), one.conn.execute("SELECT COUNT(*) FROM workplace").fetchone()[0])
        self.assertEqual(len({row[3] for row in rows}), len(rows))
        for sector, kind, region, place in one.conn.execute(
                "SELECT w.sector, k.kind, w.region_id = p.region_id, w.closing_at FROM workplace w JOIN workplace_kind k ON"
                " k.workplace_id = w.id JOIN property p ON p.id = k.property_id"):
            self.assertEqual((sector, region), (kinds[kind]["sector"], 1))
            self.assertTrue(place is None or kind not in default_config().work["demand"]["never_close"])
        used = one.conn.execute("SELECT COUNT(*), COUNT(DISTINCT property_id) FROM workplace_kind k JOIN workplace w ON"
                                " w.id = k.workplace_id WHERE closing_at IS NULL").fetchone()
        self.assertEqual(*used)
        self.assertEqual(check_invariants(one), [])
        whole = world_digest(one)
        self.assertEqual(world_digest(self.played("python", 90, True)), whole)
        if rust_built():
            self.assertEqual(world_digest(self.played("rust")), whole)
            self.assertEqual(world_digest(self.played("rust", 180, True)), whole)


class Daily(Kept):
    """Two years and a half of ordinary life."""
    social = True

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        with contextlib.closing(open_save(cls.kept)) as store:
            advance(store, default_config(), 900 * DAY)
        cls.conn = sqlite3.connect(cls.kept)
        cls.addClassCleanup(cls.conn.close)
        cls.rule = days.Days(cls.conn)
        cls.kind = dict(cls.conn.execute("SELECT workplace_id, kind FROM workplace_kind"))
        cls.town = dict(cls.conn.execute("SELECT w.id, r.name FROM workplace w JOIN region r ON r.id = w.region_id"))
        cls.home = dict(cls.conn.execute("SELECT n.id, r.name FROM npc n JOIN region r ON r.id = n.region_id"))
        cls.kinds = default_config().work["places"]["kinds"]
        cls.week = range(844, 851)  # Thursday, April 25, 2028 and on: school days among them
        cls.days = {day: cls.rule.everybody(day) for day in cls.week}

    def stays(self, doing):
        return [(day, npc_id, one) for day, people in self.days.items() for npc_id, stays in people.items()
                for one in stays if one.doing == doing]

    def test_people_shop_in_shops_and_eat_in_restaurants(self):
        for doing, what in ((days.SHOP, "shop"), (days.MEAL, "meal")):
            found = self.stays(doing)
            self.assertGreater(len(found), 100)
            for day, npc_id, one in found:
                kind = self.kinds[self.kind[one.place]]
                self.assertEqual(kind.get("errand"), what)
                self.assertEqual(self.town[one.place], self.home[npc_id])
                first, last = places.week(kind)[(day + 3) % 7]
                self.assertTrue(first <= one.start < one.end <= last)
            self.assertGreater(len({self.kind[one.place] for *_, one in found}), 3)

    def test_pupils_go_to_the_school_for_their_age(self):
        began = dict(self.conn.execute("SELECT npc_id, started FROM education WHERE occupation = 0 AND ended IS NULL"))
        seen = collections.Counter()
        for day, npc_id, one in self.stays(days.SCHOOL):
            year = 2027 - to_date(began[npc_id]).year + 1  # the school year that ends in 2028
            level = "elementary school" if year <= 5 else "middle and high school"
            self.assertEqual(self.kind[one.place], level)
            older = self.home[npc_id] == "Fairmont" and year > 5
            self.assertEqual(self.town[one.place], "Millbrook" if older else self.home[npc_id])
            seen[self.home[npc_id], level] += 1
        self.assertEqual(len(seen), 6)

    def test_small_moments_happen_where_they_fit(self):
        scenes = collections.Counter()
        for number, place, inside, line in self.conn.execute(
                "SELECT e.id, e.place, e.inside, l.code FROM encounter e LEFT JOIN moment_line l ON l.number = e.line WHERE e.place IS NOT NULL"):
            kind = self.kinds[self.kind[place]]
            who = [row[0] for row in self.conn.execute("SELECT npc_id FROM encounter_side WHERE encounter_id = ? AND role < 2", (number,))]
            at, = self.conn.execute("SELECT at FROM encounter WHERE id = ?", (number,)).fetchone()
            together = all(self.conn.execute("SELECT 1 FROM job WHERE npc_id = ? AND workplace_id = ? AND started < ? AND"
                                             " (ended IS NULL OR ended >= ?)", (i, place, at, at)).fetchone() for i in who)
            if not together:
                self.assertIn(kind.get("scene"), ("Business", "Hospitality", "Education"))
            if inside:
                self.assertIn(kind.get("scene"), ("Business", "Hospitality"))
            wants = lines.PLACES.get(PLACE_OF[line], (None,))[0]
            if wants:
                self.assertEqual(kind.get("scene"), wants, (line, self.kind[place]))
            if kind.get("scene") == "Education" and not together:
                for i in who:
                    started, = self.conn.execute("SELECT started FROM education WHERE npc_id = ? AND occupation = 0", (i,)).fetchone()
                    on = to_date(at)
                    year = on.year - (on.month < 9) - to_date(started).year + 1
                    self.assertTrue(kind["grades"][0] <= max(1, year) <= kind["grades"][1])
            scenes[kind.get("scene", "")] += 1
        self.assertGreater(min(scenes[one] for one in ("Business", "Hospitality", "Education", "")), 20)

    def test_nights_go_on_past_midnight_and_over_a_sunday(self):
        freight, = (place for place, kind in self.kind.items() if kind == "freight sorting")
        nights = 0
        for day in range(700, 850):
            tonight = {npc_id for npc_id, stays in self.rule.at_work(freight, day).items() if any(one.end == 96 for one in stays)}
            after = {npc_id for npc_id, stays in self.rule.at_work(freight, day + 1).items() if any(one.start == 0 for one in stays)}
            for npc_id in tonight & after:
                nights += (day + 3) % 7 == 6  # a Sunday
            left = {job.npc for job in self.rule.staff[freight] if job.ended is not None and day * DAY < job.ended < (day + 2) * DAY}
            died = {i for i in tonight if self.rule.people[i][1] is not None}
            self.assertLessEqual(tonight - after - left - died, set())
        self.assertGreater(nights, 10)

    def test_on_sundays_only_what_is_open_on_sundays(self):
        sunday = next(day for day in self.week if (day + 3) % 7 == 6)
        found = {self.kind[place] for place in self.kind if self.rule.hours(place, sunday)}
        self.assertLessEqual({"hospital", "grocery", "diner"}, found)
        self.assertFalse(found & {"library", "bank", "business office", "elementary school", "clinic", "pottery shop"})

    def test_the_library_is_open_only_while_a_librarian_is_there(self):
        library, = (place for place, kind in self.kind.items() if kind == "library")
        came = 0
        for day in range(700, 850):
            there = [(job.npc, one) for job in self.rule.staff[library] if job.occupation == LIBRARIAN
                     for one in self.rule.day(job.npc, day) or () if one.doing == days.WORK and one.place == library]
            hours = self.rule.hours(library, day)
            for start, end in hours:
                self.assertTrue(36 <= start < end <= 76 and (day + 3) % 7 != 6)
                for quarter in range(start, end):
                    self.assertTrue(any(one.start <= quarter < one.end for _, one in there))
            for npc_id, one in self.rule.library(day):
                came += 1
                self.assertEqual(one.place, library)
                self.assertTrue(any(start <= one.start and one.end <= end for start, end in hours))
        self.assertGreater(came, 100)


class Library(Kept):
    seed = 104  # no lack of librarians

    def test_with_none_to_four_librarians(self):
        """Hours of a week with nobody there: 60, 20, 4, 2 and 0. The cleaner and the clerk cannot open it."""
        rules, missing = default_config().work["schedules"], []
        for number in range(5):
            store = self.world()
            library, = self.those(store)["library", "Millbrook"]
            crew = []
            with store.transaction():
                posts = [row[0] for row in store.conn.execute(
                    "SELECT id FROM post WHERE workplace_id = ? AND occupation = ? AND holder_id IS NOT NULL ORDER BY id",
                    (library, LIBRARIAN))]
                other = [row[0] for row in store.conn.execute(
                    "SELECT id FROM post WHERE occupation = ? AND holder_id IS NOT NULL ORDER BY id", (RETAIL,))]
                for trigger, in store.conn.execute("SELECT name FROM sqlite_master WHERE type = 'trigger'").fetchall():
                    store.conn.execute(f"DROP TRIGGER {trigger}")  # this copy is changed by hand
                store.conn.execute("DELETE FROM job WHERE workplace_id = ? AND occupation = ?", (library, LIBRARIAN))
                store.conn.execute("DELETE FROM post_shift WHERE post_id IN (SELECT id FROM post WHERE workplace_id = ?"
                                   " AND occupation = ?)", (library, LIBRARIAN))
                store.conn.execute("UPDATE post SET cut_at = -1, holder_id = NULL WHERE workplace_id = ? AND occupation = ?",
                                   (library, LIBRARIAN))
                self.assertGreater(len(other), 4)
                for post in other[:number]:  # librarians by hand, with the hours the rule gives them
                    crew.append(shifts.choose(rules, LIBRARIAN, "library", ["Library desk"], crew)[0])
                    store.conn.execute("UPDATE post SET workplace_id = ?, occupation = ? WHERE id = ?", (library, LIBRARIAN, post))
                    store.conn.execute("UPDATE job SET workplace_id = ?, occupation = ? WHERE post_id = ? AND ended IS NULL",
                                       (library, LIBRARIAN, post))
                    store.conn.execute("INSERT INTO proficiency SELECT holder_id, ?, 1, 0, 1 FROM post WHERE id = ?",
                                       (LIBRARIAN, post))
                    store.conn.execute("DELETE FROM post_shift WHERE post_id = ?", (post,))
                    store.conn.execute("INSERT INTO post_shift VALUES (?, 0, ?, ?, ?)", (post, *crew[-1]))
                store.conn.execute("UPDATE world SET sim_time = ?", (40 * DAY,))
            self.assertLessEqual(len(posts), 9)
            rule = days.Days(store.conn)
            monday = 18  # January 19, 2026
            open_ = [sum(b - a for a, b in rule.hours(library, monday + day)) for day in range(7)]
            self.assertEqual(open_[6], 0)
            missing.append(60 - sum(open_) / 4)
            uncovered = sum(service["uncovered"] for day in range(7) for service in roster.day(rule, library, monday + day)
                            if service["service"] == "Library desk")
            self.assertEqual(uncovered / 4, missing[-1])
            if not number:
                self.assertEqual(sum(len(rule.library(monday + day)) for day in range(7)), 0)
        self.assertEqual(missing, [60, 20, 4, 2, 0])


class Pages(WebCase):
    def world(self):
        saves = Saves(self.directory)
        saves.advance("home", secrets.token_hex(16), saves.status("home")["revision"], months=3)
        return saves.path("home")

    def test_the_developer_page_shows_every_place_and_what_it_lacks(self):
        with contextlib.closing(sqlite3.connect(self.world())) as conn:
            county = developer.towns(player.PlayerView(conn))
            staff = dict(conn.execute("SELECT workplace_id, COUNT(holder_id) FROM post GROUP BY 1"))
            names = dict(conn.execute("SELECT name, id FROM workplace"))
        self.assertEqual([len(one["places"]) for one in county["towns"]], [31, 19, 9])
        lacking = 0
        for town in county["towns"]:
            for place in town["places"]:
                number = staff.get(names[place["name"]], 0)
                self.assertEqual((place["employees"], place["size"]), (number, places.size(number)))
                self.assertEqual(place["posts"] - place["empty"], number)
                self.assertEqual(sum(row["held"] for row in place["occupations"]), number)
                lacking += any(row["missing"] for row in place["services"])
        self.assertGreater(lacking, 0)
        self.serve(developer=True)
        self.assertIn("/w/home/dev/towns", self.get("/w/home/dev")[1])
        status, page = self.get("/w/home/dev/towns")
        self.assertEqual((status, page.count('class="place"')), (200, 59))
        for words in ("DEVELOPER VIEW", "Crestwood County Hospital", "Millbrook Public Library", "government"):
            self.assertIn(words, page)

    def test_a_player_gets_no_such_page_and_learns_none_of_it(self):
        path = self.world()
        with contextlib.closing(open_save(path)) as store:
            before = world_digest(store)
        self.serve()
        self.assertEqual(self.get("/w/home/dev/towns")[0], 404)
        read = [re.sub(r'value="[0-9a-f]{32}"', "", self.get(page)[1]) for page in ("/w/home", "/w/home/people", "/w/home/notices", "/w/home")]
        self.assertEqual(read[0], read[-1])
        for page in read:
            for words in ("dev/towns", "Micro", "No staff", "individual", "property", "uncovered"):
                self.assertNotIn(words, page)
        with contextlib.closing(open_save(path)) as store:
            self.assertEqual(world_digest(store), before)

    def test_a_world_from_before_says_so(self):
        create_world(self.directory / "old.save", seed=5, config=as_j1())
        self.serve(developer=True)
        self.assertIn("made before", self.get("/w/old/dev/towns")[1])


class Size(unittest.TestCase):
    def test_labels(self):
        for number, label in ((0, "No staff"), (1, "Micro"), (3, "Micro"), (4, "Small"), (8, "Small"), (9, "Medium"),
                              (20, "Medium"), (21, "Large"), (40, "Large"), (41, "Major"), (500, "Major")):
            self.assertEqual(places.size(number), label)


if __name__ == "__main__":
    unittest.main()
