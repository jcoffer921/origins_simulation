"""Births and deaths by command, and what they do to work (N-016) and to what an advance remembers
(docs/superpowers/specs/2026-12-26-births-deaths-memory.md). No ordinary world has any yet."""
import os
import pathlib
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from unittest import mock

from origin.bench import vital
from origin.config import default_config
from origin.engine import changed, lifecycle, scheduler, social
from origin.engine.clock import DAY, YEAR
from origin.engine.hiring import Hiring
from origin.engine.desk import PlainDesk
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.store.people import add_household
from origin.store.work import (
    CHOOSING, DIED, FILLED, LAPSED, LOOKING, OFFERED, OPEN, OUT, RETIRED, SENT, WORKING)
from origin.world.region import create_world
from tests.helpers import StoreCase, engine, rust_built
from tests.memory_check import checked
from tests.town import CLERK, COOK, NURSE, Town, rules

ROOT = pathlib.Path(__file__).resolve().parents[1]
VERSIONS = ("python", "rust") if rust_built() else ("python",)
KEEN = {"seeker_bar": -100, "stay_bonus": 1000}  # who looks applies, and nobody leaves a job
EXPERT = (CLERK, 60, 0, 0)  # ranks above anyone without it


def everywhere(test):
    """Each case on the simple desk, on the fast one and in Rust, checking after every command that
    what was kept is what the save says. All of them must make one world."""
    def run(self):
        digests = {}
        for name, version, reference in (("simple", "python", True), *(
                (version, version, False) for version in VERSIONS)):
            with self.subTest(name), engine(version), checked(self) as self.commands:
                self.reference, self.towns = reference, []
                test(self)
                for town in self.towns:
                    self.assertEqual(check_invariants(town.store), [])
                digests[name] = [world_digest(town.store) for town in self.towns]
        self.assertEqual(len({tuple(found) for found in digests.values()}), 1, digests)
    run.__doc__, run.__name__ = test.__doc__, test.__name__
    return run


class Deaths(StoreCase):
    """Everything that a death ends at once (N-016)."""

    def town(self, **work) -> Town:
        path = self.directory / f"{len(list(self.directory.iterdir()))}.save"
        town = Town(path, rules(reference=self.reference, **(KEEN | work)))
        self.track(town.store)
        self.towns.append(town)
        return town

    @staticmethod
    def until(town, day):
        advance(town.store, town.config, int(day * DAY))

    @staticmethod
    def dies(town, who, day, *, reversible=False):
        """In the ordinary queue, so on a page with everything else."""
        with town.store.transaction():
            scheduler.schedule(town.store, due_time=int(day * DAY), kind="death",
                               priority=scheduler.DEMOGRAPHIC, subject_id=who,
                               payload={"reversible": reversible})

    def ended(self, town, who, state=OUT):
        """Nothing of their working life goes on."""
        self.assertEqual(town.one("SELECT state, accepted FROM worker WHERE npc_id = ?", who),
                         (state, None))
        for sql in ("SELECT 1 FROM job WHERE npc_id = ? AND ended IS NULL",
                    "SELECT 1 FROM search WHERE npc_id = ? AND ended IS NULL",
                    "SELECT 1 FROM post WHERE holder_id = ?",
                    "SELECT 1 FROM vacancy WHERE holder_id = ? AND state = 2",
                    "SELECT 1 FROM application WHERE npc_id = ? AND state IN (0, 1, 3)",
                    "SELECT 1 FROM applicant WHERE npc_id = ?",
                    "SELECT 1 FROM queue WHERE kind IN ('seek', 'promotion') AND subject_id = ?"):
            self.assertEqual(town.rows(sql, who), [], sql)

    @everywhere
    def test_someone_looking_for_work(self):
        town = self.town()
        who = town.person(state=LOOKING)
        self.dies(town, who, 3)
        self.until(town, 90)
        self.ended(town, who)
        self.assertEqual(town.rows("SELECT ended, result FROM search"), [(3 * DAY, 3)])

    @everywhere
    def test_someone_who_applied_is_no_applicant_any_more(self):
        town = self.town()
        other, expert = town.person(state=LOOKING), town.person(state=LOOKING, skills=[EXPERT])
        town.post(closes=5 * DAY)
        self.dies(town, expert, 3)
        self.until(town, 4)
        self.ended(town, expert)
        self.assertEqual(town.rows("SELECT npc_id, state FROM application ORDER BY npc_id"),
                         [(other, SENT), (expert, LAPSED)])
        self.until(town, 60)
        self.assertEqual(town.rows("SELECT npc_id FROM job"), [(other,)])
        self.assertIn('"other_qualified_applicants": 0', town.one(
            "SELECT payload FROM event WHERE kind = 'hiring'")[0])
        self.assertEqual(town.one("SELECT outcome FROM refusal WHERE npc_id = ?", expert),
                         (LAPSED,))

    @everywhere
    def test_someone_who_held_an_offer(self):
        town = self.town()
        other, expert = town.person(state=LOOKING), town.person(state=LOOKING, skills=[EXPERT])
        town.post(closes=5 * DAY)
        self.dies(town, expert, 6)
        self.until(town, 6.5)
        self.ended(town, expert)
        self.assertEqual(town.one("SELECT state FROM vacancy"), (CHOOSING,))
        self.until(town, 7.5)  # the next is asked a day later
        self.assertEqual(town.one("SELECT state FROM application WHERE npc_id = ?", other),
                         (OFFERED,))
        self.until(town, 60)
        self.assertEqual(town.rows("SELECT npc_id FROM job"), [(other,)])

    @everywhere
    def test_someone_who_had_accepted(self):
        town = self.town()
        other, expert = town.person(state=LOOKING), town.person(state=LOOKING, skills=[EXPERT])
        town.post(closes=5 * DAY)
        self.dies(town, expert, 13)
        self.until(town, 13.5)
        self.ended(town, expert)
        self.assertEqual(town.one("SELECT state, holder_id, starts_at FROM vacancy"),
                         (CHOOSING, None, None))
        self.until(town, 60)
        self.assertEqual(town.rows("SELECT npc_id FROM job"), [(other,)])

    @everywhere
    def test_someone_due_to_start_that_same_second(self):
        town = self.town()
        other, expert = town.person(state=LOOKING), town.person(state=LOOKING, skills=[EXPERT])
        town.post(closes=5 * DAY)
        self.dies(town, expert, 26)  # closed on day 5, accepted on day 12, starts on day 26
        self.until(town, 25)
        self.assertEqual(town.one("SELECT holder_id, starts_at FROM vacancy"), (expert, 26 * DAY))
        self.until(town, 26)
        self.ended(town, expert)
        self.assertEqual(town.rows("SELECT 1 FROM job"), [])
        self.until(town, 80)
        self.assertEqual(town.rows("SELECT npc_id FROM job"), [(other,)])

    @everywhere
    def test_someone_at_work_whose_post_is_advertised_at_once(self):
        town = self.town()
        who = town.person(age=40)
        post = town.post(holder=who)
        self.dies(town, who, 10)
        self.until(town, 11)
        self.ended(town, who)
        self.assertEqual(town.one("SELECT ended, why FROM job"), (10 * DAY, DIED))
        self.assertEqual(town.one("SELECT worked FROM proficiency WHERE npc_id = ?", who),
                         (YEAR // 2 + 10 * DAY,))
        death, = town.one("SELECT id FROM event WHERE kind = 'death'")
        self.assertEqual(town.one("SELECT post_id, state, opened_at, cause_event_id FROM vacancy"),
                         (post, OPEN, 10 * DAY, death))
        # The death says it. Nobody left or lost a job, and nobody at home is told of one.
        self.assertEqual(town.rows("SELECT kind FROM event WHERE kind IN ('left_job', 'job_loss',"
                                   " 'retirement')"), [])

    @everywhere
    def test_a_worker_who_had_applied_and_accepted_elsewhere(self):
        town = self.town(stay_bonus=-1000)
        who = town.person(age=40, skills=[EXPERT])
        old, new = town.post(COOK, holder=who), town.post(closes=5 * DAY)
        with town.store.transaction():
            hiring = Hiring(town.store, PlainDesk(town.store, town.config.work))
            hiring.look(hiring.desk.person(who))
        self.dies(town, who, 14)
        self.until(town, 13)
        self.assertEqual(town.one("SELECT accepted FROM worker"), (new,))
        self.until(town, 14.5)
        self.ended(town, who)
        self.assertEqual(town.rows("SELECT post_id, state FROM vacancy ORDER BY id"),
                         [(new, CHOOSING), (old, OPEN)])

    @everywhere
    def test_a_post_that_ends_soon_is_not_advertised(self):
        town = self.town()
        who = town.person(age=40)
        town.post(holder=who)
        town.store.conn.execute("UPDATE post SET cut_at = ?, cut_why = 1", (60 * DAY,))
        town.queue(60 * DAY, 12, "job_end", who, {"post": 1, "why": "lost"})
        self.dies(town, who, 10)
        self.until(town, 90)
        self.ended(town, who)
        self.assertEqual(town.rows("SELECT 1 FROM vacancy"), [])
        self.assertEqual(town.rows("SELECT why FROM job"), [(DIED,)])

    @everywhere
    def test_someone_retired_and_someone_waiting_for_training(self):
        town = self.town()
        old, young = town.person(age=70, state=RETIRED), town.person(age=17)
        with town.store.transaction():
            town.store.conn.execute("INSERT INTO retirement VALUES (?, ?)", (old, -YEAR))
            town.store.conn.execute("INSERT INTO applicant VALUES (?, ?, 2026, NULL, NULL)",
                                    (young, town.near))
        self.dies(town, old, 3)
        self.dies(town, young, 4)
        self.until(town, 10)
        self.ended(town, old, RETIRED)
        self.assertEqual(town.rows("SELECT 1 FROM applicant"), [])

    @everywhere
    def test_two_deaths_in_one_second(self):
        """Two applicants of one round, and a worker whose post they might have had."""
        town = self.town()
        people = [town.person(state=LOOKING, skills=[EXPERT]) for _ in range(3)]
        holder = town.person(age=50)
        town.post(closes=5 * DAY)
        town.post(COOK, holder=holder)
        for who in (people[2], people[0], holder):
            self.dies(town, who, 3)
        self.until(town, 90)
        for who in (people[0], people[2], holder):
            self.ended(town, who)
        self.assertEqual({row[0] for row in town.rows("SELECT npc_id FROM job WHERE started > 0")},
                         {people[1]})
        self.assertEqual(self.commands, 3)

    @everywhere
    def test_a_birth_and_a_death_in_one_household(self):
        town = self.town()
        home = add_household(town.store, town.near)
        mother, other = (town.person(sex=sex, age=30, household=home, state=LOOKING)
                         for sex in "fm")
        town.post(closes=5 * DAY)
        lifecycle.conceive(town.store, command_key="c", gestating_id=mother, other_id=other,
                           expected=2, due_time=3 * DAY)
        self.dies(town, other, 3)
        self.dies(town, mother, 4)
        self.until(town, 40)
        self.ended(town, mother)
        self.ended(town, other)
        self.assertEqual(town.rows("SELECT household_id FROM npc WHERE birth_time = ?", 3 * DAY),
                         [(home,), (home,)])
        self.assertEqual(self.commands, 3)

    @everywhere
    def test_a_restoration_on_the_same_page(self):
        """The restoration code stays as it is. What they get back is OPEN, so this only shows
        that nothing breaks and that they are not left half in a job."""
        town = self.town()
        who = town.person(state=LOOKING)
        rival = town.person(state=LOOKING)
        town.post(closes=5 * DAY)
        self.dies(town, who, 3, reversible=True)
        self.until(town, 3.5)
        self.assertEqual(lifecycle.restore_death(
            town.store, command_key="back", npc_id=who, config=town.config).status, "accepted")
        self.until(town, 90)
        self.ended(town, who)
        self.assertEqual(town.rows("SELECT npc_id FROM job"), [(rival,)])

    @everywhere
    def test_the_end_of_a_restoration_window(self):
        town = self.town()
        who = town.person(state=LOOKING)
        self.dies(town, who, 3, reversible=True)
        self.until(town, 10)
        self.ended(town, who)
        self.assertEqual(town.rows("SELECT 1 FROM restoration_hold"), [])
        self.assertEqual(self.commands, 2)

    @everywhere
    def test_a_death_in_the_first_second_of_a_job(self):
        """Only a command from outside can do this: in the queue a death comes first. A job is at
        least a second long in the save."""
        town = self.town()
        who = town.person(state=LOOKING)
        town.post(closes=5 * DAY)
        self.until(town, 26)
        self.assertEqual(town.one("SELECT started FROM job"), (26 * DAY,))
        lifecycle.record_death(town.store, command_key="d", npc_id=who, reversible=False,
                               config=town.config)
        self.ended(town, who)
        self.assertEqual(town.one("SELECT ended, why FROM job"), (26 * DAY + 1, DIED))


class Worlds(StoreCase):
    """2,000 people, a year and a half, 60 births and 60 deaths, of which 12 can be undone."""
    END = round(1.5 * YEAR)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.start = pathlib.Path(folder.name) / "start"
        create_world(cls.start, seed=11)
        store = open_save(cls.start)
        vital.schedule(store, births=60, deaths=60, until=cls.END, reversible=12)
        store.close()
        shutil.copyfile(cls.start, cls.start.with_suffix(".save"))
        store = open_save(cls.start.with_suffix(".save"))
        with engine("python"), reload_everything():
            advance(store, default_config(), cls.END)
        cls.expected = world_digest(store)
        cls.checks = check_invariants(store)
        cls.small_moments = store.conn.execute("SELECT COUNT(*) FROM encounter").fetchone()[0]
        store.close()

    def world(self):
        path = self.directory / f"{len(list(self.directory.iterdir()))}.save"
        shutil.copyfile(self.start, path)
        return self.track(open_save(path))

    def played(self, version, step=None, reopen=False, **change):
        import dataclasses
        store, config = self.world(), dataclasses.replace(default_config(), **change)
        while store.sim_time < self.END:
            pages = iter(range(1))
            with engine(version):
                advance(store, config, min(self.END, store.sim_time + (step or self.END)),
                        should_stop=(lambda: next(pages, None) is None) if reopen else lambda: False)
            if reopen:
                path = store.path
                store.close()
                store = self.track(open_save(path))
        self.assertEqual(check_invariants(store), [])
        self.assertEqual(world_digest(store), self.expected, (version, step, reopen, change))

    def test_the_world_that_reloads_everything_is_sound_and_lively(self):
        self.assertEqual(self.checks, [])
        self.assertGreater(self.small_moments, 500)

    def test_what_is_kept_is_what_the_save_says_after_every_command(self):
        for version in VERSIONS:
            with checked(self) as commands:
                self.played(version)
            self.assertEqual(commands, 60 + 60 + 12, version)

    def test_nothing_is_read_again_for_everyone(self):
        from origin.engine import desk, rust_page
        for version, owner, name in (("python", desk.Desk, "_open"), ("rust", rust_page, "_world")):
            if version in VERSIONS:
                with mock.patch.object(owner, name, autospec=True,
                                       side_effect=getattr(owner, name)) as read, \
                        mock.patch.object(social, "Social", side_effect=social.Social) as people:
                    self.played(version)
                self.assertEqual((read.call_count, people.call_count), (1, 1), version)

    def test_skipped_stepped_and_paged(self):
        for version in VERSIONS:
            for change in ({"step": 17 * DAY + 5}, {"page_size": 150},
                           {"page_span_seconds": 3 * DAY}):
                self.played(version, **change)
        self.played("python", hiring_reference=True)

    def test_closed_and_reopened_after_every_page(self):
        for version in VERSIONS:
            self.played(version, reopen=True, page_size=900)

    def test_killed_while_saving_and_carried_on_by_either_version(self):
        for first in range(len(VERSIONS)):
            store = self.world()
            path = store.path
            store.close()
            for time in range(4):
                done = subprocess.run(
                    [sys.executable, "-c", KILLED, str(path), str(5 + 9 * time), str(self.END)],
                    env=os.environ | {"PYTHONPATH": str(ROOT / "src"),
                                      "ORIGIN_ENGINE": VERSIONS[(first + time) % len(VERSIONS)]},
                    capture_output=True, text=True)
                self.assertEqual(done.returncode, 9, done.stderr)
            store = self.track(open_save(path))
            self.assertLess(store.sim_time, self.END)
            self.assertEqual(check_invariants(store), [])
            with engine(VERSIONS[first]):
                advance(store, default_config(), self.END)
            self.assertEqual(world_digest(store), self.expected)


# Dies without any clean-up in the middle of a birth or death, after so many of them.
KILLED = """
import dataclasses, os, pathlib, sys
from origin.config import default_config
from origin.engine import population
from origin.engine.scheduler import advance
from origin.store.db import open_save
real, calls, last = population.move, [], int(sys.argv[2])
def dying(*arguments, **changes):
    real(*arguments, **changes)
    calls.append(1)
    if len(calls) == last:
        os._exit(9)
population.move = dying
advance(open_save(pathlib.Path(sys.argv[1])), dataclasses.replace(default_config(), page_size=300),
        int(sys.argv[3]))
"""


def reload_everything():
    """As if no command ever said what it changed: right, and slow."""
    return mock.patch.object(changed, "tell", lambda store, what: None)


class SmallMoments(StoreCase):
    """What the step between people remembers, across births and deaths."""

    def test_a_meeting_that_was_due_with_someone_who_died(self):
        """The world is closed between the death and the day they would have met again."""
        for version in VERSIONS:
            path = self.directory / f"{version}.save"
            create_world(path, seed=11)
            store = self.track(open_save(path))
            with engine(version):
                advance(store, default_config(), YEAR // 2)
                at, one, _, _ = store.conn.execute(
                    "SELECT * FROM meeting_due ORDER BY at DESC LIMIT 1").fetchone()
                lifecycle.record_death(store, command_key="d", npc_id=one, reversible=False,
                                       config=default_config())
                if store.sim_time + 60 < at:
                    advance(store, default_config(), store.sim_time + 60)
                advance(store, default_config(), at + DAY)
            self.assertEqual(check_invariants(store), [])
            self.assertEqual(store.conn.execute(
                "SELECT COUNT(*) FROM encounter e JOIN encounter_side s ON s.encounter_id = e.id"
                " JOIN npc n ON n.id = s.npc_id WHERE e.at > n.death_time").fetchone(), (0,))

    def test_whoever_dies_leaves_their_regular_meetings_even_if_nothing_else_happens(self):
        for version in VERSIONS:
            path = self.directory / f"{version}.save"
            create_world(path, seed=11)
            store = self.track(open_save(path))
            with engine(version):
                advance(store, default_config(), YEAR // 2)
                one, = store.conn.execute("SELECT npc_id FROM regular_member WHERE left_at IS NULL ORDER BY npc_id LIMIT 1").fetchone()
                lifecycle.record_death(store, command_key="d", npc_id=one, reversible=False, config=default_config())
                died = store.sim_time
                advance(store, default_config(), died + 1)
            self.assertEqual(store.conn.execute("SELECT COUNT(*) FROM encounter WHERE at > ?", (died,)).fetchone(), (0,))
            self.assertEqual(store.conn.execute("SELECT DISTINCT left_at FROM regular_member WHERE npc_id = ? AND (left_at IS NULL OR"
                                                " left_at >= ?)", (one, died)).fetchall(), [(died,)])

    def test_a_child_born_during_one_long_advance_joins_in_at_six(self):
        digests = set()
        for number, (version, step) in enumerate((version, step) for version in VERSIONS
                                                 for step in (7 * YEAR, YEAR)):
            path = self.directory / f"{number}.save"
            create_world(path, seed=11)
            store = self.track(open_save(path))
            vital.schedule(store, births=40, deaths=20, until=YEAR // 2)
            with engine(version):
                while store.sim_time < 7 * YEAR:
                    advance(store, default_config(), min(7 * YEAR, store.sim_time + step))
            digests.add(world_digest(store))
            self.assertGreater(store.conn.execute(
                "SELECT COUNT(*) FROM encounter_side s JOIN npc n ON n.id = s.npc_id"
                " WHERE n.birth_time > 0").fetchone()[0], 0)
            store.close()
        self.assertEqual(len(digests), 1)
