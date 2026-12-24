from origin.engine import lifecycle, population
from origin.engine.clock import DAY, YEAR
from origin.engine.lifecycle import NewChild
from origin.engine.population import check_invariants, counts, expire_hold
from origin.store.events import record_event
from origin.store.people import add_region
from tests.helpers import StoreCase, build_world


class Population(StoreCase):
    def world(self, cap, people):
        self.store = self.new_store(cap=cap)
        self.ids, self.region, self.household = build_world(self.store, people)
        self.keys = 0

    def run_command(self, command, **arguments):
        self.keys += 1
        return command(self.store, command_key=f"k{self.keys}", **arguments)

    def birth(self):
        return self.run_command(
            lifecycle.create_person, birth_time=self.store.sim_time, sex="m",
            region_id=self.region, household_id=self.household, traits=(4, 5, 6))

    def die(self, npc_id, reversible=True, cause=None):
        return self.run_command(lifecycle.record_death, npc_id=npc_id, reversible=reversible,
                                cause_event_id=cause)

    def restore(self, npc_id):
        return self.run_command(lifecycle.restore_death, npc_id=npc_id)

    def conceive(self, expected=1, due=270 * DAY):
        return self.run_command(lifecycle.conceive, gestating_id=self.ids[0],
                                other_id=self.ids[1], expected=expected, due_time=due)

    def status(self):
        return self.store.conn.execute("SELECT status FROM pregnancy").fetchone()[0]

    def disaster(self):
        return record_event(self.store, sim_time=self.store.sim_time, kind="disaster", payload={})

    def mark(self, event_id):
        return self.run_command(lifecycle.mark_catastrophe, event_id=event_id)

    def sound(self):
        self.assertEqual(check_invariants(self.store), [])

    def test_birth_needs_capacity(self):
        self.world(1, 1)
        before = counts(self.store)
        result = self.birth()
        self.assertEqual((result.status, result.rule_ids), ("rejected", ("W-006",)))
        self.assertEqual(counts(self.store), before)

    def test_twins_with_one_free_slot_refused_whole(self):
        self.world(3, 2)
        self.assertEqual(self.conceive(expected=2).status, "rejected")
        self.assertEqual(counts(self.store).pregnancy_reserved, 0)
        self.sound()

    def test_delivery_uses_reservation_at_full_cap(self):
        self.world(3, 2)
        pregnancy = self.conceive().entity_ids[0]
        self.assertEqual(self.birth().status, "rejected")
        result = self.run_command(lifecycle.deliver, pregnancy_id=pregnancy,
                                  children=[NewChild("f", (7, 8, 9))])
        self.assertEqual(result.status, "accepted")
        self.assertEqual((counts(self.store).living, counts(self.store).pregnancy_reserved), (3, 0))
        self.sound()

    def test_delivery_must_match_reserved_number(self):
        self.world(10, 2)
        pregnancy = self.conceive(expected=1).entity_ids[0]
        result = self.run_command(lifecycle.deliver, pregnancy_id=pregnancy,
                                  children=[NewChild("f", (7, 8, 9))] * 2)
        self.assertEqual(result.status, "rejected")
        self.sound()

    def test_reversible_death_holds_slot_24h(self):
        self.world(5, 2)
        self.die(self.ids[0])
        self.assertEqual(counts(self.store).restoration_reserved, 1)
        self.store.sim_time = DAY
        self.assertEqual(self.restore(self.ids[0]).status, "accepted")
        self.sound()
        self.die(self.ids[1])
        self.store.sim_time = 2 * DAY + 1
        self.assertEqual(self.restore(self.ids[1]).status, "rejected")

    def test_natural_death_holds_nothing(self):
        self.world(2, 2)
        self.die(self.ids[0], reversible=False)
        self.assertEqual(counts(self.store).restoration_reserved, 0)
        self.assertEqual(self.restore(self.ids[0]).status, "rejected")
        self.assertEqual(self.birth().status, "accepted")
        self.sound()

    def test_held_slot_blocks_birth(self):
        self.world(2, 2)
        self.die(self.ids[0])
        self.assertEqual(self.birth().status, "rejected")
        self.store.sim_time = DAY
        expire_hold(self.store, self.ids[0])
        self.assertEqual(self.birth().status, "accepted")
        self.sound()

    def test_catastrophe_marked_in_time_extends_to_7_days(self):
        self.world(5, 2)
        cause = self.disaster()
        self.die(self.ids[0], cause=cause)
        self.store.sim_time = DAY
        self.mark(cause)
        self.die(self.ids[1], cause=cause)  # recorded after the mark
        expiry = dict(self.store.conn.execute("SELECT npc_id, expires_at FROM restoration_hold"))
        self.assertEqual(expiry, {self.ids[0]: 7 * DAY, self.ids[1]: 8 * DAY})
        self.store.sim_time = 7 * DAY
        self.assertEqual(self.restore(self.ids[0]).status, "accepted")
        self.sound()

    def test_late_catastrophe_mark_does_not_reclaim(self):
        self.world(2, 2)
        cause = self.disaster()
        self.die(self.ids[0], cause=cause)
        self.store.sim_time = DAY
        expire_hold(self.store, self.ids[0])
        self.store.sim_time = 2 * DAY
        before = counts(self.store)
        self.mark(cause)
        self.assertEqual(counts(self.store), before)
        self.assertEqual(self.restore(self.ids[0]).status, "rejected")

    def test_irreversible_death_gets_no_hold_even_in_catastrophe(self):
        self.world(2, 2)
        cause = self.disaster()
        self.mark(cause)
        self.die(self.ids[0], reversible=False, cause=cause)
        self.assertEqual(counts(self.store).restoration_reserved, 0)

    def test_mass_restore_at_cap(self):
        self.world(60, 60)
        cause = self.disaster()
        self.mark(cause)
        for npc_id in self.ids[:50]:
            self.die(npc_id, cause=cause)
        self.assertEqual(self.birth().status, "rejected")
        self.store.sim_time = 6 * DAY
        for npc_id in self.ids[:50]:
            self.assertEqual(self.restore(npc_id).status, "accepted")
        self.assertEqual(counts(self.store).living, 60)
        self.sound()

    def test_restore_keeps_death_in_history(self):
        self.world(2, 1)
        self.die(self.ids[0])
        self.restore(self.ids[0])
        kinds = [row[0] for row in self.store.conn.execute("SELECT kind FROM event ORDER BY id")]
        self.assertEqual(kinds[-2:], ["death", "restoration"])

    def test_dead_twice_refused(self):
        self.world(2, 1)
        self.die(self.ids[0])
        self.assertEqual(self.die(self.ids[0]).status, "rejected")
        self.sound()

    def test_dead_parent_pregnancy_never_released(self):
        self.world(10, 2)
        self.conceive(expected=2)
        self.die(self.ids[0])
        self.assertEqual(self.status(), "parent_dead")
        self.store.sim_time = DAY
        expire_hold(self.store, self.ids[0])
        self.assertEqual(self.status(), "needs_canon_review")
        self.assertEqual(counts(self.store).pregnancy_reserved, 2)
        self.sound()

    def test_irreversibly_dead_parent_needs_review(self):
        self.world(10, 2)
        self.conceive()
        self.die(self.ids[0], reversible=False)
        self.assertEqual(self.status(), "needs_canon_review")
        self.assertEqual(counts(self.store).pregnancy_reserved, 1)

    def test_restored_parent_resumes_pregnancy(self):
        self.world(10, 2)
        self.conceive(due=DAY // 2)
        self.die(self.ids[0])
        self.store.sim_time = DAY
        self.restore(self.ids[0])
        self.assertEqual(self.status(), "active")
        due = self.store.conn.execute(
            "SELECT due_time FROM queue WHERE kind = 'delivery'").fetchall()
        self.assertEqual(due, [(DAY + 1,)])
        self.sound()

    def test_migration_keeps_living_count(self):
        self.world(2, 1)
        elsewhere = add_region(self.store, "Elsewhere")
        self.run_command(lifecycle.migrate, npc_id=self.ids[0], region_id=elsewhere)
        self.assertEqual(counts(self.store).living, 1)
        self.sound()

    def test_command_key_is_idempotent(self):
        self.world(5, 0)
        arguments = dict(command_key="same", birth_time=-YEAR, sex="f", region_id=self.region,
                         household_id=self.household, traits=(1, 2, 3))
        first = lifecycle.create_person(self.store, **arguments)
        second = lifecycle.create_person(self.store, **arguments)
        self.assertEqual(first, second)
        self.assertEqual(counts(self.store).living, 1)

    def test_invariants_detect_tampering(self):
        self.world(5, 2)
        self.store.conn.execute("UPDATE world SET living = living - 1")
        self.assertNotEqual(population.check_invariants(self.store), [])

    def test_database_refuses_over_cap(self):
        self.world(2, 2)
        with self.assertRaises(Exception):
            self.store.conn.execute("UPDATE world SET living = 3")
