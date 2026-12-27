"""The labelled job losses that tests add to the ones the world has of its own."""
import dataclasses

from origin.bench import jobs
from origin.config import default_config
from origin.engine.clock import YEAR
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.store.db import create_save
from origin.store.digest import world_digest
from origin.store.work import WORKING
from origin.world.synthetic import generate
from tests.helpers import StoreCase


class Load(StoreCase):
    def test_losses_are_labelled_and_each_person_loses_once(self):
        store = self.track(create_save(self.directory / "d.save", seed=4, cap=4100,
                                       scheduling="event"))
        generate(store, living=4000, dead=10, work=True)
        jobs.schedule_losses(store, 80)
        rows = store.conn.execute("SELECT q.subject_id, q.due_time, q.payload, w.state FROM queue q"
                                  " JOIN worker w ON w.npc_id = q.subject_id"
                                  " WHERE q.kind = 'job_end'").fetchall()
        self.assertEqual(len({row[0] for row in rows}), 80)
        self.assertTrue(all(0 < when <= YEAR and '"load"' in payload and state == WORKING
                            for _, when, payload, state in rows))

    def test_the_whole_load_gives_one_world_simple_or_fast(self):
        digests = set()
        for reference in (False, True):
            store = self.track(create_save(self.directory / f"{reference}.save", seed=4, cap=1700,
                                           scheduling="event"))
            generate(store, living=1500, dead=10, work=True)
            config = dataclasses.replace(default_config(), hiring_reference=reference)
            for year in range(2):
                jobs.schedule_losses(store, 30)
                advance(store, config, (year + 1) * YEAR)
                self.assertEqual(check_invariants(store), [])
            self.assertGreater(store.conn.execute("SELECT COUNT(*) FROM worker WHERE state = ?",
                                                  (WORKING,)).fetchone()[0], 100)
            digests.add(world_digest(store))
        self.assertEqual(len(digests), 1)
