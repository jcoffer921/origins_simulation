"""The starting world: school, work, skills, means, beliefs and aspirations, all consistent."""
import collections
import pathlib
import tempfile

from origin.engine import aspirations, calendar
from origin.engine.clock import DAY, YEAR
from origin.engine.occupations import OCCUPATIONS
from origin.engine.population import check_invariants
from origin.store.db import create_save, open_save
from origin.store.digest import world_digest
from origin.store.work import LOOKING, OUT, RETIRED, WORKING
from origin.world.region import create_world
from origin.world.synthetic import generate
from tests.helpers import StoreCase


class StartingWork(StoreCase):
    def world(self, name="w.save", seed=2026):
        create_world(self.directory / name, seed=seed)
        return self.track(open_save(self.directory / name))

    def rows(self, sql, *values):
        return self.store.conn.execute(sql, values).fetchall()

    @classmethod
    def setUpClass(cls):
        """One world for the tests that only read it."""
        cls.folder = tempfile.TemporaryDirectory()
        path = pathlib.Path(cls.folder.name) / "shared.save"
        create_world(path, seed=2026)
        cls.shared = open_save(path)

    @classmethod
    def tearDownClass(cls):
        cls.shared.close()
        cls.folder.cleanup()

    def setUp(self):
        super().setUp()
        self.store = self.shared

    def test_the_world_is_sound(self):
        self.assertEqual(check_invariants(self.store), [])
        self.assertEqual(self.rows("PRAGMA foreign_key_check"), [])

    def test_every_grown_person_out_of_school_stands_somewhere(self):
        states = dict(self.rows("SELECT state, COUNT(*) FROM worker GROUP BY state"))
        self.assertEqual(set(states), {WORKING, LOOKING, OUT, RETIRED})
        busy = {row[0] for row in self.rows("SELECT npc_id FROM education WHERE ended IS NULL")}
        placed = {row[0] for row in self.rows("SELECT npc_id FROM worker")}
        self.assertEqual(busy & placed, set())
        for npc_id, born in self.rows("SELECT id, birth_time FROM npc"):
            if calendar.age(born, 0) >= 20:
                self.assertIn(npc_id, busy | placed)

    def test_each_present_job_holds_one_post_that_matches_it(self):
        self.assertEqual(self.rows(
            "SELECT 1 FROM job j LEFT JOIN post p ON p.id = j.post_id WHERE j.ended IS NULL AND"
            " (p.holder_id IS NOT j.npc_id OR p.workplace_id != j.workplace_id"
            "  OR p.occupation != j.occupation)"), [])
        self.assertEqual(self.rows("SELECT 1 FROM job WHERE ended IS NOT NULL AND post_id NOTNULL"),
                         [])

    def test_empty_posts_are_advertised_and_seekers_have_a_date_to_look(self):
        empty = self.rows("SELECT COUNT(*) FROM post WHERE holder_id IS NULL")[0][0]
        self.assertGreater(empty, 10)
        self.assertEqual(self.rows("SELECT COUNT(*) FROM vacancy WHERE state = 0"), [(empty,)])
        queued = dict(self.rows("SELECT kind, COUNT(*) FROM queue GROUP BY kind"))
        self.assertEqual(queued["vacancy_close"], empty)
        self.assertEqual(queued["seek"], self.rows(
            "SELECT COUNT(*) FROM worker WHERE state = ?", LOOKING)[0][0])

    def test_skill_comes_from_the_recorded_past(self):
        worked = collections.Counter()
        for npc_id, occupation, started, ended in self.rows(
                "SELECT npc_id, occupation, started, ended FROM job WHERE ended IS NOT NULL"):
            worked[npc_id, occupation] += ended - started
        qualified = set(self.rows("SELECT npc_id, occupation FROM education WHERE completed = 1"
                                  " AND occupation > 0"))
        for npc_id, occupation, taught, seconds, certified in self.rows(
                "SELECT * FROM proficiency"):
            self.assertEqual(seconds, worked[npc_id, occupation])
            self.assertEqual(bool(certified), (npc_id, occupation) in qualified)
            self.assertLessEqual(taught, 60)

    def test_someone_who_left_training_early_has_skill_but_no_qualification(self):
        found = self.rows("SELECT p.taught, p.qualified FROM education e JOIN proficiency p"
                          " ON p.npc_id = e.npc_id AND p.occupation = e.occupation"
                          " WHERE e.completed = 0")
        self.assertTrue(found)
        self.assertTrue(any(taught > 0 for taught, _ in found))
        self.assertEqual({qualified for _, qualified in found}, {0})

    def test_aspirations_follow_the_approved_mix_and_start_unfulfilled(self):
        held = collections.Counter(row[0] for row in self.rows("SELECT npc_id FROM aspiration"))
        adults = [i for i, born in self.rows("SELECT id, birth_time FROM npc")
                  if calendar.age(born, 0) >= 16]
        shares = collections.Counter(held[i] for i in adults)
        for number, share in enumerate((0.25, 0.25, 0.20, 0.15, 0.10, 0.05)):
            self.assertAlmostEqual(shares[number] / len(adults), share, delta=0.05)
        self.assertEqual(self.rows("SELECT 1 FROM aspiration a JOIN npc n ON n.id = a.npc_id"
                                   " WHERE a.formed_at >= 0 OR a.formed_at < n.birth_time + ?",
                                   10 * 365 * DAY), [])
        self.assertEqual(self.rows("SELECT 1 FROM aspiration GROUP BY npc_id, entry, target"
                                   " HAVING COUNT(*) > 1"), [])
        # Nobody who already holds a senior post dreams of getting one.
        self.assertEqual(self.rows(
            "SELECT 1 FROM aspiration a JOIN job j ON j.npc_id = a.npc_id AND j.ended IS NULL"
            " WHERE a.entry IN (?, ?) AND (j.senior_at IS NOT NULL OR j.grade = 2)",
            aspirations.RECOGNITION, aspirations.LEAD), [])

    def test_an_origin_is_named_only_when_a_record_supports_it(self):
        lost = {row[0] for row in self.rows("SELECT npc_id FROM job WHERE why = 2")}
        for npc_id, origin in self.rows("SELECT npc_id, origin FROM aspiration"):
            self.assertTrue(origin == "not recorded" or (origin == "job loss" and npc_id in lost))

    def test_nobody_worked_in_an_occupation_before_it_existed(self):
        for occupation, started in self.rows("SELECT occupation, started FROM job"):
            self.assertGreaterEqual(calendar.to_date(started).year,
                                    OCCUPATIONS[occupation].earliest)

    def test_identity_shapes_no_life(self):
        """The same seed with every sex swapped gives the same school, work and means."""
        before = {t: self.rows(f"SELECT * FROM {t} ORDER BY 1, 2") for t in (
            "job", "education", "aspiration", "belief", "proficiency")}
        from unittest import mock

        from origin.world import region
        real = region.people.insert_person

        def swapped(store, *, sex, **rest):
            return real(store, sex={"f": "m", "m": "f"}[sex], **rest)

        with mock.patch.object(region.people, "insert_person", swapped):
            self.store = self.world("swapped.save")
        for table, rows in before.items():
            self.assertEqual(self.rows(f"SELECT * FROM {table} ORDER BY 1, 2"), rows, table)

    def test_same_seed_same_world_in_the_benchmark_too(self):
        digests = []
        for name in ("a", "b"):
            store = self.track(create_save(self.directory / f"{name}.save", seed=4, cap=2200,
                                           scheduling="event"))
            generate(store, living=2000, dead=100, work=True)
            self.assertEqual(check_invariants(store), [])
            digests.append(world_digest(store))
        self.assertEqual(*digests)

    def test_the_shares_are_near_the_approved_ones(self):
        """At 2,000 people chance is large, so the limits are wide."""
        people = working = looking = 0
        for born, state in self.rows("SELECT n.birth_time, w.state FROM npc n LEFT JOIN worker w"
                                     " ON w.npc_id = n.id"):
            if 18 <= -born / YEAR < 65:
                people += 1
                working += state == WORKING
                looking += state == LOOKING
        self.assertAlmostEqual(working / people, 0.74, delta=0.06)
        self.assertAlmostEqual(looking / (working + looking), 0.053, delta=0.025)
