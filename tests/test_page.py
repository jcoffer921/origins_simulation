"""Page memory: worked through in memory, written once, and the same world as M1 made."""
import dataclasses
import json
from unittest import mock

from origin.bench.outcome import outcome
from origin.engine import scheduler
from origin.engine.clock import DAY, YEAR
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.store.db import Store, open_save
from origin.store.digest import world_digest
from tests.helpers import StoreCase
from tests.m1_scenario import RULES, build, play

# Made by M1's own code, revision 31105eb. See m1_scenario.py.
M1_OUTCOME = {
    "world": "4fdb0bc249d3910a", "people": "7e20171ec4785687", "events": "73490930a56411b3",
    "participants": "739ac106069a9c3d", "queue": "4afd0f4b097916cd",
    "pregnancies": "fe5c6741c1d1fb50", "holds": "e3b0c44298fc1c14",
    "timers": "77ff6ab8d9441e40"}
AGEING = dataclasses.replace(RULES, age_rates=[[0, 1, 1], [21, 3, 2], [30, 0.5, 1], [45, 2, 4]])


class PageMemory(StoreCase):
    def played(self, name, config):
        return self.track(play(self.directory / name, config))

    def test_a_fixed_rate_world_is_exactly_the_world_m1_made(self):
        store = self.played("a.save", RULES)
        self.assertEqual(outcome(store.conn), M1_OUTCOME)
        self.assertEqual(check_invariants(store), [])

    def test_timers_are_stored_once(self):
        store = self.played("a.save", RULES)
        self.assertEqual(store.conn.execute(
            "SELECT COUNT(*) FROM queue WHERE kind = 'timer'").fetchone()[0], 0)

    def test_page_lengths_give_one_world(self):
        """One item a page is the plain one-at-a-time path: read, act, write."""
        expected = world_digest(self.played("a.save", AGEING))
        for number, change in enumerate((
                {"page_size": 1}, {"page_size": 7}, {"page_span_seconds": 7 * DAY},
                {"page_span_seconds": 90 * DAY}, {"page_span_seconds": 1})):
            store = self.played(f"{number}.save", dataclasses.replace(AGEING, **change))
            self.assertEqual(world_digest(store), expected, change)
            self.assertEqual(check_invariants(store), [], change)

    def test_stepping_matches_skipping(self):
        expected = world_digest(self.played("a.save", AGEING))
        store, ids = build(self.directory / "b.save", AGEING)
        self.track(store)
        advance(store, AGEING, 40 * DAY + 3600)
        from origin.engine import lifecycle
        lifecycle.restore_death(store, command_key="back", npc_id=ids[0], config=AGEING)
        while store.sim_time < 2 * YEAR:
            advance(store, AGEING, min(2 * YEAR, store.sim_time + 5 * DAY + 7))
        self.assertEqual(world_digest(store), expected)

    def test_two_timers_in_one_second_run_in_the_order_they_were_queued(self):
        for number, (first, second) in enumerate((("chance", "initiative"),
                                                  ("initiative", "chance"))):
            store, ids = build(self.directory / f"{number}.save", people=21)
            self.track(store)
            for place, kind in ((10**6, first), (10**6 + 1, second)):
                store.conn.execute(
                    "UPDATE process SET next_due = ?, place = ? WHERE npc_id = ? AND kind = ?",
                    (DAY // 2, place, ids[7], kind))
            advance(store, RULES, DAY // 2)
            found = [row[0] for row in store.conn.execute(
                "SELECT e.kind FROM event e JOIN event_participant p ON p.event_id = e.id"
                " WHERE e.sim_time = ? AND p.npc_id = ? AND e.kind LIKE 'placeholder%'"
                " ORDER BY e.id", (DAY // 2, ids[7]))]
            self.assertEqual(found, [f"placeholder_{first}", f"placeholder_{second}"])

    def test_a_failure_at_any_commit_loses_only_that_page(self):
        config = dataclasses.replace(AGEING, page_size=150)
        expected = world_digest(self.played("a.save", AGEING))
        real = Store.persist_time
        pages, number = 0, 0
        while True:
            store, ids = build(self.directory / f"cut{number}.save", config)
            pages = 0

            def failing(self):
                nonlocal pages
                pages += 1
                real(self)
                if pages == number + 1:
                    raise RuntimeError("power cut")  # everything written, nothing committed

            def play_on(store):
                from origin.engine import lifecycle
                if store.sim_time < 40 * DAY + 3600:
                    advance(store, config, 40 * DAY + 3600)
                lifecycle.restore_death(store, command_key="back", npc_id=ids[0], config=config)
                advance(store, config, 2 * YEAR)

            cut = False
            with mock.patch.object(Store, "persist_time", failing):
                try:
                    play_on(store)
                except RuntimeError:
                    cut = True
            store.close()
            if not cut:
                break
            store = self.track(open_save(store.path))
            self.assertEqual(check_invariants(store), [], number)
            play_on(store)
            self.assertEqual(world_digest(store), expected, number)
            number += 1
        self.assertGreater(number, 10)

    def test_an_interrupted_advance_leaves_the_handle_usable(self):
        store, _ = build(self.directory / "a.save")
        self.track(store)
        before = world_digest(store)
        with mock.patch.object(scheduler.journal, "prune", side_effect=RuntimeError("cut")):
            with self.assertRaises(RuntimeError):
                advance(store, RULES, 10 * DAY)
        self.assertEqual(world_digest(store), before)
        advance(store, RULES, 10 * DAY)
        self.assertEqual(check_invariants(store), [])

    def test_a_quiet_page_needs_few_statements(self):
        config = dataclasses.replace(RULES, timer_event_log=False, p_chance_escalate=0.0)
        store, _ = build(self.directory / "a.save", config, people=300)
        self.track(store)
        advance(store, config, 200 * DAY)
        seen = []
        store.conn.set_trace_callback(lambda sql: seen.append(sql.split(None, 1)[0].upper()))
        result = advance(store, config, 230 * DAY)
        store.conn.set_trace_callback(None)
        self.assertGreater(result.processed, 500)
        # One update for each timer that fired, once a page, and little else.
        self.assertLess(len(seen), 1.1 * result.processed + 60)

    def test_an_overdue_timer_is_reported(self):
        store = self.played("a.save", RULES)
        store.conn.execute("UPDATE process SET next_due = 5 WHERE npc_id = 9")
        self.assertIn("a timer is overdue", check_invariants(store))


class Settings(StoreCase):
    def test_age_rates_are_saved_with_the_world_and_change_its_digest(self):
        one, _ = build(self.directory / "a.save", RULES)
        two, _ = build(self.directory / "b.save", AGEING)
        self.track(one), self.track(two)
        self.assertNotEqual(world_digest(one), world_digest(two))
        saved = json.loads(two.conn.execute("SELECT settings FROM world_policy").fetchone()[0])
        self.assertEqual(saved["age_rates"], AGEING.age_rates)
