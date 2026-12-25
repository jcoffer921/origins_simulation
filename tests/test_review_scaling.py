"""Stage 0.5: what a review does depends on the time since the last one."""
import dataclasses

from origin.config import load_config
from origin.engine import levels, routine
from origin.engine.clock import DAY, YEAR
from origin.engine.scheduler import advance
from tests.helpers import StoreCase, build_world

MONTH = 30 * DAY


class Formulas(StoreCase):
    def test_one_month_matches_the_old_rule(self):
        self.assertAlmostEqual(routine.drift(0.2, 0.9, MONTH, MONTH), (0.2 + 0.9) / 2)
        self.assertAlmostEqual(routine.chance(0.01, MONTH, MONTH), 0.01)

    def test_quarter_chance_equals_three_months(self):
        self.assertAlmostEqual(routine.chance(0.01, 3 * MONTH, MONTH), 1 - 0.99 ** 3)

    def test_extremes_stay_in_range(self):
        self.assertEqual(routine.chance(0.5, 0, MONTH), 0)
        self.assertLessEqual(routine.chance(0.5, 10_000 * MONTH, MONTH), 1)
        for elapsed in (DAY, MONTH, 100 * MONTH):
            for value in (0.0, 1.0):
                for roll in (0.0, 0.999999):
                    self.assertTrue(0 <= routine.drift(value, roll, elapsed, MONTH) <= 1)


class InTheWorld(StoreCase):
    def milestones(self, days, name):
        store = self.new_store(cap=4000, name=name)
        build_world(store, 2000)
        config = load_config()
        config = dataclasses.replace(config, p_escalate=0.0, review_interval_seconds={
            **config.review_interval_seconds, "background": days * DAY})
        # People are queued at the default spacing; re-queue them at this one.
        for npc_id in range(1, 2001):
            levels.escalate(store, config, npc_id, "background", "test")
        advance(store, config, 2 * YEAR)
        return store.conn.execute(
            "SELECT COUNT(*) FROM event WHERE kind = 'milestone'").fetchone()[0]

    def test_milestones_do_not_depend_on_review_frequency(self):
        monthly = self.milestones(30, "monthly.save")
        quarterly = self.milestones(90, "quarterly.save")
        self.assertLess(abs(monthly - quarterly) / monthly, 0.15)

    def test_an_early_review_counts_only_the_time_that_passed(self):
        store = self.new_store()
        (npc_id,), _, _ = build_world(store, 1)
        config = load_config()
        levels.escalate(store, config, npc_id, "high_impact", "test")
        seen = []
        real = routine.chance

        def spy(p, elapsed, reference):
            seen.append(elapsed)
            return real(p, elapsed, reference)

        routine.chance = spy
        self.addCleanup(setattr, routine, "chance", real)
        advance(store, config, DAY)
        self.assertEqual(seen[0], DAY)
