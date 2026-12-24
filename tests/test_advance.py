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
        advance(store, calm, 31 * DAY)
        due = self.column(store, "SELECT due_time FROM queue")[0]
        self.assertGreater(due, 90 * DAY)
        self.assertIn("demand_scale", self.column(store, "SELECT kind FROM event"))

    def test_every_living_person_keeps_one_review(self):
        store, _ = self.world()
        advance(store, BUSY, 2 * YEAR)
        self.assertEqual(check_invariants(store), [])
