"""Timers that respond to circumstances: the wait is drawn once, only its unused part moves."""
import dataclasses

from origin.config import default_config
from origin.engine import calendar, lifecycle, processes
from origin.engine.clock import DAY, YEAR
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.store.db import create_save
from origin.store.people import add_household, add_region
from tests.helpers import StoreCase

PLAIN = dataclasses.replace(default_config(), initiative_mean_seconds=60 * DAY,
                            chance_mean_seconds=90 * DAY, p_chance_escalate=0.0, age_rates=())
FASTER = dataclasses.replace(PLAIN, age_rates=[[30, 4, 0.5]])


class Rates(StoreCase):
    def world(self, config, births, name="w.save"):
        store = self.track(create_save(self.directory / name, seed=5, cap=2 * len(births) + 2,
                                       scheduling="event", config=config))
        region = add_region(store, "Test region")
        household = add_household(store, region)
        ids = [lifecycle.create_person(
            store, command_key=f"p{number}", birth_time=birth, sex="f", region_id=region,
            household_id=household, traits=(1, 2, 3), config=config).entity_ids[0]
            for number, birth in enumerate(births)]
        return store, ids

    def timer(self, store, npc_id, kind="initiative"):
        return store.conn.execute(
            "SELECT occurrence, mean, next_due, remaining FROM process"
            " WHERE npc_id = ? AND kind = ?", (npc_id, kind)).fetchone()

    def test_only_the_unused_part_of_a_wait_is_rescaled(self):
        turning = 10 * DAY  # the day they turn thirty
        birth = calendar.add_years(turning, -30)
        for number, seed_births in enumerate(([birth],)):
            store, (npc_id,) = self.world(FASTER, seed_births, f"{number}.save")
            plain, _ = self.world(PLAIN, seed_births, f"plain{number}.save")
            occurrence, mean, due, _ = self.timer(plain, npc_id)
            self.assertGreater(due, turning)  # or this seed proves nothing
            self.assertEqual(self.timer(store, npc_id)[:3], (occurrence, mean, due))
            advance(store, FASTER, turning)
            left = due - turning
            self.assertEqual(self.timer(store, npc_id)[:3],
                             (occurrence, 15 * DAY, turning + -(-left // 4)))
            chance = self.timer(plain, npc_id, "chance")[2]
            if chance > turning:
                self.assertEqual(self.timer(store, npc_id, "chance")[2],
                                 turning + 2 * (chance - turning))

    def test_a_change_that_changes_nothing_moves_nothing(self):
        same = dataclasses.replace(PLAIN, age_rates=[[0, 1, 1], [30, 1, 1]])
        births = [calendar.add_years(number * DAY, -30) for number in range(1, 40)]
        plain, ids = self.world(PLAIN, births, "a.save")
        store, _ = self.world(same, births, "b.save")
        advance(plain, PLAIN, 2 * YEAR)
        advance(store, same, 2 * YEAR)
        for npc_id in ids:
            self.assertEqual(self.timer(store, npc_id), self.timer(plain, npc_id))

    def test_a_timer_due_at_the_very_second_of_a_change_still_fires(self):
        birth = calendar.add_years(10 * DAY, -30)
        store, (npc_id,) = self.world(FASTER, [birth])
        store.conn.execute("UPDATE process SET next_due = ? WHERE kind = 'initiative'",
                           (10 * DAY,))
        advance(store, FASTER, 10 * DAY)
        occurrence, mean, due, _ = self.timer(store, npc_id)
        self.assertEqual((occurrence, mean), (2, 15 * DAY))
        self.assertGreater(due, 10 * DAY)

    def test_a_change_takes_effect_later_on_the_same_page(self):
        births = [calendar.add_years(number * DAY, -30) for number in range(1, 60)]
        one_page = dataclasses.replace(FASTER, page_span_seconds=10 * YEAR)
        one_each = dataclasses.replace(FASTER, page_size=1)
        paged, ids = self.world(FASTER, births, "a.save")
        serial, _ = self.world(FASTER, births, "b.save")
        advance(paged, one_page, 80 * DAY)
        advance(serial, one_each, 80 * DAY)
        self.assertEqual([self.timer(paged, n) for n in ids], [self.timer(serial, n) for n in ids])
        self.assertTrue(all(self.timer(paged, n)[1] == 15 * DAY for n in ids))

    def test_frequencies_follow_the_rate_of_each_age(self):
        births = [calendar.add_years(0, -40)] * 150 + [calendar.add_years(0, -5)] * 150
        store, ids = self.world(FASTER, births)
        advance(store, FASTER, 6 * YEAR)
        for group, mean in ((ids[:150], 15), (ids[150:], 60)):
            fired = sum(self.timer(store, n)[0] - 1 for n in group)
            self.assertAlmostEqual(fired * mean * DAY / (150 * 6 * YEAR), 1.0, delta=0.08)

    def test_changing_rates_part_way_keeps_the_total_exposure_right(self):
        births = [calendar.add_years(3 * YEAR, -30)] * 200  # three slow years, three fast
        store, ids = self.world(FASTER, births)
        advance(store, FASTER, 6 * YEAR)
        fired = sum(self.timer(store, n)[0] - 1 for n in ids)
        expected = 200 * (3 * YEAR / (60 * DAY) + 3 * YEAR / (15 * DAY))
        self.assertAlmostEqual(fired / expected, 1.0, delta=0.05)

    def test_no_circumstance_makes_the_average_initiative_wait_longer_than_the_limit(self):
        slow = dataclasses.replace(PLAIN, age_rates=[[0, 0.001, 0.001]])
        store, (npc_id,) = self.world(slow, [-40 * YEAR])
        self.assertEqual(default_config().initiative_longest_mean_seconds, 365 * DAY)
        self.assertEqual(self.timer(store, npc_id)[1], 365 * DAY)
        self.assertEqual(self.timer(store, npc_id, "chance")[1], 90_000 * DAY)

    def test_rates_that_would_stop_a_person_are_refused(self):
        for rates in ([[0, 0, 1]], [[0, 1, -1]], [[30, 1, 1], [20, 1, 1]], [[-1, 1, 1]]):
            with self.assertRaises(ValueError):
                self.world(dataclasses.replace(PLAIN, age_rates=rates), [-40 * YEAR],
                           f"{abs(hash(str(rates)))}.save")

    def test_death_pauses_a_wait_and_a_birthday_meanwhile_still_counts(self):
        turning = 10 * DAY
        store, (npc_id,) = self.world(FASTER, [calendar.add_years(turning, -30)])
        due = self.timer(store, npc_id)[2]
        died = turning - 3600
        self.assertGreater(due, died)
        advance(store, FASTER, died)
        lifecycle.record_death(store, command_key="die", npc_id=npc_id, reversible=True)
        self.assertEqual(self.timer(store, npc_id)[2:], (None, due - died))
        advance(store, FASTER, turning + 3600)
        lifecycle.restore_death(store, command_key="back", npc_id=npc_id, config=FASTER)
        self.assertEqual(self.timer(store, npc_id)[1:3],
                         (15 * DAY, turning + 3600 + -(-(due - died) // 4)))
        self.assertEqual(check_invariants(store), [])

    def test_a_wait_never_depends_on_when_the_engine_looked(self):
        births = [calendar.add_years(number * 3 * DAY, -30) for number in range(1, 40)]
        skipped, ids = self.world(FASTER, births, "a.save")
        stepped, _ = self.world(FASTER, births, "b.save")
        advance(skipped, FASTER, YEAR)
        for day in range(1, 366):
            advance(stepped, FASTER, min(YEAR, day * DAY))
        advance(stepped, FASTER, YEAR)
        self.assertEqual([self.timer(stepped, n) for n in ids],
                         [self.timer(skipped, n) for n in ids])
        self.assertEqual(processes.wait(1, 2, "chance", 3, DAY),
                         processes.wait(1, 2, "chance", 3, DAY))
