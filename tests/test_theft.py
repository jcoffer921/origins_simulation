"""Theft in real places, step J2a.2a: the truth (docs/superpowers/specs/2026-12-31-j2a2-theft-in-real-places.md)."""
import collections
import contextlib
import dataclasses
import hashlib
import json
import pathlib
import secrets
import shutil
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

from origin import config as settings_of
from origin.config import default_config
from origin.engine import days, social, theft, theft_proof
from origin.engine.clock import DAY, YEAR
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.knowledge import developer, player
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.web.server import Saves
from origin.world.region import create_world
from tests.helpers import StoreCase, engine, power_cut, rust_built, same_numbers
from tests.web_case import WebCase

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from theft_report import stretches, tried, tried_with_two  # noqa: E402

OLD_TABLES = ("theft", "theft_there", "theft_fate", "theft_thought", "theft_due")
TABLES = (*OLD_TABLES, "theft_story", "theft_stored", "theft_return", "theft_return_there")
VERSIONS = ("python", "rust") if rust_built() else ("python",)
BEFORE = json.loads((pathlib.Path(__file__).parent / "theft_735c484.json").read_text("utf-8"))  # its settings
ACCEPTED = json.loads((pathlib.Path(__file__).parent / "theft_aef3137.json").read_text("utf-8"))
FRONT, KITCHEN, STORE, OFFICE, OUTSIDE = range(5)
YEARS = 4


def rules(**other) -> dict:
    return settings_of.with_thefts().work["theft"] | other


def with_thefts(**other):
    """The usual settings, with many more thefts than any world will have, so that a test sees some."""
    return _only_meeting(settings_of.with_thefts(**{"chance": 1.0, "resentful_from": 5} | other))


def without():
    return _only_meeting(default_config())


def _only_meeting(config):
    """As at b2edcce: thefts were switched off before friends could help each other or argue when they meet."""
    friends = {name: value for name, value in config.social["friends"].items() if name != "at meetings"}
    return dataclasses.replace(config, social=config.social | {"friends": friends})


def tables(conn, leave=()):
    return {name: conn.execute(f'SELECT * FROM "{name}"').fetchall() for name, in conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall()
        if name not in leave}


def a_case(paths: dict, *, thief=1, taken=2, claimed=FRONT, kept=STORE, window=(-1, 4), silent=(), told=None):
    """`paths`: who -> the part they were in, for each quarter of the hour."""
    return theft_proof.Case(1, thief, kept, taken, claimed, window, {who: tuple(path) for who, path in paths.items()},
                           frozenset(silent), told)


class Checker(unittest.TestCase):
    """Whether a theft can be proven, on cases made by hand."""

    def test_the_lie_breaks_and_everybody_else_is_vouched_for(self):
        found = theft_proof.judge(a_case({1: [0, 0, 2, 0], 2: [0, 0, 0, 0], 3: [0, 0, 0, 0], 4: [1, 1, 0, 1]}))
        self.assertTrue(found.breaks)
        self.assertEqual(found.fits, (1,))
        self.assertTrue(found.proven)

    def test_one_word_against_another_is_no_proof(self):
        """2 was alone in the front, where 1 claims to have been. Either could be lying."""
        found = theft_proof.judge(a_case({1: [0, 0, 2, 0], 2: [0, 0, 0, 0], 3: [1, 1, 1, 1], 4: [1, 1, 1, 1]}))
        self.assertTrue(found.breaks)
        self.assertEqual(found.fits, (1, 2))
        self.assertFalse(found.proven)

    def test_a_trace_of_the_thing_decides_that(self):
        paths = {1: [0, 0, 2, 0], 2: [0, 0, 0, 0], 3: [1, 1, 1, 1], 4: [1, 1, 1, 1]}
        self.assertTrue(theft_proof.judge(a_case(paths, told=(3, 1))).proven)
        self.assertFalse(theft_proof.judge(a_case(paths, told=(3, 1), silent=[3])).proven)

    def test_a_trace_alone_is_no_case_if_the_story_never_breaks(self):
        found = theft_proof.judge(a_case({1: [0, 0, 2, 0], 2: [1, 1, 1, 1], 3: [1, 1, 1, 1], 4: [1, 1, 1, 1]}, told=(3, 0)))
        self.assertEqual((found.breaks, found.proven), (False, False))

    def test_whoever_says_nothing_can_vouch_for_nobody(self):
        paths = {1: [0, 0, 2, 0], 2: [0, 0, 0, 0], 3: [0, 0, 0, 0], 4: [1, 1, 0, 1]}
        found = theft_proof.judge(a_case(paths, silent=[2, 3]))
        self.assertFalse(found.proven)

    def test_no_more_than_eight_questions(self):
        paths = {n: [0, 0, 0, 0] for n in range(2, 10)} | {1: [0, 0, 2, 0]}
        self.assertLessEqual(theft_proof.judge(a_case(paths)).questions, 8)
        self.assertFalse(theft_proof.judge(a_case(paths), most=1).proven)

    def test_against_trying_every_story(self):
        """The same answer as from laying everybody out in every way and listening to what they would say."""
        import random
        chance, proven = random.Random(7), 0
        for _ in range(400):
            people = range(1, chance.randint(4, 6) + 1)
            paths = {n: [chance.choice((0, 0, 1, 1, 2, 3)) for _ in range(4)] for n in people}
            taken = chance.randrange(4)
            for n in people:
                if paths[n][taken] == STORE:
                    paths[n][taken] = FRONT
            paths[1][taken] = STORE
            silent = {n for n in people if n > 1 and chance.random() < 0.3}
            case = a_case(paths, taken=taken, claimed=chance.choice((0, 1, 3)), silent=silent, window=(taken - 1 - chance.randrange(2), 4))
            found = theft_proof.judge(case, most=99)
            self.assertEqual(found.fits, tuple(n for n in people if tried(case, n)), case)
            self.assertIn(1, found.fits)
            proven += found.proven
        self.assertTrue(40 < proven < 390, proven)


class Kept(StoreCase):
    """One world of four years with many thefts, and the same without."""

    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(temp.cleanup)
        cls.folder = pathlib.Path(temp.name)
        cls.start = cls.folder / "start.save"
        create_world(cls.start, seed=31, config=with_thefts())
        cls.old, cls.plain = cls.folder / "old.save", cls.folder / "plain.save"
        shutil.copyfile(cls.start, cls.old)
        create_world(cls.plain, seed=31, config=without())
        for path in (cls.old, cls.plain):
            with contextlib.closing(open_save(path)) as store:
                advance(store, default_config(), YEARS * YEAR)
        cls.conn = sqlite3.connect(cls.old)
        cls.addClassCleanup(cls.conn.close)
        cls.thefts = cls.conn.execute("SELECT id, day, workplace_id, thief_id, hour, taken FROM theft ORDER BY id").fetchall()
        cls.rule = days.Days(cls.conn)


    def copied(self, name: str) -> pathlib.Path:
        path = self.directory / f"{name}.save"
        shutil.copyfile(self.old, path)
        return path


class Truth(Kept):
    def test_there_are_some(self):
        self.assertGreater(len(self.thefts), 8)

    def test_all_else_in_the_world_is_as_without_them(self):
        with contextlib.closing(sqlite3.connect(self.plain)) as plain:
            self.assertEqual(plain.execute("SELECT COUNT(*) FROM theft").fetchone(), (0,))
            leave = (*TABLES, "world_policy", "save_identity", "command_record", "applied_command")
            now, then = tables(self.conn, leave), tables(plain, leave)
        self.assertEqual({name for name in now if now[name] != then[name]}, set())

    def test_only_in_the_eight_places_with_four_to_nine_on_duty(self):
        kinds = dict(self.conn.execute("SELECT workplace_id, kind FROM workplace_kind"))
        for number, _, place, *_ in self.thefts:
            self.assertIn(kinds[place], ("diner", "tavern", "evening restaurant", "bakery", "cafe"))
            there, = self.conn.execute("SELECT COUNT(*) FROM theft_there WHERE theft_id = ?", (number,)).fetchone()
            self.assertTrue(4 <= there <= 9)

    def test_everybody_there_was_really_on_duty_for_that_whole_hour_and_nobody_else_was(self):
        for number, day, place, _, hour, _ in self.thefts:
            there = {who for who, in self.conn.execute("SELECT npc_id FROM theft_there WHERE theft_id = ?", (number,))}
            on_duty = {who for who, stays in self.rule.at_work(place, day).items()
                       if any(one.start < hour + 4 and one.end > hour for one in stays)}
            self.assertEqual(there, on_duty)
            for who in there:
                self.assertTrue(any(one.start <= hour and hour + 4 <= one.end for one in self.rule.at_work(place, day)[who]))

    def test_nobody_is_in_two_places_and_a_small_moment_is_where_it_was(self):
        for number, day, place, thief, hour, taken in self.thefts:
            paths = {row[0]: row[1:] for row in self.conn.execute(
                "SELECT npc_id, first, second, third, fourth FROM theft_there WHERE theft_id = ?", (number,))}
            for one in self.rule.moments(day):
                for quarter in range(max(hour, one.start), min(hour + 4, one.end)):
                    those = [who for who in one.people if who in paths]
                    if not those:
                        continue
                    self.assertEqual(one.place, place)
                    self.assertEqual(len({paths[who][quarter - hour] for who in those}), 1)
                    self.assertFalse(thief in those and quarter - hour == taken)

    def test_the_thief_was_alone_with_the_thing_and_lies_about_that_quarter_only(self):
        for number, _, _, thief, _, taken in self.thefts:
            kept, = self.conn.execute("SELECT kept FROM theft WHERE id = ?", (number,)).fetchone()
            rows = self.conn.execute("SELECT * FROM theft_there WHERE theft_id = ?", (number,)).fetchall()
            self.assertEqual([row[1] for row in rows if row[2 + taken] == kept], [thief])
            self.assertEqual([row[1] for row in rows if row[6] is not None], [thief])
            self.assertNotEqual(next(row[6] for row in rows if row[1] == thief), kept)

    def test_every_reason_is_a_real_event_before_it_and_serves_once(self):
        seen = collections.Counter()
        for number, thief, day, place, reason, source in self.conn.execute(
                "SELECT id, thief_id, day, workplace_id, reason, source FROM theft"):
            reason, end = theft.REASONS[reason], (day + 1) * DAY
            seen[reason] += 1
            if reason == "resentment":
                at, = self.conn.execute("SELECT at FROM encounter WHERE id = ?", (source,)).fetchone()
                sides = [who for who, in self.conn.execute("SELECT npc_id FROM encounter_side WHERE encounter_id = ?", (source,))]
                self.assertIn(thief, sides)
                owner, = self.conn.execute("SELECT owner_id FROM theft WHERE id = ?", (number,)).fetchone()
                self.assertIn(owner, sides)
                self.assertNotEqual(owner, thief)
            elif reason == "not promoted":
                at, = self.conn.execute("SELECT refused_at FROM refusal WHERE npc_id = ? AND vacancy_id = ? UNION ALL SELECT"
                                        " refused_at FROM application WHERE npc_id = ? AND vacancy_id = ?", (thief, source) * 2).fetchone()
            else:
                at, kind = self.conn.execute("SELECT sim_time, kind FROM event WHERE id = ?", (source,)).fetchone()
                self.assertIn(kind, ("job_loss",) if reason == "job lost at home" else ("post_cut", "closure"))
            self.assertTrue(end - 366 * DAY <= at < end, (reason, at, end))
        self.assertGreater(seen["resentment"], 0)
        self.assertGreater(len(seen), 1)
        every = self.conn.execute("SELECT thief_id, reason, source FROM theft").fetchall()
        self.assertEqual(len(set(every)), len(every))

    def test_what_is_taken_fits_the_reason(self):
        rules_, found = rules()["things"], collections.Counter()
        for number, thief, reason, source, thing, kind, owner, kept in self.conn.execute(
                "SELECT id, thief_id, reason, source, thing, kind, owner_id, kept FROM theft"):
            reason, name = theft.REASONS[reason], theft.THINGS[thing]
            found[theft.KINDS[kind]] += 1
            self.assertEqual(theft.KINDS[kind], rules_[name]["kind"])
            self.assertIn(theft.PARTS[kept], ("kitchen", "storeroom", "office"))  # customers never go there
            if reason == "resentment":
                self.assertEqual(theft.KINDS[kind], "item")
                self.assertIsNotNone(owner)
            if reason == "not promoted":
                self.assertIsNone(owner)
            if theft.KINDS[kind] == "money":
                self.assertIsNone(owner)
                self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM theft_fate WHERE theft_id = ? AND what = ?",
                                                   (number, theft.SOLD)).fetchone(), (0,))
        self.assertGreater(min(found["item"], found["money"]), 0)

    def test_nothing_is_kept_at_the_front(self):
        self.assertNotIn("front", {thing["kept"] for thing in rules()["things"].values()})
        self.assertNotIn("the tip jar", rules()["things"])  # nobody is there after closing yet

    def test_everybody_has_a_role_and_for_now_they_are_all_staff(self):
        self.assertEqual({theft.ROLES[role] for role, in self.conn.execute("SELECT DISTINCT role FROM theft_there")}, {"staff"})

    def test_somebody_who_did_not_work_there_is_not_put_to_work(self):
        """A customer, by hand: the case knows them, the daily rule gives them no work, and the developer page shows them."""
        path = self.directory / "customer.save"
        shutil.copyfile(self.old, path)
        with contextlib.closing(sqlite3.connect(path)) as conn, conn:
            newest, day, place = conn.execute("SELECT id, day, workplace_id FROM theft ORDER BY day DESC, id DESC LIMIT 1").fetchone()
            who, = conn.execute("SELECT id FROM npc WHERE death_time IS NULL AND birth_time < -1000000000 AND id NOT IN (SELECT npc_id FROM job)"
                                " LIMIT 1").fetchone()
            conn.execute("INSERT INTO theft_there (theft_id, npc_id, first, second, third, fourth, talks, role) VALUES (?, ?, 0, 0, 0, 0, 0, ?)",
                         (newest, who, theft.ROLES.index("customer")))
        with contextlib.closing(sqlite3.connect(path)) as conn:
            self.assertEqual(theft_proof.load(conn, newest).roles[who], theft.ROLES.index("customer"))
            self.assertNotIn(who, days.Days(conn).at_work(place, day))
            self.assertFalse(any(one.doing == days.WORK for one in days.Days(conn).day(who, day)))
            staff = developer.thefts(player.PlayerView(conn))["thefts"][0]["people"]
            self.assertEqual([one["occupation"] for one in staff if one["role"] == "customer"], [None])

    def test_a_job_lost_at_home_is_no_reason_once_they_start_another(self):
        lost, looked = theft.REASONS.index("job lost at home"), 0
        started = ("SELECT COUNT(*) FROM event e JOIN event_participant p ON p.event_id = e.id JOIN event l ON l.id = ? WHERE e.kind = 'hiring'"
                   " AND p.npc_id = ? AND e.id > l.id AND e.sim_time < ?")
        for day, source in self.conn.execute("SELECT day, source FROM theft WHERE reason = ?", (lost,)).fetchall():
            who, = self.conn.execute("SELECT npc_id FROM event_participant WHERE event_id = ?", (source,)).fetchone()
            self.assertEqual(self.conn.execute(started, (source, who, (day + 1) * DAY)).fetchone(), (0,))
            looked += 1
        self.assertGreater(looked, 2)
        # And by hand: everybody at home who lost a job within two years, with the reason before they started and without it after.
        store, seen = self.track(open_save(self.copied("home"))), set()
        find = store.conn.execute
        for source, at, who, house in find(
                "SELECT e.id, e.sim_time, n.id, n.household_id FROM event e JOIN event_participant p ON p.event_id = e.id JOIN npc n"
                " ON n.id = p.npc_id WHERE e.kind = 'job_loss' AND e.sim_time > 0 AND e.sim_time < ?", (2 * YEAR,)).fetchall():
            other = find("SELECT id FROM npc WHERE household_id = ? AND id <> ? LIMIT 1", (house, who)).fetchone()
            again = find("SELECT MIN(e.sim_time) FROM event e JOIN event_participant p ON p.event_id = e.id WHERE e.kind = 'hiring' AND"
                         " p.npc_id = ? AND e.id > ?", (who, source)).fetchone()[0]
            if not other or again is None or not at // DAY < again // DAY < at // DAY + 360:
                continue
            step = theft._Step(store, rules(), 0, store.sim_time)
            for day, expected in ((again // DAY - 1, True), (again // DAY, False)):
                found = step._reasons(day, other[0], 1, 0, house, [])
                self.assertEqual((lost, source) in {one[1:3] for one in found}, expected)
                seen.add(expected)
        self.assertEqual(seen, {True, False})

    def test_whether_somebody_has_a_job_changes_no_reason(self):
        """The one at home who lost a job finds another at once, or does not. The saved event is the same, and so are the reasons."""
        looked = 0
        for swapped in (False, True):
            path = self.directory / f"job-{swapped}.save"
            shutil.copyfile(self.old, path)
            store = self.track(open_save(path))
            find, found = store.conn.execute, []
            lost = theft.REASONS.index("job lost at home")
            for thief, day, place, source in find("SELECT thief_id, day, workplace_id, source FROM theft WHERE reason = ?", (lost,)).fetchall():
                who, = find("SELECT npc_id FROM event_participant WHERE event_id = ?", (source,)).fetchone()
                if swapped:
                    find("UPDATE worker SET state = CASE state WHEN 0 THEN 1 ELSE 0 END WHERE npc_id = ?", (who,))
                    find("DELETE FROM job WHERE npc_id = ? AND ended IS NULL", (who,))
                step = theft._Step(store, rules(), 0, store.sim_time)
                step.kinds = None
                house, = find("SELECT household_id FROM npc WHERE id = ?", (thief,)).fetchone()
                grade = 0
                found.append(step._reasons(day, thief, place, grade, house, step._met(thief, day)))
                looked += 1
            if swapped:
                self.assertEqual(found, before)
            before = found
        self.assertGreater(looked, 2)

    def test_when_it_was_seen_and_missed(self):
        for number, thief, hour, taken, seen_at, seen_by, missed_at, missed_by, kept, owner in self.conn.execute(
                "SELECT id, thief_id, hour, taken, seen_at, seen_by, missed_at, missed_by, kept, owner_id FROM theft"):
            self.assertTrue(hour - 1 <= seen_at < hour + taken < missed_at <= hour + 4)
            self.assertNotEqual(missed_by, thief)
            paths = {row[0]: row[1:] for row in self.conn.execute(
                "SELECT npc_id, first, second, third, fourth FROM theft_there WHERE theft_id = ?", (number,))}
            for at, who in ((seen_at, seen_by), (missed_at, missed_by)):
                self.assertIn(who, paths)
                if hour <= at < hour + 4:
                    self.assertEqual(paths[who][at - hour], kept)
            if owner is not None:
                self.assertEqual((seen_by, missed_by), (owner, owner))

    def test_what_became_of_it(self):
        found = collections.Counter()
        for number, day, thief, place, hour, taken in self.conn.execute(
                "SELECT id, day, thief_id, workplace_id, hour, taken FROM theft").fetchall():
            fates = self.conn.execute("SELECT day, what, part, buyer_id, witness_id FROM theft_fate WHERE theft_id = ?"
                                      " ORDER BY number", (number,)).fetchall()
            self.assertIn(len(fates), (1, 2))
            self.assertEqual(fates[0][0], day)
            paths = {row[0]: row[1:] for row in self.conn.execute(
                "SELECT npc_id, first, second, third, fourth FROM theft_there WHERE theft_id = ?", (number,))}
            for at, what, part, buyer, witness in fates:
                what = theft.FATES[what]
                found[what] += 1
                self.assertNotEqual(witness, thief)
                owner, = self.conn.execute("SELECT owner_id FROM theft WHERE id = ?", (number,)).fetchone()
                self.assertFalse(witness is not None and witness == owner)
                self.assertTrue(witness is None or witness in paths)
                if what == "hidden":
                    self.assertEqual(paths[thief][taken + 1], part)
                    self.assertTrue(witness is None or paths[witness][taken + 1] == part)
                if what == "sold":
                    self.assertGreater(at, day)
                    self.assertGreaterEqual(self.rule.age(buyer, at), 18)
                    self.assertNotIn(buyer, paths)
                    known = {who for who, in self.conn.execute(
                        "SELECT o.npc_id FROM encounter_side m JOIN encounter_side o USING (encounter_id) JOIN encounter e ON"
                        " e.id = m.encounter_id WHERE m.npc_id = ? AND e.at < ?", (thief, (at + 1) * DAY))}
                    self.assertIn(buyer, known)
                if what == "put back":
                    self.assertTrue(day < at <= day + 14)
        self.assertEqual(set(found), set(theft.FATES))

    def test_someone_notices_later_unless_it_is_back(self):
        noticed = self.conn.execute("SELECT t.id, t.day, t.noticed FROM theft t WHERE t.noticed IS NOT NULL").fetchall()
        self.assertGreater(len(noticed), len(self.thefts) // 2)
        for number, day, at in noticed:
            self.assertGreater(at, day)
            back = self.conn.execute("SELECT day FROM theft_fate WHERE theft_id = ? AND what = ?",
                                     (number, theft.FATES.index("put back"))).fetchone()
            self.assertFalse(back and back[0] <= at)

    def test_reading_one_workplace_gives_what_reading_the_whole_world_does(self):
        kinds = self.rule.kinds
        for day in range(400, 1200, 37):
            for place in (1, *(p for p, kind in kinds.kinds.items() if kind in rules()["places"])):
                near = theft.Near(self.conn, self.rule.seed, self.rule.now, kinds, place, day)
                self.assertEqual({who: stays for who, stays in near.at_work(place, day).items()}, self.rule.at_work(place, day))
                staff = set(near.at_work(place, day))
                self.assertEqual([one for one in near.moments(day) if staff & set(one.people)],
                                 [one for one in self.rule.moments(day) if staff & set(one.people)])

    def test_the_daily_rule_keeps_to_a_saved_hour(self):
        """Even if the rule about work were to change later."""
        number, day, place, _, hour, _ = self.thefts[0]
        who, = self.conn.execute("SELECT npc_id FROM theft_there WHERE theft_id = ? LIMIT 1", (number,)).fetchone()
        rule = days.Days(self.conn)
        rule._pattern = lambda job, day: None  # nobody works any more
        self.assertEqual(rule.at_work(place, day)[who], [days.Stay(hour, hour + 4, days.WORK, place)])

    def test_the_work_part_of_the_daily_rule_is_frozen(self):
        """Since J2a.2a the hour of a theft is saved from it. A change needs a new version of the rule (engine/days.py), beside
        this one, for the worlds made after it. If only the making of worlds changed, this number may change with it."""
        told = [(place, day, who, *stay) for day in range(500, 1400, 45) for place in sorted(self.rule.places)
                for who, stays in sorted(self.rule.at_work(place, day).items()) for stay in stays]
        self.assertEqual(self.rule.version, 1)
        self.assertEqual(hashlib.sha256(repr(told).encode()).hexdigest()[:16], "25e36f1ccebd38ff")  # until friends 68fddbbea69121d2, which this rule still gives for the same world without them

    def test_no_page_of_the_player_reads_thefts(self):
        source = pathlib.Path(theft.__file__).parents[1]
        for file in (*(source / "knowledge").glob("*.py"), *(source / "web").glob("*.py")):
            if file.name != "developer.py":
                self.assertNotRegex(file.read_text("utf-8"), r"engine import .*\btheft|engine\.theft|FROM theft|JOIN theft", file)

    def test_the_checker_agrees_with_trying_every_story(self):
        proven = 0
        for number, *_ in self.thefts:
            case = theft_proof.load(self.conn, number)
            found = theft_proof.judge(case)
            proven += found.proven
            if found.proven and not found.traced:
                self.assertEqual([who for who in case.paths if tried_with_two(case, who)], [case.thief])
        self.assertGreater(proven, 0)

    def test_the_world_is_sound_and_nothing_waits_that_is_over(self):
        with contextlib.closing(open_save(self.old)) as store:
            self.assertEqual(check_invariants(store), [])
        today = YEARS * YEAR // DAY
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM theft_thought WHERE at < ?", (today * DAY,)).fetchone(), (0,))
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM theft_due WHERE day < ?", (today,)).fetchone(), (0,))


class Stretches(unittest.TestCase):
    def test_a_new_room_or_new_company_begins_another(self):
        paths = {1: (FRONT, FRONT, FRONT, KITCHEN), 2: (FRONT, FRONT, KITCHEN, KITCHEN), 3: (OFFICE,) * 4}
        self.assertEqual(stretches(paths), {1: 3, 2: 3, 3: 1})


class Occasions(Kept):
    """Whoever works at one of the places thinks of it once in 30 days, on a day of their own."""

    def thoughts(self, store, first: int, last: int) -> list:
        """With a chance so high that nobody's day is left out for a number that could never lead to a theft."""
        return theft._Step(store, rules(chance=9.0), first * DAY, last * DAY)._own_days()

    def test_once_in_thirty_days_each_on_their_own_day(self):
        store = self.track(open_save(self.copied("days")))
        store.social = social.Social(store, default_config(), store.sim_time)
        found, staff = collections.defaultdict(list), set()
        for at, who, which in self.thoughts(store, 300, 660):
            self.assertEqual(at // DAY, which)
            found[who].append(which)
        for who, days_ in found.items():
            self.assertEqual({(b - a) % 30 for a, b in zip(days_, days_[1:])}, {0} if len(days_) > 1 else set())
        whole = [who for who, in store.conn.execute(
            "SELECT j.npc_id FROM job j JOIN workplace_kind k USING (workplace_id) WHERE k.kind IN ('diner', 'tavern') AND j.post_id IS NOT"
            " NULL AND j.started < ? AND (j.ended IS NULL OR j.ended > ?)", (300 * DAY, 660 * DAY))]
        self.assertGreater(len(whole), 20)
        self.assertEqual({len(found[who]) for who in whole}, {12})
        self.assertGreater(len({found[who][0] % 30 for who in found}), 20)  # not all on the same day

    def test_however_the_time_is_cut(self):
        store = self.track(open_save(self.copied("cut")))
        store.social = social.Social(store, default_config(), store.sim_time)
        whole = self.thoughts(store, 100, 200)
        self.assertEqual(sorted(self.thoughts(store, 100, 131) + self.thoughts(store, 131, 132) + self.thoughts(store, 132, 200)), sorted(whole))

    def test_the_values_that_jay_set(self):
        self.assertEqual((rules()["every"], rules()["chance"], rules()["stays"]), (30, 0.1, 0.8))
        self.assertEqual({name: rules()["things"][name]["whose"] for name in ("a watch", "a jacket", "a notebook of recipes")},
                         {"a watch": "anybody", "a jacket": "anybody", "a notebook of recipes": ["Chef", "Baker"]})

    def test_the_owner_never_sees_it_being_hidden(self):
        step = theft._Step.__new__(theft._Step)
        step.seed, step.over, step.due = 1, 0, collections.defaultdict(list)
        for given, expected in ((rules(), {None, 3}), (BEFORE, {None, 2, 3})):  # worlds from before go on as they were
            step.rules, step.every, seen = given, given.get("every"), set()
            for which in range(400):
                step.conn = mock.Mock()
                step._hides(1, 5, {1: [2, 0, 0, 0], 2: [1, 0, 0, 0], 3: [0, 0, 0, 0]}, 1, which, 0, 2, 0, 2)
                seen.add(step.conn.execute.call_args_list[0].args[1][-1])
            self.assertEqual(seen, expected)


class Owners(StoreCase):
    """The owner of what was taken never sees it later with its buyer, and always talks."""

    def test_in_new_worlds_and_not_before(self):
        silent = collections.Counter()
        for name, given in (("new", rules(chance=1.0)), ("before", ACCEPTED | {"chance": 1.0})):
            for seed in (50, 67, 110):
                path = self.directory / f"{name}{seed}.save"
                config = default_config()
                create_world(path, seed=seed, config=dataclasses.replace(config, work=config.work | {"theft": given}))
                store = self.track(open_save(path))
                advance(store, default_config(), 5 * YEAR)
                silent[name] += store.conn.execute("SELECT COUNT(*) FROM theft t JOIN theft_there h ON h.theft_id = t.id AND h.npc_id = t.owner_id"
                                                   " WHERE h.talks > 0").fetchone()[0]
                silent[name, "others"] += store.conn.execute("SELECT COUNT(*) FROM theft_there WHERE talks > 0").fetchone()[0]
        self.assertEqual(silent["new"], 0)
        self.assertGreater(silent["before"], 0)
        self.assertGreater(silent["new", "others"], 0)

    def test_who_sees_it_with_its_buyer(self):
        """The same sale, asked many times: everybody else who was there may see it."""
        for given, expected in ((rules(), [3, 4]), (ACCEPTED, [2, 3, 4])):
            step = theft._Step.__new__(theft._Step)
            step.rules = given
            self.assertEqual(step._onlookers([1, 2, 3, 4], 1, 2), expected)


class SmallMoments(StoreCase):
    """A theft at a workplace where people of the staff also had something to do with each other that day."""

    def test_it_is_worked_out_beside_a_small_moment_there(self):
        path = self.directory / "moment.save"
        create_world(path, seed=69, config=with_thefts())
        store = self.track(open_save(path))
        advance(store, default_config(), 4 * YEAR)
        rule, during = days.Days(store.conn), 0
        for number, day, place, hour in store.conn.execute("SELECT id, day, workplace_id, hour FROM theft").fetchall():
            paths = {row[0]: row[1:] for row in store.conn.execute(
                "SELECT npc_id, first, second, third, fourth FROM theft_there WHERE theft_id = ?", (number,))}
            for one in rule.moments(day):
                inside, = store.conn.execute("SELECT inside FROM encounter WHERE id = ?", (one.number,)).fetchone()
                for quarter in range(max(hour, one.start), min(hour + 4, one.end)):
                    for who in set(one.people) & set(paths):
                        during += 1
                        self.assertEqual(one.place, place)
                        self.assertEqual(paths[who][quarter - hour] != OUTSIDE, bool(inside))
        self.assertGreater(during, 0)


class SameWorld(Kept):
    def played(self, version: str, step: int | None = None, cut: bool = False) -> str:
        path = self.directory / f"{version}-{step}-{cut}.save"
        shutil.copyfile(self.start, path)
        with engine(version):
            store = self.track(open_save(path))
            same_numbers(store)
            end = YEARS * YEAR
            for at in range(step or end, end, step or end):
                if cut:
                    with contextlib.suppress(RuntimeError), power_cut():
                        advance(store, default_config(), at)
                advance(store, default_config(), at)
                store.close()
                store = self.track(open_save(path))
            advance(store, default_config(), end)
            return world_digest(store)

    def test_stepped_skipped_reopened_killed_and_in_both_versions(self):
        whole = self.played("python")
        self.assertEqual(self.played("python", 13 * DAY + 7 * 3600 + 11), whole)
        if rust_built():
            self.assertEqual(self.played("rust"), whole)
            self.assertEqual(self.played("rust", 45 * DAY + 5), whole)
            self.assertEqual(self.played("rust", 300 * DAY + 5, True), whole)


class Odds(unittest.TestCase):
    def test_integrity_and_a_few_traits_move_them_by_three_times_at_most(self):
        low, high = theft.leaning(0.0, frozenset(), "resentment"), theft.leaning(1.0, frozenset(), "resentment")
        self.assertAlmostEqual(low, 3)
        self.assertAlmostEqual(high, 1 / 3)
        self.assertLessEqual(theft.leaning(0.0, frozenset({"Selfish", "Vindictive"}), "resentment"), 3)
        self.assertGreater(theft.leaning(0.6, frozenset({"Selfish"}), "job lost at home"), theft.leaning(0.6, frozenset(), "job lost at home"))

    def test_only_the_rate_can_make_it_seldom(self):
        self.assertTrue(0 < rules()["chance"] <= 1)
        self.assertEqual(rules()["on_duty"], [4, 9])


class Identity(Kept):
    def test_sex_changes_nothing(self):
        """Everybody is given the other sex, half-way through. The same people take the same things for the same reasons."""
        found = []
        for swapped in (False, True):
            path = self.directory / f"{swapped}.save"
            shutil.copyfile(self.start, path)
            store = self.track(open_save(path))
            if swapped:
                store.conn.execute("UPDATE npc SET sex = CASE sex WHEN 'f' THEN 'm' ELSE 'f' END")
            advance(store, default_config(), 2 * YEAR)
            found.append(tables(store.conn)["theft"])
        self.assertGreater(len(found[0]), 2)
        self.assertEqual(*found)

    def test_the_rule_never_asks_who_somebody_is(self):
        text = pathlib.Path(theft.__file__).read_text("utf-8").lower()
        for word in ("unemploy", "from worker", "sex", "ancestr", "orientation", "faith", "bookmark", "household_means", "looks"):
            self.assertNotIn(word, text.split('"""', 2)[2])


class Older(StoreCase):
    def test_a_world_of_735c484_goes_on_as_it_was(self):
        """With its own settings, every theft is what that revision made of it, in both versions. The number is from its own code."""
        config = settings_of.before_friends()
        config = dataclasses.replace(config, work=config.work | {"theft": BEFORE | {"chance": 1.0}})
        for version in VERSIONS:
            path = self.directory / f"{version}.save"
            create_world(path, seed=50, config=config)
            with engine(version):
                store = self.track(open_save(path))
                advance(store, default_config(), 3 * YEAR)
            rows = [store.conn.execute(f"SELECT * FROM {table} ORDER BY 1, 2").fetchall() for table in OLD_TABLES]
            self.assertEqual(hashlib.sha256(repr(rows).encode()).hexdigest()[:16], "5912e9c1873a2af1")

    def test_a_world_of_aef3137_goes_on_as_it_was(self):
        """The same for the next revision."""
        config = settings_of.before_friends()
        config = dataclasses.replace(config, work=config.work | {"theft": ACCEPTED | {"chance": 1.0}})
        for version in VERSIONS:
            path = self.directory / f"{version}.save"
            create_world(path, seed=50, config=config)
            with engine(version):
                store = self.track(open_save(path))
                advance(store, default_config(), 3 * YEAR)
            rows = [store.conn.execute(f"SELECT * FROM {table} ORDER BY 1, 2").fetchall() for table in OLD_TABLES]
            self.assertEqual(hashlib.sha256(repr(rows).encode()).hexdigest()[:16], "cbbc0a9a9b9c6a59")

    def test_a_world_without_the_setting_goes_on_without(self):
        path = self.directory / "old.save"
        create_world(path, seed=5, config=without())
        with contextlib.closing(sqlite3.connect(path)) as conn:  # as it was saved before there were tables for it
            conn.executescript("".join(f"DROP TABLE {name};" for name in reversed(TABLES)) + "DROP INDEX job_workplace; DROP INDEX vacancy_holder; PRAGMA user_version = 13;")
        store = self.track(open_save(path))
        advance(store, default_config(), YEAR)
        self.assertEqual(days.Days(store.conn).thefts, {})
        self.assertIsNone(developer.thefts(player.PlayerView(store.conn)))


class Pages(WebCase):
    def world(self):
        with contextlib.closing(sqlite3.connect(self.directory / "home.save")) as conn, conn:
            settings = json.loads(conn.execute("SELECT settings FROM world_policy").fetchone()[0])
            settings["work"]["theft"] = rules(chance=1.0, resentful_from=5)
            conn.execute("UPDATE world_policy SET settings = ?", (json.dumps(settings, sort_keys=True),))
        saves = Saves(self.directory)
        for _ in range(4):
            saves.advance("home", secrets.token_hex(16), saves.status("home")["revision"], months=12)
        return saves.path("home")

    def test_the_developer_reads_them_and_a_player_learns_nothing(self):
        path = self.world()
        with contextlib.closing(sqlite3.connect(path)) as conn:
            number, = conn.execute("SELECT COUNT(*) FROM theft").fetchone()
            data = developer.thefts(player.PlayerView(conn))
        self.assertGreater(number, 1)
        self.assertEqual((data["number"], len(data["thefts"])), (number, min(number, 10)))
        self.serve(developer=True)
        self.assertIn("/w/home/dev/thefts", self.get("/w/home/dev")[1])
        status, page = self.get("/w/home/dev/thefts")
        self.assertEqual((status, page.count('class="theft"')), (200, min(number, 10)))
        self.assertIn("DEVELOPER VIEW", page)
        newest = data["thefts"][0]
        with contextlib.closing(sqlite3.connect(path)) as conn:
            saved = [kind for kind, in conn.execute("SELECT kind FROM theft ORDER BY day DESC, id DESC LIMIT 10")]
        self.assertEqual([one["money"] for one in data["thefts"]], [theft.KINDS[kind] == "money" for kind in saved])
        self.assertEqual(page.count(" (money), "), sum(theft.KINDS[kind] == "money" for kind in saved))
        self.assertEqual({one["money"] for one in data["thefts"]}, {True, False})
        self.assertEqual([one["day"] for one in data["thefts"]], sorted((one["day"] for one in data["thefts"]), reverse=True))
        self.assertEqual(sum(one["thief"] for one in newest["people"]), 1)
        self.assertIn(newest["thief"]["name"], page)
        self.serve()
        self.assertEqual(self.get("/w/home/dev/thefts")[0], 404)
        for name in ("/w/home", "/w/home/people", "/w/home/notices"):
            page = self.get(name)[1].lower()
            for word in ("theft", "thief", "stole", "tip jar", "missing"):
                self.assertNotIn(word, page)


if __name__ == "__main__":
    unittest.main()
