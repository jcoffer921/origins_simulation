import dataclasses
from unittest import mock

from origin.config import load_config
from origin.engine import levels, lifecycle, routine, scheduler
from origin.engine.clock import DAY, YEAR
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.store.db import open_save
from origin.store.digest import world_digest
from tests.helpers import StoreCase, build_world

# Busy settings, so ordering mistakes change the outcome.
BUSY = dataclasses.replace(load_config(), p_milestone=0.2, p_escalate=0.05)


class Advance(StoreCase):
    def world(self, people=40, seed=3, name="world.save"):
        store = self.new_store(cap=people * 2, seed=seed, name=name)
        ids, _, _ = build_world(store, people)
        for number, npc_id in enumerate(ids[:6]):
            scheduler.schedule(store, due_time=(number + 1) * 40 * DAY,
                               priority=scheduler.DEMOGRAPHIC, kind="death", subject_id=npc_id,
                               payload={"reversible": number % 2 == 0})
        lifecycle.conceive(store, command_key="c", gestating_id=ids[10], other_id=ids[11],
                           expected=2, due_time=270 * DAY)
        return store, ids

    def reference(self, **changes):
        store, _ = self.world(name="reference.save")
        advance(store, dataclasses.replace(BUSY, **changes), YEAR)
        return world_digest(store)

    def column(self, store, sql):
        return [row[0] for row in store.conn.execute(sql)]

    def test_step_equals_skip(self):
        expected = self.reference()
        stepped, _ = self.world(name="stepped.save")
        time = 0
        for number in range(50):
            time = min(YEAR, time + (number % 7 + 1) * 2 * DAY + number)
            advance(stepped, BUSY, time)
        advance(stepped, BUSY, YEAR)
        self.assertEqual(world_digest(stepped), expected)
        paged, _ = self.world(name="paged.save")
        advance(paged, dataclasses.replace(BUSY, page_size=7), YEAR)
        self.assertEqual(world_digest(paged), expected)
        self.assertEqual(check_invariants(paged), [])
        spanned, _ = self.world(name="spanned.save")
        advance(spanned, dataclasses.replace(BUSY, page_span_seconds=DAY), YEAR)
        self.assertEqual(world_digest(spanned), expected)

    def test_same_seed_same_world(self):
        digests = []
        for number, seed in enumerate((3, 3, 4)):
            store, _ = self.world(seed=seed, name=f"seeded{number}.save")
            advance(store, BUSY, YEAR)
            digests.append(world_digest(store))
        self.assertEqual(digests[0], digests[1])
        self.assertNotEqual(digests[0], digests[2])

    def test_births_and_deaths_happen_without_player_input(self):
        store, _ = self.world()
        advance(store, BUSY, YEAR)
        kinds = self.column(store, "SELECT kind FROM event")
        self.assertEqual(kinds.count("death"), 6)
        self.assertEqual(self.column(store, "SELECT living FROM world"), [40 - 6 + 2])
        self.assertIn("milestone", kinds)

    def test_cancel_then_resume_matches(self):
        small = dataclasses.replace(BUSY, page_size=7)
        expected = self.reference()
        store, _ = self.world(name="cancelled.save")
        pages = iter([False, False, True])
        result = advance(store, small, YEAR, should_stop=lambda: next(pages))
        self.assertTrue(result.stopped)
        self.assertLess(result.reached, YEAR)
        store.close()
        reopened = self.track(open_save(store.path))
        self.assertEqual(check_invariants(reopened), [])
        advance(reopened, small, YEAR)
        self.assertEqual(world_digest(reopened), expected)

    def test_crash_mid_page_loses_only_that_page(self):
        small = dataclasses.replace(BUSY, page_size=7)
        expected = self.reference()
        store, _ = self.world(name="crash.save")
        real, calls = routine.review_batch, []

        def failing(*arguments):
            calls.append(1)
            if len(calls) == 8:
                real(*arguments)
                raise RuntimeError("power cut")
            real(*arguments)

        with mock.patch.object(routine, "review_batch", failing):
            with self.assertRaises(RuntimeError):
                advance(store, small, YEAR)
        self.assertGreater(store.sim_time, 0)
        store.close()
        reopened = self.track(open_save(store.path))
        self.assertEqual(check_invariants(reopened), [])
        advance(reopened, small, YEAR)
        self.assertEqual(world_digest(reopened), expected)

    def test_backwards_advance_refused(self):
        store, _ = self.world()
        advance(store, BUSY, 100 * DAY)
        before = world_digest(store)
        with self.assertRaises(ValueError):
            advance(store, BUSY, 99 * DAY)
        self.assertEqual(world_digest(store), before)

    def test_death_before_review_at_same_time(self):
        store = self.new_store()
        ids, _, _ = build_world(store, 1)
        due = self.column(store, "SELECT due_time FROM queue")[0]
        scheduler.schedule(store, due_time=due, priority=scheduler.DEMOGRAPHIC, kind="death",
                           subject_id=ids[0], payload={"reversible": False})
        advance(store, BUSY, YEAR)
        self.assertEqual(self.column(store, "SELECT updated_at FROM needs"), [0])
        self.assertEqual(check_invariants(store), [])

    def test_escalated_person_reviewed_sooner(self):
        store = self.new_store()
        ids, _, _ = build_world(store, 2)
        levels.escalate(store, BUSY, ids[0], "high_impact", "disaster")
        due = self.column(store, "SELECT due_time FROM queue WHERE kind = 'routine'"
                                 f" AND subject_id = {ids[0]}")
        self.assertEqual(due, [DAY])
        self.assertEqual(check_invariants(store), [])

    def test_level_decays_after_quiet(self):
        store = self.new_store()
        ids, _, _ = build_world(store, 1)
        calm = dataclasses.replace(BUSY, p_escalate=0.0)
        levels.escalate(store, calm, ids[0], "high_impact", "conflict")
        advance(store, calm, 91 * DAY)
        self.assertEqual(self.column(store, "SELECT level FROM npc"), ["active"])
        advance(store, calm, 200 * DAY)
        self.assertEqual(self.column(store, "SELECT level FROM npc"), ["background"])

    def test_demand_scale_is_recorded_and_replayable(self):
        store = self.new_store()
        build_world(store, 1)
        calm = dataclasses.replace(BUSY, p_escalate=0.0)
        self.assertEqual(levels.set_demand_scale(store, command_key="d", scale=3).status,
                         "accepted")
        self.assertEqual(levels.set_demand_scale(store, command_key="e", scale=0).status,
                         "rejected")
        advance(store, calm, 91 * DAY)
        due = self.column(store, "SELECT due_time FROM queue")[0]
        self.assertGreater(due, 270 * DAY)
        self.assertIn("demand_scale", self.column(store, "SELECT kind FROM event"))

    def test_every_living_person_keeps_one_review(self):
        store, _ = self.world()
        advance(store, BUSY, 2 * YEAR)
        self.assertEqual(check_invariants(store), [])


QUARTERLY = dataclasses.replace(BUSY, review_interval_seconds={
    **BUSY.review_interval_seconds, "background": 90 * DAY})


class Quarterly(StoreCase):
    world = Advance.world

    def quarterly_world(self, name):
        store, ids = self.world(name=name)
        for npc_id in ids[20:30]:
            levels.escalate(store, QUARTERLY, npc_id, "high_impact", "burst")
        return store

    def test_quarterly_step_equals_skip(self):
        skipped = self.quarterly_world("skip.save")
        advance(skipped, QUARTERLY, YEAR)
        stepped = self.quarterly_world("step.save")
        for day in range(9, 365, 9):
            advance(stepped, QUARTERLY, day * DAY)
        advance(stepped, QUARTERLY, YEAR)
        self.assertEqual(world_digest(stepped), world_digest(skipped))

    def test_cancelled_burst_resumes_to_same_digest(self):
        small = dataclasses.replace(QUARTERLY, page_size=7)
        whole = self.quarterly_world("whole.save")
        advance(whole, small, YEAR)
        store = self.quarterly_world("broken.save")
        pages = iter([False, True])
        self.assertTrue(advance(store, small, YEAR, should_stop=lambda: next(pages)).stopped)
        store.close()
        reopened = self.track(open_save(store.path))
        advance(reopened, small, YEAR)
        self.assertEqual(world_digest(reopened), world_digest(whole))

    def test_monthly_save_advances_under_quarterly_config(self):
        store, ids = self.world(name="monthly.save")  # queued under monthly reviews
        first = store.conn.execute(
            "SELECT due_time FROM queue WHERE kind = 'routine' AND subject_id = ?",
            (ids[30],)).fetchone()[0]
        calm = dataclasses.replace(QUARTERLY, p_escalate=0.0)
        advance(store, calm, first)
        self.assertEqual(store.conn.execute(
            "SELECT due_time FROM queue WHERE kind = 'routine' AND subject_id = ?",
            (ids[30],)).fetchone()[0], first + 90 * DAY)
        self.assertEqual(check_invariants(store), [])


class ScheduleMany(StoreCase):
    def test_schedule_many_beyond_one_statement(self):
        store = self.new_store()
        seen = []
        store.on_scheduled = seen.append
        rows = [(number + 1, scheduler.ROUTINE, "routine", number) for number in range(12_001)]
        with store.transaction():
            scheduler.schedule_many(store, rows)
        stored = store.conn.execute(
            "SELECT due_time, priority, subject_id, id, kind, payload FROM queue").fetchall()
        self.assertEqual(len(stored), 12_001)
        self.assertEqual(sorted(seen), sorted(stored))

    def test_schedule_many_refuses_the_past(self):
        store = self.new_store()
        store.sim_time = 10
        with self.assertRaises(ValueError):
            scheduler.schedule_many(store, [(11, scheduler.ROUTINE, "routine", 1),
                                            (10, scheduler.ROUTINE, "routine", 2)])
        self.assertEqual(store.conn.execute("SELECT COUNT(*) FROM queue").fetchone()[0], 0)

