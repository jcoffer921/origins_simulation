"""Hours saved with each post, essential services and their crews (J1). See
docs/superpowers/specs/2026-12-31-finish-jobs.md."""
import contextlib
import dataclasses
import hashlib
import itertools
import json
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from unittest import mock

from origin.config import default_config
from origin.engine import days, shifts, workplaces
from origin.engine.clock import DAY, YEAR
from origin.engine.occupations import OCCUPATIONS
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.knowledge import player, roster
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.world import places as towns
from origin.world.region import create_world
from tests.helpers import StoreCase, engine
from tests.test_social import VERSIONS

RULES = default_config().work["schedules"]
POLICE, FIRE, RETAIL, CLERK, PHYSICIAN, CLEANER = 11, 12, 31, 34, 1, 32
ELECTRICIAN, PLUMBER = (next(o.id for o in OCCUPATIONS.values() if o.name == name)
                        for name in ("Electrician", "Plumber"))
NAMES = ("Early morning", "Early day", "Standard day", "School day", "Afternoon", "Evening", "Overnight",
         "Rotating", "Flexible")


FIRST_BUILT = "5e1d6b74bb058704e2e9545c9d7a7077ce88fb0c5a0ad5089b3e257e555627fd"
SECOND_BUILT = "2257356f29d0692477f38454708f921712ff89f6e5e7d13df19f5764a77be0eb"
ACCEPTED = "53e0f29f8a4cbf20558467701f214fde7a282b547f5863a99b15968b23da1155"
J1 = json.loads(pathlib.Path(__file__).with_name("work_of_j1.json").read_text("utf-8"))  # as accepted, 7a164a4

FIRST_PLACES = "a45f3c3d0839b7ecde5d8b0a7b892d0fe3db7115713688abd6fce5bf0cc71ea9"


def mark(conn) -> str:
    """Everything the job market saved."""
    found = hashlib.sha256()
    for table in ("post", "post_shift", "service", "workplace", "workplace_size", "staffing_choice", "vacancy",
                  "job", "search", "worker", "workplace_need", "workplace_level", "education", "retirement"):
        for row in sorted(map(repr, conn.execute(f"SELECT * FROM {table}"))):
            found.update(f"{table} {row}".encode())
    return found.hexdigest()


def hours(name, turn=0, span=84):
    """Worked in an average week."""
    cycle = RULES["patterns"][name]["cycle"]
    return 7 / 4 * sum(one[1] - one[0] for one in cycle if one) / len(cycle)


def as_accepted():
    """What makes a world as J1 did."""
    return dataclasses.replace(default_config(), work=J1)


def as_second_built() -> dict:
    """The rules of work of a world made with the owner's first six changes (preset 16)."""
    work = json.loads(json.dumps(J1))
    work["demand"]["never_close"] = ["Public safety"]
    work["schedules"].pop("in_rank", None)
    return work


def as_first_built() -> dict:
    """The rules of work of a world made by the first version of J1 (preset 15)."""
    work = as_second_built()
    del work["demand"]["never_close"]
    for service in work["schedules"]["services"].values():
        service.pop("starting_posts", None)
        service.pop("call_weeks", None)
    for name, words in (("three on, nights", "{0}, three days on, three days off"),
                        ("every other night", "{0}, every other day")):
        work["schedules"]["patterns"][name]["words"] = words
    return work


class Patterns(unittest.TestCase):
    def test_the_nine_schedules_are_there(self):
        self.assertEqual({one["schedule"] for one in RULES["patterns"].values()}, set(NAMES))

    def test_ordinary_jobs_have_forty_hours_and_essential_ones_more(self):
        essential = {"Physician", "Nurse", "Paramedic", "Pharmacist", "Police officer"}
        for occupation in OCCUPATIONS.values():
            for size in ("main", "small"):
                for name in shifts.options(RULES, occupation.id, size):
                    if RULES["patterns"][name]["schedule"] == "Flexible":
                        continue
                    if occupation.name in essential:
                        self.assertTrue(40 < hours(name) <= 45, (occupation.name, name))
                    elif occupation.name != "Firefighter":
                        self.assertEqual(hours(name), 40, (occupation.name, name))
        self.assertEqual(hours("three on, days"), 42)
        self.assertEqual(hours("every other day"), 42)

    def test_nobody_begins_again_within_eleven_hours(self):
        for name, one in RULES["patterns"].items():
            cycle, early = one["cycle"], int(one.get("relief", False))
            begins = [(day * 96 + slot[0] - early, day * 96 + slot[1])
                      for day, slot in enumerate(cycle * 2) if slot]
            for (_, end), (start, _) in zip(begins, begins[1:]):
                self.assertGreaterEqual(start - end, 11 * 4, name)

    def test_every_cycle_fits_the_span_that_is_compared(self):
        for one in RULES["patterns"].values():
            self.assertEqual(shifts.SPAN % len(one["cycle"]), 0)

    def test_words(self):
        for name, turn, words in (
                ("standard", 0, "9 AM to 5 PM, Monday to Friday"),
                ("three on, days", 0, "7 AM to 7 PM, three days on, three days off"),
                ("every other night", 0, "7 PM to 7 AM the next day, every other night"),
                ("school", 0, "7:30 AM to 3:30 PM, school days"),
                ("standard, any days", 1, "9 AM to 5 PM, Tuesday to Saturday"),
                ("standard, any days", 3, "9 AM to 5 PM, Thursday to Monday"),
                ("three on, nights", 0, "7 PM to 7 AM the next day, three nights on, three nights off"),
                ("every other day", 1, "7 AM to 7 PM, every other day"),
                ("desk", 0, "Rotating: 7 AM to 4 PM, then 2 PM to 11 PM, then a day off"),
                ("flexible", 0, "Flexible: 8 hours between 7 AM and 7 PM, Monday to Friday")):
            self.assertEqual(shifts.words(RULES, POLICE, name, turn, None), words)

    def test_how_often_somebody_is_on_call_follows_the_service(self):
        day = "7 AM to 3 PM, Monday to Friday, and on call "
        for occupation, words in ((FIRE, "every other week"), (ELECTRICIAN, "one week in four"),
                                  (PLUMBER, "one week in four")):
            self.assertEqual(shifts.words(RULES, occupation, "early day", 0, 1), day + words)
        # A world made before that was saved with the service keeps one week in four.
        self.assertEqual(shifts.words(as_first_built()["schedules"], FIRE, "early day", 0, 1),
                         day + "one week in four")


class Services(StoreCase):
    """By sector, in a world of J1. tests/test_places.py has those by the kind of place."""

    def world(self):
        path = self.directory / "w.save"
        create_world(path, seed=32, config=as_accepted())
        return self.track(open_save(path)).conn

    def test_emergencies_come_before_consultations_and_where_the_doctors_are(self):
        conn = self.world()
        kinds = [shifts.services_of(conn, place) for place, in conn.execute(
            "SELECT id FROM workplace WHERE sector = 'Healthcare' ORDER BY id")]
        first = next(those for those in kinds if "Emergency doctor" in those)
        self.assertLess(first.index("Emergency doctor"), first.index("Consultations"))
        self.assertEqual(sum("Emergency doctor" in those for those in kinds), 1)
        doctors = dict(conn.execute("SELECT workplace_id, COUNT(*) FROM post WHERE occupation = ? GROUP BY 1", (PHYSICIAN,)))
        place, = conn.execute("SELECT workplace_id FROM service WHERE kind = 'Emergency doctor'").fetchone()
        self.assertEqual(doctors[place], max(doctors.values()))

    def test_what_only_one_did_for_the_county_goes_on_when_it_closes(self):
        conn, rules = self.world(), J1["schedules"]
        main, small = [row[0] for row in conn.execute("SELECT id FROM workplace WHERE sector = 'Public safety' ORDER BY id")]
        shifts.pass_on(conn, rules, main, [small], 5 * DAY)
        self.assertEqual(shifts.services_of(conn, small)[:2], ["Police desk", "Police patrol"])
        self.assertIn("Police day desk", shifts.services_of(conn, small))
        self.assertEqual(shifts.size_of(conn, small), "main")  # so its next posts can have nights


class Choosing(unittest.TestCase):
    """The rule alone: who covers what, by posts."""

    def crew(self, occupation, kinds, number, size="main"):
        found = []
        for _ in range(number):
            found.append(shifts.choose(RULES, occupation, size, kinds, found)[0])
        return found

    def test_four_posts_cover_one_seat_at_all_hours_and_eight_cover_two(self):
        for number, kinds in ((4, ["Police desk"]), (8, ["Police desk", "Police patrol"])):
            crew = self.crew(POLICE, kinds, number)
            self.assertEqual(shifts.missing(RULES, POLICE, kinds, crew), 0)
            self.assertGreater(shifts.missing(RULES, POLICE, kinds, crew[:-1]), 0)
        self.assertEqual({one.pattern.split(",")[0] for one in crew}, {"three on", "every other day", "every other night"})

    def test_three_cover_the_smaller_desk_every_day(self):
        crew = self.crew(POLICE, ["Police day desk"], 3, "small")
        self.assertEqual(shifts.missing(RULES, POLICE, ["Police day desk"], crew), 0)

    def test_the_post_whose_hours_others_have_too_costs_nothing(self):
        crew = self.crew(POLICE, ["Police desk"], 5)
        lost = shifts.losses(RULES, POLICE, ["Police desk"], crew)
        self.assertEqual(min(lost), (0,))
        self.assertGreater(max(lost), (0,))
        self.assertEqual(shifts.losses(RULES, CLEANER, [], self.crew(CLEANER, [], 3)), [(), (), ()])

    def test_a_gap_is_filled_by_the_next_post(self):
        crew = self.crew(POLICE, ["Police desk"], 4)
        for gone in range(4):
            left = crew[:gone] + crew[gone + 1:]
            new, gain = shifts.choose(RULES, POLICE, "main", ["Police desk"], left)
            self.assertEqual((new.pattern, new.turn), (crew[gone].pattern, crew[gone].turn))
            self.assertEqual(gain, 42)  # hours a week

    def test_hours_go_to_the_services_in_their_rank(self):
        """The desk before the patrol, and emergencies before consultations. The first physician gets
        the long weekdays, which cover more hours than any other pattern, so it takes five."""
        for occupation, kinds, expected in (
                (POLICE, ["Police desk", "Police patrol"], [126, 84, 42, 0, 0, 0, 0, 0]),
                (PHYSICIAN, ["Emergency doctor", "Consultations"], [123, 81, 39, 19.5, 0, 0, 0, 0])):
            found = [shifts.missing_each(RULES, occupation, kinds, self.crew(occupation, kinds, number))
                     for number in range(1, 9)]
            self.assertEqual([one[0] for one in found], expected, kinds)
            self.assertEqual(found[-1], [0, 0], kinds)

    def test_a_desk_first_leaves_no_more_open_than_before(self):
        kinds, before = ["Police desk", "Police patrol"], as_second_built()["schedules"]
        then = []
        for number in range(1, 9):
            then.append(shifts.choose(before, POLICE, "main", kinds, then)[0])
            now = self.crew(POLICE, kinds, number)
            self.assertLessEqual(shifts.missing(RULES, POLICE, kinds, now),
                                 shifts.missing(before, POLICE, kinds, then), number)
            if number == 4:  # what the first version left open
                self.assertEqual(shifts.missing_each(before, POLICE, kinds, then)[0], 56)

    def test_a_cut_from_five_to_four_leaves_the_desk_covered_whenever_five_cover_it(self):
        """Whatever hours the five have, and however they came to have them."""
        kinds = ["Police desk", "Police patrol"]
        every = [shifts.Shift(name, turn) for name in shifts.options(RULES, POLICE, "main")
                 for turn in RULES["patterns"][name]["turns"]]
        seen = 0
        for crew in itertools.combinations_with_replacement(every, 5):
            if shifts.missing_each(RULES, POLICE, kinds, list(crew))[0]:
                continue
            seen += 1
            lost = shifts.losses(RULES, POLICE, kinds, list(crew))
            for number, one in enumerate(lost):
                if one == min(lost):  # any of them may go
                    left = list(crew[:number] + crew[number + 1:])
                    self.assertEqual(shifts.missing_each(RULES, POLICE, kinds, left)[0], 0, crew)
        self.assertGreater(seen, 20)

    def test_flexible_hours_never_count(self):
        self.assertEqual(shifts.mask(RULES, "flexible", 0), 0)

    def test_people_on_call_take_different_weeks(self):
        crew = self.crew(FIRE, ["Fire call-out"], 5, "small")
        self.assertEqual([one.call for one in crew], [0, 1, 0, 1, 0])
        self.assertEqual(shifts.losses(RULES, FIRE, ["Fire call-out"], crew[:2]), [(0, 84), (0, 84)])
        self.assertEqual(shifts.losses(RULES, FIRE, ["Fire call-out"], crew[:3]), [(0, 0), (0, 84), (0, 0)])
        crew = self.crew(ELECTRICIAN, ["Emergency repairs"], 5)
        self.assertEqual([one.call for one in crew], [0, 1, 2, 3, 0])
        self.assertEqual(shifts.losses(RULES, ELECTRICIAN, ["Emergency repairs"], crew),
                         [(0, 0), (0, 42), (0, 42), (0, 42), (0, 0)])


class NewWorlds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(temp.cleanup)
        cls.folder = pathlib.Path(temp.name)
        cls.fresh = cls.folder / "fresh.save"
        create_world(cls.fresh, seed=5)
        cls.path = cls.folder / "w.save"
        create_world(cls.path, seed=5)
        store = open_save(cls.path)
        advance(store, default_config(), 3 * YEAR)
        cls.problems = check_invariants(store)
        store.close()
        cls.conn = sqlite3.connect(cls.path)
        cls.addClassCleanup(cls.conn.close)
        cls.rule = days.Days(cls.conn)

    def find(self, sql, *values):
        return self.conn.execute(sql, values).fetchall()

    def test_every_post_has_hours_and_keeps_them(self):
        self.assertEqual(self.problems, [])
        self.assertEqual(self.find("SELECT COUNT(*) FROM post"), self.find("SELECT COUNT(*) FROM post_shift"))
        self.assertGreater(self.find("SELECT COUNT(*) FROM post WHERE since > 0")[0][0], 10)
        with contextlib.closing(sqlite3.connect(self.fresh)) as fresh:
            before = fresh.execute("SELECT * FROM post_shift ORDER BY post_id").fetchall()
        self.assertEqual(before, self.find("SELECT * FROM post_shift ORDER BY post_id")[:len(before)])
        for sql in ("UPDATE post_shift SET turn = 1", "DELETE FROM post_shift"):
            with self.assertRaises(sqlite3.IntegrityError):
                self.conn.execute(sql)

    def test_the_towns_and_what_is_covered_where(self):
        self.assertEqual(self.find("SELECT r.name, COUNT(*) FROM npc n JOIN region r ON r.id = n.region_id"
                                   " GROUP BY r.id ORDER BY 2 DESC"),
                         [("Millbrook", 1100), ("Oakridge", 600), ("Fairmont", 300)])
        with contextlib.closing(sqlite3.connect(self.fresh)) as fresh:
            found = {}
            for town, sector, kind in fresh.execute(
                    "SELECT r.name, w.sector, s.kind FROM service s JOIN workplace w ON w.id = s.workplace_id"
                    " JOIN region r ON r.id = w.region_id"):
                found.setdefault((town, sector), set()).add(kind)
            sectors = {town: {row[0] for row in fresh.execute(
                "SELECT sector FROM workplace w JOIN region r ON r.id = w.region_id WHERE r.name = ?", (town,))}
                for town in ("Oakridge", "Fairmont")}
            self.assertTrue(fresh.execute(  # somebody can sit at a clinic's reception
                "SELECT 1 FROM post p JOIN workplace w ON w.id = p.workplace_id"
                " WHERE w.sector = 'Healthcare' AND p.occupation = ?", (CLERK,)).fetchone())
        self.assertEqual(found["Millbrook", "Public safety"], {"Police desk", "Police patrol", "Fire crew"})
        self.assertEqual(found["Oakridge", "Public safety"], {"Police day desk", "Fire call-out"})
        self.assertNotIn(("Fairmont", "Public safety"), found)  # served by the others
        self.assertIn("Agriculture", sectors["Fairmont"])
        self.assertNotIn("Agriculture", sectors["Oakridge"])

    def test_days_follow_the_saved_hours(self):
        last = self.find("SELECT sim_time / 86400 FROM world")[0][0] - 1
        saved = {row[0]: row[1:3] for row in self.find("SELECT post_id, pattern, turn FROM post_shift")}
        seen = set()
        for day in range(last - 14, last):
            for place in self.rule.workplaces(day):
                for npc_id in self.rule._employed(place, day):
                    for job in self.rule.jobs[npc_id]:
                        if job.place != place or job.ended is not None or job.started > (day - 2) * DAY:
                            continue
                        name, turn = saved[job.post]
                        slot = shifts.slot(self.rule.schedules, name, turn, day)
                        found = self.rule._pattern(job, day)
                        kind = self.rule.schedules["patterns"][name]
                        if kind["schedule"] == "Flexible":
                            self.assertTrue(found is None or 28 <= found[0] and found[1] <= 76
                                            and found[1] - found[0] == 32)
                        elif slot is None or kind.get("school") and not days.is_school_day(day):
                            self.assertIsNone(found)
                        else:  # the next shift is there a quarter of an hour before
                            self.assertEqual(found, (slot[0] - bool(kind.get("relief")), slot[1]))
                        seen.add(kind["schedule"])
        self.assertGreater(len(seen), 6)

    def test_a_colleague_who_leaves_changes_nobody_elses_hours(self):
        place, = self.find("SELECT id FROM workplace WHERE sector = 'Healthcare' AND closing_at IS NULL")[0]
        day = self.rule.now // DAY - 5
        copy = self.folder / "left.save"
        with contextlib.closing(sqlite3.connect(copy)) as other:
            self.conn.backup(other)
            gone, = other.execute("SELECT npc_id FROM job WHERE workplace_id = ? AND ended IS NULL"
                                  " ORDER BY started LIMIT 1", (place,)).fetchone()
            other.execute("UPDATE job SET ended = ?, why = 3 WHERE npc_id = ? AND ended IS NULL",
                          ((day - 2) * DAY, gone))
            other.commit()
            after = days.Days(other)
            for npc_id in set(self.rule._employed(place, day)) - {gone}:
                self.assertEqual(after._duties(npc_id, day), self.rule._duties(npc_id, day))

    def test_a_notice_says_the_hours_of_its_post(self):
        view = player.PlayerView(self.conn)
        found = view.notices()["notices"]
        self.assertTrue(found)
        self.assertTrue(all(one["hours"] for one in found))
        text = repr(found)
        for inner in ("three on, days", "turn", "Police desk"):
            self.assertNotIn(inner, text)

    def test_the_review_finds_who_is_there_and_what_is_missing(self):
        day = self.rule.now // DAY - 3
        found = [service for place, in self.find("SELECT DISTINCT workplace_id FROM service s JOIN workplace w"
                                                " ON w.id = s.workplace_id WHERE w.closing_at IS NULL")
                 for service in roster.day(self.rule, place, day)]
        self.assertTrue(found)
        for service in found:
            covered = 0
            for one, two in zip(service["intervals"], service["intervals"][1:]):
                self.assertLessEqual(one["to"], two["from"])
            for one in service["intervals"]:
                covered += one["to"] - one["from"]
                for occupation, there in one["crew"].items():
                    self.assertEqual(len(set(there)), len(there))
                self.assertEqual(bool(one["missing"]), one["reason"] is not None)
            self.assertEqual(covered, service["required"])


class PublicSafety(StoreCase):
    def starting(self, path) -> dict:
        with contextlib.closing(sqlite3.connect(path)) as conn:
            return dict(conn.execute(
                "SELECT r.name, COUNT(*) FROM post p JOIN workplace w ON w.id = p.workplace_id JOIN region r"
                " ON r.id = w.region_id WHERE p.occupation = ? GROUP BY r.name", (POLICE,)))

    def test_a_new_world_starts_with_enough_police_posts_which_may_be_empty(self):
        config, added = dataclasses.replace(default_config(), work=as_first_built()), 0
        for seed in (32, 101, 102, 103):
            path, before = self.directory / f"{seed}.save", self.directory / f"{seed}-before.save"
            create_world(path, seed=seed, social=False)
            create_world(before, seed=seed, social=False, config=config)
            now, then = self.starting(path), self.starting(before)
            self.assertEqual(now, {"Millbrook": max(4, then.get("Millbrook", 0)),
                                   "Oakridge": max(3, then.get("Oakridge", 0))}, seed)
            with contextlib.closing(sqlite3.connect(path)) as conn:
                # What was added is an ordinary empty post with a notice out. Nobody was put into it.
                extra = conn.execute("SELECT p.occupation, p.holder_id, v.state FROM post p LEFT JOIN vacancy v"
                                     " ON v.post_id = p.id WHERE p.id > ?", (self.posts(before),)).fetchall()
                self.assertEqual(len(extra), sum(now.values()) - sum(then.values()))
                self.assertEqual(set(extra) - {(POLICE, None, 0)}, set())
                added += len(extra)
        self.assertGreater(added, 0)

    @staticmethod
    def posts(path) -> int:
        with contextlib.closing(sqlite3.connect(path)) as conn:
            return conn.execute("SELECT MAX(id) FROM post").fetchone()[0]

    def test_stations_schools_and_clinics_never_close_in_the_yearly_draw_and_everything_else_may(self):
        path = self.directory / "w.save"
        work = json.loads(json.dumps(default_config().work))
        work["demand"]["closing"] = 2  # every review of every workplace
        create_world(path, seed=32, social=False, config=dataclasses.replace(default_config(), work=work))
        store = self.track(open_save(path))
        advance(store, default_config(), YEAR)
        closed = dict(store.conn.execute("SELECT sector, COUNT(closing_at) FROM workplace GROUP BY 1"))
        self.assertEqual({sector for sector, number in closed.items() if not number},
                         {"Public safety", "Education", "Healthcare", "Government", "Social services"})
        self.assertGreater(sum(closed.values()), 20)

    def test_a_station_can_still_lose_posts(self):
        """No post is protected, not even one of the starting minimum."""
        path = self.directory / "w.save"
        create_world(path, seed=32, social=False)
        store = self.track(open_save(path))
        with store.transaction():
            store.conn.execute("UPDATE workplace_need SET share = 0 WHERE occupation = ?", (POLICE,))
        advance(store, default_config(), 3 * YEAR)
        self.assertGreater(store.conn.execute("SELECT COUNT(*) FROM post WHERE occupation = ? AND cut_at"
                                              " IS NOT NULL", (POLICE,)).fetchone()[0], 0)


class OlderWorlds(StoreCase):
    def test_a_world_of_the_first_version_of_j1_goes_on_exactly_as_it_did(self):
        """The mark was made with the code of ff98f02."""
        path = self.directory / "first.save"
        create_world(path, seed=31, config=dataclasses.replace(default_config(), work=as_first_built()))
        with contextlib.closing(sqlite3.connect(path)) as conn:
            conn.execute("UPDATE world_policy SET rules_version = 14, preset_version = 15")
            conn.commit()
        found = {}
        for version in VERSIONS:
            copy = self.directory / f"{version}.save"
            shutil.copyfile(path, copy)
            with engine(version):
                store = self.track(open_save(copy))
                advance(store, default_config(), 7 * YEAR)
            found[version] = mark(store.conn)
            self.assertEqual(store.conn.execute(  # as the reviewer found: this station does close
                "SELECT COUNT(closing_at) FROM workplace WHERE sector = 'Public safety'").fetchone(), (1,))
        self.assertEqual(found, dict.fromkeys(VERSIONS, FIRST_BUILT))

    def test_a_world_with_the_first_six_changes_goes_on_exactly_as_it_did(self):
        """The mark was made with the code of b9baa91. A clinic closes in it."""
        path = self.directory / "second.save"
        create_world(path, seed=106, config=dataclasses.replace(default_config(), work=as_second_built()))
        with contextlib.closing(sqlite3.connect(path)) as conn:
            conn.execute("UPDATE world_policy SET rules_version = 15, preset_version = 16")
            conn.commit()
        found = {}
        for version in VERSIONS:
            copy = self.directory / f"{version}.save"
            shutil.copyfile(path, copy)
            with engine(version):
                store = self.track(open_save(copy))
                advance(store, default_config(), 3 * YEAR)
            found[version] = mark(store.conn)
            self.assertEqual(store.conn.execute(
                "SELECT COUNT(closing_at) FROM workplace WHERE sector = 'Healthcare'").fetchone(), (1,))
        self.assertEqual(found, dict.fromkeys(VERSIONS, SECOND_BUILT))

    def test_a_world_of_j1_as_accepted_goes_on_exactly_as_it_did(self):
        """The mark was made with the code of 7a164a4. Nothing in it has a kind of place."""
        path = self.directory / "accepted.save"
        create_world(path, seed=31, config=as_accepted())
        with contextlib.closing(sqlite3.connect(path)) as conn:
            conn.execute("UPDATE world_policy SET rules_version = 16, preset_version = 17")
            conn.commit()
        found = {}
        for version in VERSIONS:
            copy = self.directory / f"{version}.save"
            shutil.copyfile(path, copy)
            with engine(version):
                store = self.track(open_save(copy))
                advance(store, default_config(), 7 * YEAR)
            found[version] = mark(store.conn)
            self.assertEqual(store.conn.execute("SELECT COUNT(*) FROM workplace_kind").fetchone(), (0,))
        self.assertEqual(found, dict.fromkeys(VERSIONS, ACCEPTED))

    def test_a_world_with_the_first_real_places_goes_on_exactly_as_it_did(self):
        """The mark was made with the code of 8721a41."""
        path = self.directory / "places.save"
        work, plan = json.loads(pathlib.Path(__file__).with_name("work_of_j2a.json").read_text("utf-8")), towns.read()
        plan = plan._replace(towns={town: tuple(dataclasses.replace(spot, first=None) for spot in spots)
                                    for town, spots in plan.towns.items()})
        with mock.patch.object(towns, "read", return_value=plan):  # it had no first names yet
            create_world(path, seed=31, config=dataclasses.replace(default_config(), work=work))
        found = {}
        for version in VERSIONS:
            copy = self.directory / f"{version}.save"
            shutil.copyfile(path, copy)
            with engine(version):
                store = self.track(open_save(copy))
                advance(store, default_config(), 7 * YEAR)
            found[version] = mark(store.conn)
        self.assertEqual(found, dict.fromkeys(VERSIONS, FIRST_PLACES))

    def test_the_recipe_before_gives_a_world_without_saved_hours(self):
        path = self.directory / "old.save"
        create_world(path, seed=5, preset=14)
        store = self.track(open_save(path))
        advance(store, default_config(), YEAR)
        self.assertEqual(check_invariants(store), [])
        self.assertEqual(store.conn.execute("SELECT (SELECT COUNT(*) FROM post_shift),"
                                            " (SELECT COUNT(*) FROM service)").fetchone(), (0, 0))
        self.assertIsNone(days.Days(store.conn).schedules)
        self.assertNotIn("hours", player.PlayerView(store.conn).notices()["notices"][0])


class SameWorld(StoreCase):
    def test_in_both_versions_and_however_it_is_stepped(self):
        found = set()
        for number, (version, steps) in enumerate((("python", 1), ("python", 7), ("auto", 1), ("auto", 5))):
            with engine(version):
                path = self.directory / f"{number}.save"
                create_world(path, seed=9)
                store = open_save(path)
                for step in range(1, steps + 1):
                    advance(store, default_config(), 2 * YEAR * step // steps)
                    if step == steps // 2:  # closed and opened again on the way
                        store.close()
                        store = open_save(path)
                found.add(world_digest(store))
                store.close()
        self.assertEqual(len(found), 1)


if __name__ == "__main__":
    unittest.main()
