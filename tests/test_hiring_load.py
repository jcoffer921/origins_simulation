"""What the benchmark adds: departures and people finishing school or training, labelled."""
import dataclasses

from origin.bench import jobs
from origin.config import default_config
from origin.engine.clock import DAY, YEAR
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.store.db import create_save, open_save
from origin.store.digest import world_digest
from origin.store.work import LOOKING, OUT, WORKING
from origin.world.region import create_world
from origin.world.synthetic import generate
from tests.helpers import StoreCase
from tests.town import NURSE, Town, rules


class Entering(StoreCase):
    def test_a_school_leaver_joins_and_may_look_at_once(self):
        for reference in (False, True):
            for share, state in ((1, LOOKING), (0, OUT)):
                town = Town(self.directory / f"{reference}{share}.save", rules(
                    reference=reference, seek_at_once={"lost": 1, "left": 1, "education": share}))
                self.track(town.store)
                who = town.person(age=19)
                school = (-13 * YEAR, 0, None, None)
                town.store.conn.execute("INSERT INTO education VALUES (?, ?, ?, ?, ?)",
                                        (who, *school))
                jobs.schedule_entry(town.store, who, 10 * DAY, education=[
                    [-13 * YEAR, 0, -400 * DAY, 1], [-300 * DAY, NURSE, 10 * DAY, 1]],
                    skill=[NURSE, 32, 0, 1])
                town.advance(11)
                self.assertEqual(town.one("SELECT state, since FROM worker"), (state, 10 * DAY))
                self.assertEqual(town.rows("SELECT * FROM proficiency"), [(who, NURSE, 32, 0, 1)])
                self.assertEqual(town.rows("SELECT occupation, ended FROM education"),
                                 [(0, -400 * DAY), (NURSE, 10 * DAY)])
                self.assertEqual(check_invariants(town.store), [])

    def test_departures_follow_the_approved_shares_and_older_workers_are_extra(self):
        store = self.track(create_save(self.directory / "d.save", seed=4, cap=4100,
                                       scheduling="event"))
        generate(store, living=4000, dead=10, work=True)
        rules = default_config().work
        causes = jobs.schedule_departures(store, rules, 144)
        ages = [-born / YEAR for born, in store.conn.execute(
            "SELECT n.birth_time FROM queue q JOIN npc n ON n.id = q.subject_id"
            " WHERE q.kind = 'job_end'")]
        self.assertEqual(sum(18 <= age < 65 for age in ages), 144)
        self.assertEqual(sum(causes.values()), len(ages))
        old = store.conn.execute("SELECT COUNT(*) FROM worker w JOIN npc n ON n.id = w.npc_id"
                                 " WHERE w.state = ? AND n.birth_time <= ?",
                                 (WORKING, -65 * YEAR)).fetchone()[0]
        self.assertAlmostEqual(sum(age >= 65 for age in ages) / old, 0.27, delta=0.09)
        self.assertGreater(causes["left"], causes["lost"])

    def test_the_year_brings_those_whose_education_ends_in_it_at_school_dates(self):
        create_world(self.directory / "w.save", seed=2026)
        store = self.track(open_save(self.directory / "w.save"))
        config = default_config()
        placed = {row[0] for row in store.conn.execute("SELECT npc_id FROM worker")}
        count = jobs.schedule_entries(store, config.work)
        due = store.conn.execute("SELECT subject_id, due_time FROM queue"
                                 " WHERE kind = 'work_entry'").fetchall()
        self.assertEqual(len(due), count)
        self.assertGreater(count, 5)
        self.assertEqual({who for who, _ in due} & placed, set())
        self.assertTrue(all(0 < when <= YEAR for _, when in due))
        ends_in_june = sum(DAY * 170 < when < DAY * 182 for _, when in due)
        self.assertGreater(ends_in_june / count, 0.7)
        self.assertEqual(jobs.schedule_entries(store, config.work), 0)  # each person once

    def test_the_whole_load_gives_one_world_simple_or_fast(self):
        digests = set()
        for reference in (False, True):
            store = self.track(create_save(self.directory / f"{reference}.save", seed=4, cap=1700,
                                           scheduling="event"))
            generate(store, living=1500, dead=10, work=True)
            config = dataclasses.replace(default_config(), hiring_reference=reference)
            for year in range(2):
                jobs.schedule_departures(store, config.work, 60)
                self.assertGreater(jobs.schedule_entries(store, config.work), 0)
                advance(store, config, (year + 1) * YEAR)
                self.assertEqual(check_invariants(store), [])
            self.assertGreater(store.conn.execute("SELECT COUNT(*) FROM worker WHERE state = ?",
                                                  (WORKING,)).fetchone()[0], 100)
            digests.add(world_digest(store))
        self.assertEqual(len(digests), 1)
