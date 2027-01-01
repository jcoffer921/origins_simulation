"""The second version of the seat (step 1 of friends, partners, and who knows what), outside the game."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))

import seat_friend as seat  # noqa: E402
import seat_friend_count as count  # noqa: E402

DEVELOPMENT = 5_000_000  # never among the circles that are counted


def state(circle: seat.Circle) -> dict:
    return {name: value for name, value in vars(circle).items() if name != "people"}


class Circles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.circles, seed = [], DEVELOPMENT
        while len(cls.circles) < 60:
            if circle := seat.ready(seed):
                cls.circles.append(circle)
            seed += 1

    def evening(self, circle: seat.Circle, needs: set) -> seat.Circle | None:
        """A copy on its next evening, if everybody needed is there."""
        circle = circle.copy()
        circle.evening()
        return circle if needs <= set(circle.present) else None

    def with_both(self) -> list[seat.Circle]:
        found = [self.evening(c, {c.confider, c.friend}) for c in self.circles]
        found = [c for c in found if c]
        self.assertGreater(len(found), 20)
        return found

    def test_eight_adults_and_how_it_starts(self):
        for c in self.circles:
            self.assertEqual(len(c.people), 8)
            self.assertTrue(all(p.age >= 22 for p in c.people))
            self.assertTrue(c.in_love(c.confider, c.friend))
            self.assertNotIn(frozenset((c.confider, c.friend)), c.honest)
            self.assertEqual((c.partner[c.confider], c.partner[c.friend]), (None, None))

    def test_no_interest_where_the_preference_rules_it_out(self):
        for c in self.circles:
            for one in c.people:
                for two in c.people:
                    if one is not two and not seat.likes(one, two.sex):
                        self.assertEqual(c.interest[one.id][two.id], 0)

    def test_the_same_again_and_a_copy_is_its_own(self):
        for c in self.circles[:10]:
            again, before = seat.ready(c.seed), state(c.copy())
            one = c.copy()
            for circle in (one, again):
                for _ in range(6):
                    circle.evening()
                    circle.fortnight()
            self.assertEqual(state(one), state(again))
            self.assertEqual(state(c), before)

    def test_asking_changes_nothing(self):
        for c in self.circles:
            quiet, asked = c.copy(), c.copy()
            for _ in range(6):
                quiet.evening()
                for who in asked.evening().there:
                    asked.act("ask", who)
                quiet.fortnight()
                asked.fortnight()
            self.assertEqual(state(quiet), state(asked))

    def test_every_other_way_changes_something_for_whoever_it_is_done_to(self):
        for c in self.with_both():
            one, two = c.confider, c.friend
            for what in (("encourage", one), ("share", two), ("tell", two), ("be there", one), ("bring together", one, two)):
                now = c.copy()
                now.act(*what)
                self.assertNotEqual(state(now), state(c), what)

    def test_a_hint_says_less_than_telling_and_not_everybody_understands_it(self):
        understood = 0
        for c in self.with_both():
            one, two = c.confider, c.friend
            hinted, told = c.copy(), c.copy()
            hinted.act("share", two)
            told.act("tell", two)
            understood += hinted.belief[two][one][two] > c.belief[two][one][two]
            self.assertGreaterEqual(told.belief[two][one][two], hinted.belief[two][one][two])
        self.assertTrue(0 < understood < len(self.with_both()))

    def test_they_remember_being_pushed_and_an_apology_gives_back_half(self):
        for c in self.with_both():
            one = c.confider
            c.act("encourage", one)
            before = c.player[one]
            c.act("encourage", one)
            pushed = c.player[one]
            self.assertLess(pushed, before)
            self.assertIn((one, "feels pushed"), c.says)
            c.act("apologize", one)
            self.assertAlmostEqual(c.player[one], (before + pushed) / 2)
            self.assertFalse(c.can("apologize", one))

    def test_telling_costs_trust_once_it_is_found_out_and_less_if_admitted_first(self):
        for c in self.with_both():
            one, two = c.confider, c.friend
            c.act("tell", two)
            trust = c.player[one]
            found, admitted = c.copy(), c.copy()
            found._found_out(one, two)
            admitted.act("apologize", one)
            admitted._found_out(one, two)
            self.assertLess(found.player[one], admitted.player[one])
            self.assertLess(admitted.player[one], trust)

    def test_nobody_blames_the_player_for_what_never_reached_the_friend(self):
        for c in self.with_both():
            other = next((i for i in c.present if i not in (c.confider, c.friend)), None)
            if other is None:
                continue
            c.act("tell", other)
            trust = c.player[c.confider]
            c._found_out(c.confider, c.friend)
            self.assertEqual(c.player[c.confider], trust)

    def test_what_two_agreed_to_keep_is_not_said(self):
        private = 0
        for c in self.circles:
            now, seen = count.play(c.copy(), count.Encourages(c))
            pair = frozenset((c.confider, c.friend))
            if pair in now.private:
                private += 1
                self.assertEqual(now.answer(c.friend), "that is between us")
                self.assertFalse(any(what == "tells you that they have talked" for s in seen for _, what in s.said))
        self.assertGreater(private, 0)

    def test_numbers_stay_in_their_limits(self):
        for c in self.circles[:30]:
            now, seen = count.play(c.copy(), count.Mixed(c))
            for i in range(8):
                self.assertTrue(0 <= now.player[i] <= 100 and 0 <= now.courage[i] <= 100 and now.strain[i] >= 0)
                if now.partner[i] is not None:
                    self.assertEqual(now.partner[now.partner[i]], i)
                for j in range(8):
                    self.assertTrue(i == j or now.highest[i][j] / 2 - 1e-9 <= now.affection[i][j] <= 100)
                    self.assertTrue(all(0 <= b <= 100 for b in now.belief[i][j]) and now.hurt[i][j] >= 0)
            for evening in seen:
                for i, j in evening.beside.items():
                    self.assertEqual(evening.beside[j], i)
                    self.assertIn(i, evening.there)

    def test_two_conversations_an_evening_each_with_somebody_else(self):
        for c in self.circles[:30]:
            player = count.Mixed(c)
            count.play(c.copy(), player)
            for number in range(1, 7):
                whom = [what[2] for what in player.log if what[0] == number]
                self.assertLessEqual(len(whom), 2)
                self.assertEqual(len(whom), len(set(whom)))

    def test_a_script_gives_the_same_as_the_player_who_wrote_it(self):
        for c in self.circles[:30]:
            player = count.Mixed(c)
            one, seen = count.play(c.copy(), player)
            two, again = count.play(c.copy(), None, player.log)
            self.assertEqual((state(one), seen), (state(two), again))


class Judging(unittest.TestCase):
    def test_every_answer_can_come_from_every_truth(self):
        self.assertEqual(set(seat.V["friend_says"]), set(seat.TRUTHS))
        for weights in seat.V["friend_says"].values():
            self.assertEqual(set(weights), set(seat.FRIEND_SAYS))
            self.assertTrue(all(weight > 0 for weight in weights.values()))

    def test_three_figures_are_compared_one_by_one(self):
        one = {"closeness": 70, "hurt": False, "honest": False}
        self.assertTrue(count.no_worse(one, one | {"closeness": 74}))
        self.assertFalse(count.no_worse(one, one | {"closeness": 76}))
        self.assertFalse(count.no_worse(one, one | {"honest": True}))
        self.assertFalse(count.no_worse(one | {"hurt": True, "honest": True}, one))

    def test_gives_away(self):
        self.assertTrue(count.gives_away(20, 0.75, 0.25))
        self.assertTrue(count.gives_away(20, 0.05, 0.25))
        self.assertFalse(count.gives_away(19, 1, 0.25))
        self.assertFalse(count.gives_away(50, 0.4, 0.25))


if __name__ == "__main__":
    unittest.main()
