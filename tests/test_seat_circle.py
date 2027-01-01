"""The small circles of the seat (step 1 of friends, partners, and who knows what), outside the game."""
import copy
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))

import seat_circle as seat  # noqa: E402
import seat_count as count  # noqa: E402

DEVELOPMENT = 5_000_000  # never among the circles that are counted


def some(number: int) -> list[seat.Circle]:
    found, seed = [], DEVELOPMENT
    while len(found) < number:
        circle = seat.ready(seed)
        if circle:
            found.append(circle)
        seed += 1
    return found


class Beliefs(unittest.TestCase):
    """The examples of the plan, section 8."""

    def test_moves_part_of_the_way(self):
        self.assertAlmostEqual(seat.moved(15, 0.8, False), 3)
        self.assertAlmostEqual(seat.moved(20, 0.25, True), 40)
        self.assertAlmostEqual(seat.moved(40, 0.8, True), 88)
        self.assertAlmostEqual(seat.moved(40, 0.8, False), 8)
        self.assertAlmostEqual(seat.moved(20, 0.2, False), 16)

    def test_a_newcomer_moves_it_a_quarter_if_the_source_is_named_and_less_if_not(self):
        circle = some(1)[0]
        for named, share in ((True, 0.25), (False, 0.125)):
            one = copy.deepcopy(circle)
            before = one.belief[one.friend][one.confider][one.friend]
            one.hear_from_player(one.friend, one.confider, one.friend, named)
            self.assertAlmostEqual(one.belief[one.friend][one.confider][one.friend],
                                   before + (100 - before) * share)


class Circles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.circles = some(25)

    def test_eight_adults(self):
        for circle in self.circles:
            self.assertEqual(len(circle.people), 8)
            self.assertTrue(all(person.age >= 20 for person in circle.people))

    def test_how_it_starts(self):
        for circle in self.circles:
            one, two = circle.confider, circle.friend
            self.assertGreaterEqual(circle.interest[one][two], 60)
            self.assertLess(circle.belief[one][two][one], 30)
            self.assertIsNone(circle.partner[one])
            self.assertIsNone(circle.partner[two])

    def test_two_of_them_are_old_friends_when_the_two_years_begin(self):
        for seed in range(DEVELOPMENT, DEVELOPMENT + 20):
            circle = seat.Circle(seed)
            self.assertTrue(circle.friends(0, 1) and circle.friends(1, 0))

    def test_no_interest_where_the_preference_rules_it_out(self):
        for circle in self.circles:
            for one in circle.people:
                for two in circle.people:
                    if one is not two and not seat.likes(one, two.sex):
                        self.assertEqual(circle.interest[one.id][two.id], 0)

    def test_the_same_again(self):
        seed = self.circles[0].seed
        one, two = seat.ready(seed), seat.ready(seed)
        for evening in range(12):
            self.assertEqual(one.evening(), two.evening())
        self.assertEqual(vars(one), vars(two))

    def test_asking_and_watching_change_nothing(self):
        for circle in self.circles:
            quiet, asked = copy.deepcopy(circle), copy.deepcopy(circle)
            for evening in range(12):
                quiet.evening()
                seen = asked.evening()
                before = copy.deepcopy(vars(asked))
                for person in seen.there:
                    if person != asked.confider:
                        asked.answer(person)
                self.assertEqual(vars(asked), before)
            self.assertEqual(vars(quiet), vars(asked))

    def test_telling_changes_something_for_whoever_hears_it(self):
        changed = 0
        for circle in self.circles:
            kept, told = copy.deepcopy(circle), copy.deepcopy(circle)
            told.tell(told.friend, told.confider, told.friend, True)
            changed += vars(kept) != vars(told)
        self.assertEqual(changed, len(self.circles))

    def test_affection_never_falls_below_half_of_its_highest(self):
        for circle in copy.deepcopy(self.circles):
            for evening in range(40):
                circle.evening()
                for one in range(8):
                    for two in range(8):
                        if one != two:
                            self.assertGreaterEqual(circle.affection[one][two] + 1e-9,
                                                    circle.highest[one][two] / 2)

    def test_a_hurt_never_falls_without_time_together(self):
        for circle in copy.deepcopy(self.circles):
            for evening in range(20):
                before = copy.deepcopy(circle.hurt)
                seen = circle.evening()
                for one in range(8):
                    for two in range(8):
                        if circle.hurt[one][two] < before[one][two]:
                            self.assertEqual(seen.beside.get(one), two)

    def test_beliefs_stay_from_0_to_100_and_couples_are_both_ways(self):
        for circle in copy.deepcopy(self.circles):
            for evening in range(20):
                circle.evening()
                for one in range(8):
                    if circle.partner[one] is not None:
                        self.assertEqual(circle.partner[circle.partner[one]], one)
                    for rows in circle.belief[one]:
                        self.assertTrue(all(0 <= value <= 100 for value in rows))

    def test_seats(self):
        for circle in copy.deepcopy(self.circles):
            for evening in range(12):
                seen = circle.evening()
                for one, two in seen.beside.items():
                    self.assertEqual(seen.beside[two], one)
                    self.assertIn(one, seen.there)

    def test_every_answer_is_of_a_known_kind_and_can_come_from_more_than_one_truth(self):
        for truth in seat.VALUES["friend_says"].values():
            self.assertEqual(set(truth), set(seat.FRIEND_SAYS))
            self.assertTrue(all(weight > 0 for weight in truth.values()))


class Counting(unittest.TestCase):
    def test_what_gives_it_away(self):
        rows = [({"joke"}, True)] * 30 + [({"avoid"}, False)] * 70
        found = count.after_each(rows, ["joke", "avoid"])
        self.assertEqual(found["joke"], (30, 1.0, 0.0))
        self.assertEqual(found["avoid"], (70, 0.0, 1.0))
        self.assertTrue(count.gives_away(30, 1.0, 0.3))
        self.assertTrue(count.gives_away(70, 0.0, 0.3))
        self.assertFalse(count.gives_away(70, 0.5, 0.3))
        self.assertFalse(count.gives_away(5, 1.0, 0.3))

    def test_whose_word_decided(self):
        said = {"friend": "tell", "others": "keep", "seen": "keep"}
        self.assertEqual(count.decided_by("tell", "keep", said), "the friend's own words alone")
        self.assertEqual(count.decided_by("keep", "keep", said), "nothing: the same without asking")
        self.assertEqual(count.decided_by("tell", "keep", dict.fromkeys(said, "keep")), "only together")
        self.assertEqual(count.decided_by("tell", "keep", dict.fromkeys(said, "tell")), "any of several")

    def test_equal_ends_count_for_both(self):
        self.assertEqual(count.best_of(50, 52), (True, True))
        self.assertEqual(count.best_of(50, 60), (False, True))


if __name__ == "__main__":
    unittest.main()
