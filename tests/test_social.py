"""People act towards each other (M3 part 1, step 3): help, arguments and apologies.

Ordinary worlds, in which nobody is made to do anything. What a page shows is tested in
test_small_moments.py, and the lines in test_lines.py."""
import collections
import dataclasses
import os
import pathlib
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from unittest import mock

from origin.config import default_config
from origin.engine import calendar, social, social_rules
from origin.engine.clock import DAY, YEAR
from origin.engine.commands import Saves
from origin.engine.population import check_invariants
from origin.engine.rng import draw_many
from origin.engine.scheduler import advance
from origin.engine.social_rules import Mind, pull, weigh
from origin.knowledge import player
from origin.store import encounters
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.store.encounters import TIES
from origin.world import lines
from origin.world.region import create_world
from tests.helpers import StoreCase, engine, rust_built

ROOT = pathlib.Path(__file__).resolve().parents[1]
VERSIONS = ("python", "rust") if rust_built() else ("python",)
TABLES = ("encounter", "encounter_side", "last_encounter", "feeling", "meeting_due")
SEED, END = 11, round(2.5 * YEAR)
# Dies without any clean-up, just as small moments are being saved for the given time.
KILLED = """
import os, pathlib, sys, dataclasses
from origin.config import default_config
from origin.engine.scheduler import advance
from origin.store import encounters
from origin.store.db import open_save
real, calls, last = encounters.write, [], int(sys.argv[2])
def dying(conn, *rows):
    calls.append(1)
    if len(calls) == last:
        real(conn, *rows)
        os._exit(9)
    real(conn, *rows)
encounters.write = dying
advance(open_save(pathlib.Path(sys.argv[1])), dataclasses.replace(default_config(), page_size=700),
        int(sys.argv[3]))
"""


class Worlds(StoreCase):
    """One world of 2,000 people, made once, and copied for each case."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.kept = pathlib.Path(folder.name)
        create_world(cls.kept / "start", seed=SEED)
        cls.lived()

    @classmethod
    def lived(cls):
        shutil.copyfile(cls.kept / "start", cls.kept / "whole.save")
        store = open_save(cls.kept / "whole.save")
        advance(store, default_config(), END)
        cls.whole = world_digest(store)
        store.close()

    def world(self, name="start"):
        path = self.directory / f"{len(list(self.directory.iterdir()))}.save"
        shutil.copyfile(self.kept / name, path)
        return self.track(open_save(path))


class OneWorld(Worlds):
    """However it is computed."""

    def played(self, version="python", step=None, reopen=False, **change):
        store, config = self.world(), dataclasses.replace(default_config(), **change)
        while store.sim_time < END:
            with engine(version):
                pages = iter(range(1))
                advance(store, config, min(END, store.sim_time + (step or END)),
                        should_stop=(lambda: next(pages, None) is None) if reopen else lambda: False)
            if reopen:
                path = store.path
                store.close()
                store = self.track(open_save(path))
        self.assertEqual(check_invariants(store), [])
        return world_digest(store)

    def test_skipped_stepped_and_paged_it_is_one_world(self):
        for change in ({}, {"step": 17 * DAY + 5}, {"step": 90 * DAY}, {"page_size": 97},
                       {"page_span_seconds": 3 * DAY}, {"hiring_reference": True}):
            self.assertEqual(self.played(**change), self.whole, change)

    def test_both_versions_give_it(self):
        for version in VERSIONS:
            self.assertEqual(self.played(version), self.whole, version)
            self.assertEqual(self.played(version, step=31 * DAY + 7, page_size=300), self.whole, version)

    def test_what_is_kept_in_memory_changes_nothing(self):
        with mock.patch.object(social, "_KEPT", {"python": 0, "rust": 0}), mock.patch.object(social, "_AT_ONCE", 70):
            self.assertEqual(self.played(page_size=900), self.whole)

    def test_closed_and_reopened_after_every_page_it_is_one_world(self):
        for version in VERSIONS:
            self.assertEqual(self.played(version, reopen=True, page_size=900), self.whole, version)

    def test_killed_five_times_and_carried_on_by_either_version(self):
        for first in range(len(VERSIONS)):
            store = self.world()
            path = store.path
            store.close()
            for time in range(5):
                before = self.count(path)
                done = subprocess.run(
                    [sys.executable, "-c", KILLED, str(path), str(1 + time % 3), str(END)],
                    env=os.environ | {"PYTHONPATH": str(ROOT / "src"),
                                      "ORIGIN_ENGINE": VERSIONS[(first + time) % len(VERSIONS)]},
                    capture_output=True, text=True)
                self.assertEqual(done.returncode, 9, done.stderr)
                self.assertGreaterEqual(self.count(path), before)
            store = self.track(open_save(path))
            self.assertLess(store.sim_time, END)
            self.assertGreater(store.sim_time, 0)
            advance(store, default_config(), END)
            self.assertEqual(check_invariants(store), [])
            self.assertEqual(world_digest(store), self.whole)

    @staticmethod
    def count(path):
        store = open_save(path)
        number, = store.conn.execute("SELECT COUNT(*) FROM encounter").fetchone()
        store.close()
        return number

    def test_an_error_while_saving_leaves_no_half_saved_page(self):
        real = encounters.write

        def failing(*arguments):
            real(*arguments)
            raise OSError("disk full")

        for version in VERSIONS:
            store = self.world()
            before = world_digest(store)
            with engine(version), mock.patch.object(encounters, "write", failing), \
                    self.assertRaises(OSError):
                advance(store, default_config(), END)
            self.assertEqual(world_digest(store), before)
            with engine(version):
                advance(store, default_config(), END)
            self.assertEqual(world_digest(store), self.whole)

    def test_being_bookmarked_and_looked_at_changes_nothing(self):
        found = []
        for name in ("watched", "never"):
            shutil.copyfile(self.kept / "start", self.directory / f"{name}.save")
        saves = Saves(self.directory)
        for name in ("watched", "never"):
            for month in range(12):
                if name == "watched":
                    for npc_id in range(1, 60):
                        saves.set_bookmark(name, npc_id, True)
                    conn = player.open_read(self.directory / f"{name}.save")
                    for npc_id in range(1, 60):
                        player.PlayerView(conn).small_moments(npc_id)
                    conn.close()
                saves.advance(name, f"m{month}", saves.status(name)["revision"], months=1)
            store = self.track(open_save(self.directory / f"{name}.save"))
            found.append(world_digest(store))
        self.assertEqual(*found)


class OnAndOff(Worlds):
    def test_work_and_everything_else_is_the_same_without_it(self):
        create_world(self.directory / "off.save", seed=SEED, social=False)
        for version in VERSIONS:
            shutil.copyfile(self.directory / "off.save", self.directory / f"{version}.save")
            off = self.track(open_save(self.directory / f"{version}.save"))
            with engine(version):
                advance(off, default_config(), END)
            on = self.track(open_save(self.kept / "whole.save"))
            tables = [row[0] for row in off.conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT IN"
                " ('world_policy', 'save_identity', 'social_life', 'moment_line', 'sqlite_sequence')")]
            for table in tables:
                count = off.conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                if table in TABLES:
                    self.assertEqual(count, 0, table)
                    self.assertGreater(on.conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0], 0)
                    continue
                columns = len(off.conn.execute(f"PRAGMA table_info({table})").fetchall())
                order = ", ".join(str(n + 1) for n in range(columns))
                rows = [store.conn.execute(f"SELECT * FROM {table} ORDER BY {order}").fetchall()
                        for store in (on, off)]
                self.assertEqual(*rows, table)
            self.assertGreater(off.conn.execute("SELECT COUNT(*) FROM search").fetchone()[0], 100)
            on.close()

    def test_off_draws_nothing_and_an_example_is_never_added_to(self):
        create_world(self.directory / "off.save", seed=SEED, social=False)
        store = self.track(open_save(self.directory / "off.save"))
        with mock.patch.object(social, "Social", side_effect=AssertionError("it ran")):
            advance(store, default_config(), YEAR // 4)
            encounters.begin(store, lines.read(), example=True)
            advance(store, default_config(), YEAR // 2)

    def test_a_world_keeps_the_rates_it_was_made_with(self):
        config = default_config()
        other = dataclasses.replace(config, social=config.social | {"turns": 0.0})
        store = self.world()
        advance(store, other, END)
        self.assertEqual(world_digest(store), self.whole)
        create_world(self.directory / "quiet.save", seed=SEED, config=other)
        store = self.track(open_save(self.directory / "quiet.save"))
        advance(store, config, YEAR)
        self.assertEqual(store.conn.execute("SELECT COUNT(*) FROM encounter").fetchone(), (0,))


class WhatHappens(Worlds):
    """Two and a half years, checked against the world's own records."""

    def setUp(self):
        super().setUp()
        self.store = self.world("whole.save")
        self.find = self.store.conn.execute
        self.names = lines.of_world(self.store.conn)
        self.rows = [dict(zip(("id", "at", "act", "answer", "tie", "place", "inside", "line",
                               "follows", "mishap"), row)) for row in self.find(
            "SELECT * FROM encounter ORDER BY id")]
        self.sides = collections.defaultdict(list)
        for encounter_id, *side in self.find("SELECT * FROM encounter_side ORDER BY 1, 2"):
            self.sides[encounter_id].append(side)
        for row in self.rows:
            row["act"], row["answer"] = lines.ACTS[row["act"]], lines.ANSWERS[row["answer"]]
            row["tie"], row["people"] = TIES[row["tie"]], [s[1] for s in self.sides[row["id"]]]
        self.by_id = {row["id"]: row for row in self.rows}
        self.people = {row[0]: row[1:] for row in self.find(
            "SELECT id, birth_time, region_id, household_id FROM npc")}

    def job(self, npc_id, at):
        row = self.find("SELECT workplace_id FROM job WHERE npc_id = ? AND started < ?"
                        " AND (ended IS NULL OR ended >= ?)", (npc_id, at, at)).fetchone()
        return row and row[0]

    def pupil(self, npc_id, at):
        row = self.find("SELECT started FROM education WHERE npc_id = ? AND occupation = 0 AND"
                        " started < ? AND (ended IS NULL OR ended >= ?)", (npc_id, at, at)).fetchone()
        return row and calendar.to_date(row[0]).year

    def test_only_this_steps_acts_and_for_every_tie(self):
        self.assertEqual({row["act"] for row in self.rows}, {"help", "argue", "apologize"})
        self.assertEqual({row["tie"] for row in self.rows}, set(TIES))
        for act in ("help", "argue", "apologize"):
            self.assertEqual({row["tie"] for row in self.rows if row["act"] == act}, set(TIES), act)
        self.assertEqual({(row["act"], row["answer"]) for row in self.rows}, {
            ("help", "accepted"), ("help", "refused"), ("argue", "answered"), ("argue", "none"),
            ("apologize", "none")})

    def test_nobody_under_six_and_children_are_not_empty(self):
        ages = collections.Counter()
        for row in self.rows:
            for npc_id in row["people"]:
                age = calendar.age(self.people[npc_id][0], row["at"])
                self.assertGreaterEqual(age, 6)
                ages[min(age // 6, 3)] += 1
        self.assertGreater(ages[1], 200)
        self.assertGreater(ages[2], 200)

    def test_every_tie_was_true_on_that_day(self):
        for row in self.rows:
            (one, two), at, tie = row["people"], row["at"], row["tie"]
            a, b = self.people[one], self.people[two]
            grown = [calendar.age(born, at) >= 18 for born, *_ in (a, b)]
            if tie == "household":
                self.assertEqual(a[2], b[2])
            else:
                self.assertNotEqual(a[2], b[2]) if tie in ("neighbors", "family") else None
            if tie == "coworkers":
                self.assertIsNotNone(self.job(one, at))
                self.assertEqual(self.job(one, at), self.job(two, at))
            if tie == "schoolmates":
                self.assertTrue(self.pupil(one, at) and self.pupil(two, at))
                self.assertEqual(a[1], b[1])
            if tie == "neighbors":
                self.assertEqual((a[1], grown[0]), (b[1], grown[1]))
            if tie == "former coworkers":
                out = one if self.job(one, at) is None else two
                self.assertIsNone(self.job(out, at))
                self.assertTrue(self.find(
                    "SELECT 1 FROM job x JOIN job y USING (workplace_id) WHERE x.npc_id = ? AND"
                    " y.npc_id = ? AND x.ended BETWEEN ? AND ?",
                    (out, one + two - out, at - 5 * YEAR, at)).fetchone())

    def test_every_place_was_public_and_open_and_theirs_to_be_at(self):
        opened = {row[0]: row[1] for row in self.find(
            "SELECT json_extract(payload, '$.workplace'), sim_time FROM event"
            " WHERE kind = 'workplace_opened'")}
        seen = collections.Counter()
        for row in self.rows:
            self.assertEqual(row["place"] is None, row["line"] is None)
            if row["place"] is None:
                continue
            region, sector, closing = self.find("SELECT region_id, sector, closing_at FROM workplace"
                                                " WHERE id = ?", (row["place"],)).fetchone()
            self.assertTrue(closing is None or closing >= row["at"])
            self.assertLess(opened.get(row["place"], -1), row["at"])
            work = {self.job(i, row["at"]) for i in row["people"]}
            homes = {self.people[i][1] for i in row["people"]}
            if work != {row["place"]}:
                self.assertIn(sector, ("Business", "Hospitality", "Education"))
                self.assertIn(region, homes)
            if row["inside"]:
                self.assertIn(sector, ("Business", "Hospitality"))
            if sector == "Education" and work != {row["place"]}:
                self.assertTrue(all(self.pupil(i, row["at"]) for i in row["people"]))
            seen[sector, row["inside"]] += 1
        self.assertGreater(len(seen), 6)

    def test_an_apology_has_a_real_reason(self):
        kinds = collections.Counter()
        for row in self.rows:
            if row["act"] != "apologize":
                continue
            kinds[row["mishap"]] += 1
            if row["mishap"]:
                self.assertIsNone(row["follows"])
                continue
            quarrel = self.by_id[row["follows"]]
            self.assertEqual((quarrel["act"], set(quarrel["people"])), ("argue", set(row["people"])))
            self.assertLess(quarrel["at"], row["at"])
            own = next(side for side in self.sides[quarrel["id"]] if side[1] == row["people"][0])
            self.assertEqual(encounters.why(own[2])[1], "thinks it was their own fault")
        self.assertGreater(min(kinds[0], kinds[1]), 20)

    def test_a_mishap_never_settles_an_older_quarrel(self):
        settled = 0
        open_for = {}
        for row in self.rows:
            one, two = row["people"]
            if row["act"] == "argue":
                open_for[one, two] = open_for[two, one] = row["id"]
            elif row["act"] == "apologize" and not row["mishap"]:
                self.assertEqual(open_for.pop((one, two)), row["follows"])
                if encounters.why(self.sides[row["id"]][1][2])[1] == "accepted it":
                    open_for.pop((two, one), None)
                settled += 1
        self.assertGreater(settled, 20)
        self.assertEqual({(a, b): e for a, b, e in self.find(
            "SELECT from_id, to_id, open FROM feeling WHERE open IS NOT NULL")}, open_for)

    def test_every_line_is_true_and_a_line_of_its_own_argument_follows_that_argument(self):
        details = 0
        for row in self.rows:
            if row["line"] is None:
                continue
            line = self.names[row["line"]]
            self.assertEqual((line.act, line.answer), (row["act"], row["answer"]))
            if line.plain:
                continue
            details += 1
            sector, = self.find("SELECT sector FROM workplace WHERE id = ?", (row["place"],)).fetchone()
            wanted, inside = lines.PLACES[line.place]
            self.assertEqual(bool(inside), bool(row["inside"]))
            self.assertIn(wanted, (None, sector))
            self.assertLessEqual(line.mishap, bool(row["mishap"]))
            if line.after:
                earlier = self.by_id[row["follows"]]
                self.assertIsNotNone(earlier["place"])
                if line.after != lines.ANY_ARGUMENT:
                    self.assertEqual(self.names[earlier["line"]].code, line.after)
        self.assertGreater(details, 300)

    def test_what_is_felt_now_is_the_start_and_every_change_since(self):
        """And a side never records more than its own change."""
        changes, times = collections.defaultdict(lambda: [0, 0, 0]), collections.Counter()
        for row in self.rows:
            sides = self.sides[row["id"]]
            for mine, other in (sides, sides[::-1]):
                pair = mine[1], other[1]
                times[pair] += 1
                changes[pair] = [a + b for a, b in zip(changes[pair], mine[3:6])]
        rows = self.find("SELECT * FROM feeling").fetchall()
        self.assertEqual({row[:2] for row in rows}, set(times))
        for one, two, trust, affection, resentment, count, _ in rows:
            self.assertEqual(count, times[one, two])
            self.assertEqual(resentment, changes[one, two][2])
            for value in (trust, affection, resentment):
                self.assertTrue(0 <= value <= 100)

    def test_they_meet_again_only_if_they_still_share_something(self):
        waiting = self.find("SELECT at, npc_id, other_id, encounter_id FROM meeting_due").fetchall()
        self.assertTrue(waiting)
        for at, one, two, quarrel in waiting:
            self.assertGreater(at, END)
            self.assertLessEqual(at - self.by_id[quarrel]["at"], 22 * DAY)
            self.assertEqual({one, two}, set(self.by_id[quarrel]["people"]))
            self.assertNotEqual(self.by_id[quarrel]["tie"], "former coworkers")

    def test_help_while_out_of_work_and_from_the_retired(self):
        """A-05 and A-06 happen by themselves."""
        self.assertTrue([r for r in self.rows if r["tie"] == "former coworkers" and r["act"] == "help"])
        retired = {row[0] for row in self.find("SELECT npc_id FROM retirement")}
        self.assertTrue([r for r in self.rows if r["tie"] == "neighbors" and r["act"] == "argue"
                         and r["people"][0] in retired and r["place"]])

    def test_the_same_person_is_not_told_the_others_reason(self):
        """Changing one person's inner life changes only what that person does, until something
        that the others can see is different."""
        changed = self.rows[40]["people"][1]
        store = self.world()
        with store.transaction():
            store.conn.execute("UPDATE psychology SET empathy = 1 - empathy, integrity = 1 - integrity,"
                               " aggression = 1 - aggression WHERE npc_id = ?", (changed,))
            store.conn.execute("DELETE FROM trait WHERE npc_id = ?", (changed,))
        advance(store, default_config(), END)
        def acts(conn):
            rows = conn.execute("SELECT e.id, e.at, e.act, e.answer, e.place, e.mishap, s.npc_id,"
                                " t.npc_id, s.why, t.why, s.trust, s.affection, s.resentment, t.trust,"
                                " t.affection, t.resentment FROM encounter e JOIN encounter_side s ON"
                                " s.encounter_id = e.id AND s.role = 0 JOIN encounter_side t ON"
                                " t.encounter_id = e.id AND t.role = 1 ORDER BY e.id")
            return rows.fetchall()

        first = next(pair for pair in zip(acts(self.store.conn), acts(store.conn)) if pair[0] != pair[1])
        self.assertIn(changed, first[0][6:8] + first[1][6:8])
        if first[0][6:8] == first[1][6:8] and first[0][7] == changed:  # they only answered
            self.assertEqual(first[0][:3], first[1][:3])


class Choices(StoreCase):
    """How far who someone is may move a choice (M3 design, section 2)."""

    def share(self, *traits, quality=0.5, name="empathy", strong=(), mild=(), against=()):
        mind = Mind(frozenset(traits), {name: quality})
        factor, _ = pull(mind, strong, mild, against, (), name)
        weights = weigh([("yes", 1.0, factor), ("no", 1.0, 1.0)])
        return weights[0][1] / sum(weight for _, weight in weights)

    def test_the_approved_shares_of_an_even_choice(self):
        named = dict(strong=("Generous", "Compassionate"), mild=("Loyal",), against=("Selfish",))
        for expected, found in (
                (0.50, self.share(**named)), (0.60, self.share(quality=1.0, **named)),
                (0.40, self.share(quality=0.0, **named)), (0.67, self.share("Generous", **named)),
                (0.33, self.share("Selfish", **named)), (0.74, self.share("Generous", "Loyal", **named)),
                (0.75, self.share("Generous", "Compassionate", "Loyal", **named)),
                (0.50, self.share("Generous", "Selfish", **named)),
                (0.50, self.share("Curious", "Athletic", **named)),
                (0.67, self.share("Generous", quality=0.0, **named))):  # the trait says it already
            self.assertAlmostEqual(found, expected, 2)

    def test_personality_never_makes_one_option_more_than_three_times_as_likely(self):
        weights = dict(weigh([("help", 1.0, 3.0), ("argue", 1.0, 1 / 3), ("nothing", 1.0, 1.0)]))
        self.assertAlmostEqual(weights["help"] / weights["argue"], 3)
        self.assertAlmostEqual(weights["help"] / weights["nothing"], 3 ** 0.5)

    def test_the_quick_answers_are_the_plain_ones(self):
        """leanings, by_quality and says_yes beside pull, weigh and pick."""
        rolls = draw_many(3, 1, "x", 0, 8)
        names = list(social_rules.TRAITS)
        for number in range(1500):
            values = draw_many(3, number, "mind", 0, 8)
            traits = frozenset(names[int(v * 12)] for v in values[:number % 5])
            mind = Mind(traits, dict(zip(social_rules.QUALITIES, values[5:])))
            for asked, found in zip(social_rules.ASKED, social_rules.leanings(traits)):
                if isinstance(found, int):
                    name = social_rules.QUALITIES[found]
                    found = social_rules.by_quality(mind.qualities[name], name)
                self.assertEqual(found, pull(mind, *asked))
                plain = weigh([("yes", 5 + 60 * values[5], found[0]), ("no", 35, 1.0)])
                for roll in rolls:
                    options = [("a", 20 * values[6], found[0]), ("b", 20, 1.0),
                               ("c", 45, 3 - 2.6 * values[7])]
                    self.assertEqual(social_rules.decide(options, roll),
                                     social_rules.pick(weigh(options), roll))
                    self.assertEqual(
                        social_rules.says_yes(5 + 60 * values[5], found[0], 35, roll),
                        social_rules.pick(plain, roll) == "yes")

    def test_the_traits_have_the_numbers_of_the_catalog(self):
        text = (ROOT / "docs" / "npc-catalogs.md").read_text("utf-8")
        for name, number in social_rules.TRAITS.items():
            self.assertRegex(text, rf"(?m)\b{name}\b")
            self.assertTrue(1 <= number <= 72)
        self.assertEqual(len(set(social_rules.TRAITS.values())), 12)

    def test_draws_come_out_at_those_shares(self):
        options = weigh([("yes", 1.0, 2.0), ("no", 1.0, 1.0)])
        yes = sum(social_rules.pick(options, draw_many(1, n, "test", 0, 1)[0]) == "yes"
                  for n in range(20_000))
        self.assertAlmostEqual(yes / 20_000, 2 / 3, 1)


class WhoTheyAre(Worlds):
    def test_sex_changes_no_choice(self):
        store = self.world()
        with store.transaction():
            store.conn.execute("UPDATE npc SET sex = CASE sex WHEN 'f' THEN 'm' ELSE 'f' END")
        advance(store, default_config(), END)
        other = self.world("whole.save")
        for table in TABLES:
            rows = [s.conn.execute(f"SELECT * FROM {table} ORDER BY 1, 2").fetchall()
                    for s in (store, other)]
            self.assertEqual(*rows)

    def test_an_unrelated_trait_changes_no_choice(self):
        store = self.world()
        named = tuple(social_rules.TRAITS.values())
        with store.transaction():
            store.conn.execute("DELETE FROM trait WHERE trait_id NOT IN"
                               f" ({', '.join('?' * len(named))})", named)
        advance(store, default_config(), END)
        other = self.world("whole.save")
        self.assertEqual(*[s.conn.execute("SELECT * FROM encounter_side").fetchall()
                           for s in (store, other)])


class ANewWorld(StoreCase):
    def test_it_has_social_life_and_an_older_one_goes_on_without(self):
        saves = Saves(self.directory)
        saves.new_world("new", seed=3)
        saves.advance("new", "a", saves.status("new")["revision"], months=12)
        conn = player.open_read(self.directory / "new.save")
        self.addCleanup(conn.close)
        self.assertTrue(player.PlayerView(conn).overview()["social_life"])
        self.assertGreater(conn.execute("SELECT COUNT(*) FROM encounter").fetchone()[0], 500)

    def test_a_world_of_the_rules_before_this_opens_and_goes_on(self):
        path = self.directory / "before.save"
        create_world(path, seed=3, social=False)
        conn = sqlite3.connect(path)  # as the version before this one saved it
        conn.execute("UPDATE world_policy SET rules_version = 8, preset_version = 9,"
                     " settings = json_remove(settings, '$.social')")
        conn.commit()
        conn.close()
        store = self.track(open_save(path))
        advance(store, default_config(), YEAR)
        self.assertEqual(store.conn.execute("SELECT COUNT(*) FROM encounter").fetchone(), (0,))
