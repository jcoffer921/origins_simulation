"""Event-driven worlds: independent timers, level-only reviews and their invariants."""
import dataclasses

from origin.config import default_config
from origin.engine import levels, lifecycle, processes, scheduler
from origin.engine.clock import DAY, YEAR
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.store.db import create_save, open_save
from origin.store.digest import world_digest
from tests.helpers import StoreCase, build_world

RULES = dataclasses.replace(default_config(), initiative_mean_seconds=60 * DAY,
                            chance_mean_seconds=120 * DAY, p_chance_escalate=0.2,
                            timer_event_log=True)
CHARACTER = ("trait", "psychology", "needs", "relationship", "knowledge",
             "family_edge", "person_name")


class Timers(StoreCase):
    def world(self, people=12, seed=7, name="w.save", config=RULES):
        store = self.track(create_save(self.directory / name, seed=seed, cap=people * 2,
                                       scheduling="event", config=config))
        ids, _, _ = build_world(store, people)
        return store, ids

    def rows(self, store, sql, *values):
        return store.conn.execute(sql, values).fetchall()

    def timers(self, store, npc_id=None):
        where = "" if npc_id is None else f" WHERE npc_id = {npc_id}"
        return self.rows(store, "SELECT * FROM process" + where + " ORDER BY npc_id, kind")

    def occurrences(self, store, npc_id):
        return self.rows(store, "SELECT e.sim_time, e.kind, e.payload FROM event e"
                                " JOIN event_participant p ON p.event_id = e.id"
                                " WHERE p.npc_id = ? AND e.kind LIKE 'placeholder_%'"
                                " ORDER BY e.sim_time, e.kind", npc_id)

    def test_new_people_get_timers_and_no_quarterly_review(self):
        store, ids = self.world()
        self.assertEqual(len(self.timers(store)), 2 * len(ids))
        self.assertEqual(self.rows(store, "SELECT 1 FROM queue WHERE kind = 'routine'"), [])
        self.assertEqual(check_invariants(store), [])

    def test_quiet_people_act_without_prompting(self):
        store, ids = self.world()
        advance(store, RULES, 5 * YEAR)
        for npc_id in ids:
            kinds = {row[1] for row in self.occurrences(store, npc_id)}
            self.assertEqual(kinds, {"placeholder_initiative", "placeholder_chance"})
        self.assertEqual(check_invariants(store), [])

    def test_stepping_skipping_paging_and_reopening_match(self):
        skipped, _ = self.world(name="a.save")
        advance(skipped, RULES, 3 * YEAR)
        stepped, _ = self.world(name="b.save")
        for number in range(1, 37):
            advance(stepped, dataclasses.replace(RULES, page_size=5),
                    number * 3 * YEAR // 36)
            if number % 9 == 0:
                stepped.close()
                stepped = self.track(open_save(stepped.path))
        self.assertEqual(world_digest(stepped), world_digest(skipped))

    def test_one_persons_timing_ignores_everyone_else(self):
        small, small_ids = self.world(people=1, name="s.save")
        large, _ = self.world(people=12, name="l.save")
        advance(small, RULES, 5 * YEAR)
        advance(large, RULES, 5 * YEAR)
        self.assertEqual(self.occurrences(small, small_ids[0]),
                         self.occurrences(large, small_ids[0]))

    def test_frequencies_follow_the_saved_averages(self):
        store, ids = self.world(people=200)
        advance(store, RULES, 10 * YEAR)
        for kind, mean in (("placeholder_initiative", 60), ("placeholder_chance", 120)):
            found = self.rows(store, "SELECT COUNT(*) FROM event WHERE kind = ?", kind)[0][0]
            expected = 200 * 10 * YEAR / (mean * DAY)
            self.assertAlmostEqual(found / expected, 1.0, delta=0.05)

    def test_a_wait_replaced_on_its_own_page_never_fires_at_the_old_date(self):
        """A death on the page stops timers the page had already picked up."""
        calm = dataclasses.replace(RULES, p_chance_escalate=0.0)
        store, ids = self.world(people=1, config=calm)
        due = min(row[5] for row in self.timers(store))
        scheduler.schedule(store, due_time=due - 1, priority=scheduler.DEMOGRAPHIC, kind="death",
                           subject_id=ids[0], payload={"reversible": False})
        advance(store, dataclasses.replace(calm, page_span_seconds=5 * YEAR), 5 * YEAR)
        self.assertEqual(self.occurrences(store, ids[0]), [])
        self.assertEqual({row[2] for row in self.timers(store)}, {1})
        self.assertEqual(check_invariants(store), [])

    def test_timer_work_in_the_queue_is_reported(self):
        store, ids = self.world()
        store.conn.execute("INSERT INTO queue (due_time, priority, subject_id, kind)"
                           " VALUES (9, 40, ?, 'timer')", (ids[0],))
        self.assertIn("a timer is stored in the queue as well", check_invariants(store))

    def test_level_changes_keep_timer_progress(self):
        store, ids = self.world()
        advance(store, RULES, YEAR)
        before = self.timers(store, ids[0])
        levels.escalate(store, RULES, ids[0], "high_impact", "test")
        self.assertEqual(self.timers(store, ids[0]), before)
        levels.escalate(store, RULES, ids[0], "background", "test")
        self.assertEqual(self.timers(store, ids[0]), before)
        self.assertEqual(check_invariants(store), [])

    def test_only_raised_people_have_reviews_and_they_wind_down(self):
        calm = dataclasses.replace(RULES, p_chance_escalate=0.0)
        store, ids = self.world(config=calm)
        levels.escalate(store, calm, ids[0], "high_impact", "test")
        self.assertEqual(self.rows(store, "SELECT subject_id, due_time FROM queue"
                                          " WHERE kind = 'routine'"), [(ids[0], DAY)])
        advance(store, calm, 200 * DAY)
        self.assertEqual(self.rows(store, "SELECT level FROM npc WHERE id = ?", ids[0]),
                         [("background",)])
        self.assertEqual(self.rows(store, "SELECT 1 FROM queue WHERE kind = 'routine'"), [])
        self.assertEqual(check_invariants(store), [])

    def test_processing_level_never_changes_who_someone_is(self):
        plain, ids = self.world(name="plain.save")
        raised, _ = self.world(name="raised.save")
        for npc_id in ids[:6]:
            levels.escalate(raised, RULES, npc_id, "high_impact", "test")
        advance(plain, RULES, 3 * YEAR)
        advance(raised, RULES, 3 * YEAR)
        for table in CHARACTER:
            self.assertEqual(self.rows(plain, f"SELECT * FROM {table} ORDER BY 1, 2"),
                             self.rows(raised, f"SELECT * FROM {table} ORDER BY 1, 2"), table)
        # Reviews of raised people take numbers from the same sequence, as queue IDs always did.
        placeless = "SELECT npc_id, kind, occurrence, mean, next_due FROM process ORDER BY 1, 2"
        self.assertEqual(self.rows(plain, placeless), self.rows(raised, placeless))
        for npc_id in ids:
            self.assertEqual(self.occurrences(plain, npc_id), self.occurrences(raised, npc_id))
        self.assertEqual(self.rows(raised, "SELECT 1 FROM event WHERE kind = 'milestone'"), [])
        self.assertEqual(self.rows(raised, "SELECT 1 FROM needs WHERE updated_at != 0"
                                           " OR physical != 0.5"), [])

    def test_death_pauses_timers_and_restoration_resumes_them(self):
        calm = dataclasses.replace(RULES, p_chance_escalate=0.0)
        store, ids = self.world(people=1, config=calm)
        before = {row[1]: row[5] for row in self.timers(store)}
        now = min(before.values()) - 100
        advance(store, calm, now)
        lifecycle.record_death(store, command_key="die", npc_id=ids[0], reversible=True)
        self.assertEqual({row[1]: row[6] for row in self.timers(store)},
                         {kind: due - now for kind, due in before.items()})
        self.assertEqual(check_invariants(store), [])
        advance(store, calm, now + 3600)
        self.assertEqual(self.occurrences(store, ids[0]), [])
        lifecycle.restore_death(store, command_key="back", npc_id=ids[0])
        self.assertEqual({row[1]: row[5] for row in self.timers(store)},
                         {kind: due + 3600 for kind, due in before.items()})
        self.assertEqual(check_invariants(store), [])

    def test_a_missing_timer_is_reported(self):
        store, ids = self.world()
        store.conn.execute("DELETE FROM process WHERE npc_id = ? AND kind = 'chance'", (ids[0],))
        self.assertIn("a living person is missing a timer", check_invariants(store))

    def test_waiting_times_are_positive_and_keyed(self):
        self.assertEqual(processes.wait(1, 2, "chance", 3, DAY),
                         processes.wait(1, 2, "chance", 3, DAY))
        self.assertGreaterEqual(processes.wait(1, 2, "chance", 3, 1), 1)

    def test_by_default_a_timer_leaves_a_counter_and_no_history(self):
        quiet = dataclasses.replace(RULES, timer_event_log=False)
        store, ids = self.world(config=quiet)
        advance(store, quiet, 5 * YEAR)
        self.assertEqual(self.rows(store, "SELECT 1 FROM event WHERE kind LIKE 'placeholder%'"), [])
        self.assertEqual(self.rows(store, "SELECT 1 FROM process WHERE occurrence < 2"), [])
        self.assertEqual(check_invariants(store), [])

    def test_the_diagnostic_log_changes_nothing_but_the_log(self):
        self.assertFalse(default_config().timer_event_log)
        quiet = dataclasses.replace(RULES, timer_event_log=False)
        logged, ids = self.world(name="on.save")
        silent, _ = self.world(name="off.save", config=quiet)
        advance(logged, RULES, 5 * YEAR)
        advance(silent, quiet, 5 * YEAR)
        for table in CHARACTER + ("npc", "process"):
            self.assertEqual(self.rows(logged, f"SELECT * FROM {table} ORDER BY 1, 2"),
                             self.rows(silent, f"SELECT * FROM {table} ORDER BY 1, 2"), table)
        for sql in ("SELECT due_time, priority, subject_id, kind, payload FROM queue"
                    " ORDER BY 1, 2, 3, 4, 5",
                    "SELECT sim_time, payload FROM event WHERE kind = 'level_change'"
                    " ORDER BY sim_time, payload"):
            self.assertEqual(self.rows(logged, sql), self.rows(silent, sql))
        # The counters agree with the log they replace.
        self.assertEqual(
            self.rows(silent, "SELECT npc_id, kind, occurrence - 1 FROM process ORDER BY 1, 2"),
            self.rows(logged, "SELECT p.npc_id, substr(e.kind, 13), COUNT(*) FROM event e"
                              " JOIN event_participant p ON p.event_id = e.id"
                              " WHERE e.kind LIKE 'placeholder_%' GROUP BY 1, 2 ORDER BY 1, 2"))

    def test_every_event_records_its_rule_version_and_origin(self):
        store, ids = self.world()
        advance(store, RULES, 2 * YEAR)
        lifecycle.record_death(store, command_key="die", npc_id=ids[0], reversible=False)
        self.assertEqual(self.rows(
            store, "SELECT e.kind FROM event e LEFT JOIN event_meta m ON m.event_id = e.id"
                   " WHERE m.origin IS NOT 'simulation' OR m.rule_version IS NOT 19"), [])
