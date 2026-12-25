"""Stage 0.5: what a review does depends on the time since the last one."""
import dataclasses

from origin.config import load_config
from origin.engine import levels, lifecycle, routine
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


class RestoredPerson(StoreCase):
    """Time spent dead is not time lived, so no review may count it."""

    def die_and_return(self, store, config, npc_id):
        """Dies now and is restored exactly one day later."""
        lifecycle.record_death(store, command_key="die", npc_id=npc_id, reversible=True,
                               config=config)
        advance(store, config, store.sim_time + DAY)
        result = lifecycle.restore_death(store, command_key="back", npc_id=npc_id, config=config)
        self.assertEqual(result.status, "accepted", result.reason)

    def next_review(self, store, npc_id):
        return store.conn.execute(
            "SELECT due_time FROM queue WHERE kind = 'routine' AND subject_id = ?",
            (npc_id,)).fetchone()[0]

    def test_first_review_after_restoration_counts_only_time_alive(self):
        store = self.new_store()
        (npc_id,), _, _ = build_world(store, 1)
        config = load_config()
        advance(store, config, 10 * DAY)
        reviewed_at = store.conn.execute(
            "SELECT updated_at FROM needs WHERE npc_id = ?", (npc_id,)).fetchone()[0]
        self.die_and_return(store, config, npc_id)
        due = self.next_review(store, npc_id)
        seen = []
        real = routine.chance

        def spy(p, elapsed, reference):
            seen.append(elapsed)
            return real(p, elapsed, reference)

        routine.chance = spy
        self.addCleanup(setattr, routine, "chance", real)
        advance(store, config, due)
        self.assertEqual(seen[0], due - reviewed_at - DAY)

    def test_time_dead_does_not_count_towards_settling_down(self):
        store = self.new_store()
        (npc_id,), _, _ = build_world(store, 1)
        config = dataclasses.replace(load_config(), quiet_decay_seconds=3 * DAY + 1)
        levels.escalate(store, config, npc_id, "high_impact", "test")
        advance(store, config, 2 * DAY)
        self.die_and_return(store, config, npc_id)
        advance(store, config, self.next_review(store, npc_id))
        level = store.conn.execute(
            "SELECT level FROM npc WHERE id = ?", (npc_id,)).fetchone()[0]
        self.assertEqual(level, "high_impact")
