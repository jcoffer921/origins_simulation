"""One world, however it is computed: simple or fast, any page length, stepped, or killed."""
import dataclasses
import shutil

from origin.bench import jobs
from origin.config import default_config
from origin.engine.clock import DAY, YEAR
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.world.region import create_world
from tests.helpers import StoreCase


class SameWorld(StoreCase):
    def setUp(self):
        super().setUp()
        self.base = {}

    def played(self, seed, load=False, step=None, stop_after=None, **change):
        path = self.directory / f"{seed}-{len(list(self.directory.iterdir()))}.save"
        if seed not in self.base:
            self.base[seed] = self.directory / f"base-{seed}.start"
            create_world(self.base[seed], seed=seed)
            if load:
                store, rules = open_save(self.base[seed]), default_config().work
                jobs.schedule_departures(store, rules, 72)
                jobs.schedule_entries(store, rules)
                store.close()
        shutil.copyfile(self.base[seed], path)
        config = dataclasses.replace(default_config(), **change)
        store = self.track(open_save(path))
        end = round(1.5 * YEAR)
        while store.sim_time < end:
            pages = iter(range(stop_after or 0))
            advance(store, config, min(end, store.sim_time + (step or end)),
                    should_stop=lambda: stop_after is not None and next(pages, None) is None)
            if stop_after is not None:  # forget everything held in memory
                store.close()
                store = self.track(open_save(path))
        self.assertEqual(check_invariants(store), [])
        self.assertGreater(store.conn.execute(
            "SELECT COUNT(*) FROM event WHERE kind = 'hiring'").fetchone()[0], 20)
        return world_digest(store)

    def test_a_simple_and_a_fast_world_are_one(self):
        for seed, load in ((3, False), (5, True)):
            fast = self.played(seed, load)
            self.assertEqual(self.played(seed, load, hiring_reference=True), fast)
            self.assertEqual(self.played(seed, load, hiring_reference=True, page_size=97), fast)

    def test_page_lengths_and_steps_are_one_world(self):
        whole = self.played(3, True)
        for step, change in ((None, {"page_size": 1}), (None, {"page_size": 200}),
                             (17 * DAY + 5, {}), (None, {"page_span_seconds": 3 * DAY}),
                             (None, {"page_span_seconds": 90 * DAY})):
            self.assertEqual(self.played(3, True, step, **change), whole, (step, change))

    def test_stopping_and_reopening_between_any_two_pages_is_one_world(self):
        whole = self.played(3, True)
        self.assertEqual(self.played(3, True, stop_after=1, page_size=600), whole)
