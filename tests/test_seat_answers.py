"""The third version of the seat (step 1 of friends, partners, and who knows what), outside the game: every move gets an answer."""
import contextlib
import io
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))

import seat_answers as seat  # noqa: E402
import seat_answers_count as count  # noqa: E402
import seat_play  # noqa: E402

DEVELOPMENT = range(8_000_000, 8_000_120)  # never among the circles that are counted or played


def state(circle: seat.Circle) -> dict:
    return {name: value for name, value in vars(circle).items() if name not in ("asked", "known", "talked", "now")}


class Answers(unittest.TestCase):
    def test_asking_changes_nothing_but_what_the_player_knows(self):
        for seed in DEVELOPMENT:
            quiet, asked = seat.Circle(seed), seat.Circle(seed)
            for _ in range(6):
                self.assertEqual(quiet.evening(), asked.evening())
                for _ in range(2):
                    move = count.always("ask", None, asked, 0)
                    if move:
                        asked.act(move)
                quiet.close()
                asked.close()
                self.assertEqual(state(quiet), state(asked))

    def test_every_other_move_is_answered_on_the_next_evening(self):
        for seed in DEVELOPMENT:
            circle = seat.Circle(seed)
            for _ in range(5):
                circle.evening()
                move = count.mixed(circle, 0)
                if move and move.way != "ask":
                    circle.act(move)
                    circle.close()
                    shown = circle.evening()
                    self.assertTrue(any(move.who in (f.who, f.other) and f.kind == "mark" for f in shown.facts), (seed, move))
                circle.close()

    def test_an_answer_comes_at_once_too_and_has_a_text(self):
        for seed in DEVELOPMENT:
            circle = seat.Circle(seed)
            for _ in range(6):
                evening = circle.evening()
                for fact in evening.facts:
                    self.assertNotIn("{", seat.told(circle, fact))
                for turn in range(2):
                    move = count.mixed(circle, turn)
                    if move:
                        self.assertTrue(seat_play.label(circle, move))
                        self.assertNotIn("{", seat_play.label(circle, move))
                        text = seat.heard(circle, move, circle.act(move))
                        self.assertTrue(text)
                        self.assertNotIn("{", text)
                circle.close()

    def test_every_answer_about_the_two_fits_every_truth(self):
        tables = list(seat.V["scenes"].values())[:6] + [seat.V["friend_says"], seat.V["others_think"]]
        for table in tables:
            self.assertEqual(set(table), set(seat.TRUTHS))
            for answer in table["nothing"]:
                self.assertTrue(all(table[truth][answer] > 0 for truth in seat.TRUTHS))
        for scene in ("together", "group", "brings", "apart", "one away"):
            self.assertIn(scene, seat.V["scenes"]["after yes"])
            self.assertIn(scene, seat.V["scenes"]["after no"])

    def test_only_what_fits_is_offered(self):
        for seed in DEVELOPMENT:
            circle = seat.Circle(seed)
            for _ in range(6):
                evening = circle.evening()
                for who in range(6):
                    moves = circle.options(who)
                    self.assertEqual(len(moves), len(set(moves)))
                    self.assertLessEqual(len(moves), 9)
                    if evening.place[who] == "away":
                        self.assertEqual(moves, [])
                    asked = evening.question and evening.question[0] == who
                    self.assertEqual(bool(moves) and bool(asked), any(move.way == "dodge" for move in moves))
                circle.close()
            self.assertRaises(ValueError, circle.act, seat.Move("dodge", 9 % 6, "nonsense"))


class Circles(unittest.TestCase):
    def test_six_adults_whose_preferences_allow_the_truth(self):
        for seed in DEVELOPMENT:
            circle = seat.Circle(seed)
            self.assertEqual(len(set(circle.names)), 6)
            self.assertTrue(all(person.age >= 22 for person in circle.people))
            one, two = circle.people[seat.ONE], circle.people[seat.TWO]
            self.assertGreater(seat.likes(one, two.sex), 0)
            if circle.truth == "the same":
                self.assertGreater(seat.likes(two, one.sex), 0)

    def test_the_same_moves_give_the_same_evenings(self):
        for seed in DEVELOPMENT:
            one, seen, did = count.play(seed, count.mixed)
            two, again, _ = count.play(seed, None, [what[:3] for what in did])
            self.assertEqual((state(one), seen), (state(two), again))

    def test_a_worry_ends_by_itself_and_better_with_help(self):
        alone = helped = 0
        for seed in DEVELOPMENT:
            circle, _, _ = count.play(seed)
            self.assertNotIn("open", circle.worry_state[1:])
            alone += circle.worry_state.count("better")
            helped += count.play(seed, lambda c, turn: count.always("help", None, c, turn))[0].worry_state.count("better")
        self.assertGreater(helped, alone)

    def test_nobody_sits_with_somebody_who_is_away(self):
        for seed in DEVELOPMENT:
            circle, seen, _ = count.play(seed, count.mixed)
            for evening in seen:
                scene = next(f.key for f in evening.facts if f.kind == "scene")
                self.assertEqual(evening.place[seat.ONE] == "away", scene == "one away")
                self.assertEqual(evening.place[seat.TWO] == "away", scene == "friend away")
                for fact in evening.facts:
                    if fact.kind == "touched":
                        self.assertNotEqual(evening.place[seat.TOUCHED], "away")
                    if fact.kind == "worry":
                        self.assertNotEqual(evening.place[fact.who], "away")

    def test_a_wrong_is_remembered_and_an_apology_gives_part_of_it_back(self):
        tried = 0
        for seed in DEVELOPMENT:
            circle = seat.Circle(seed)
            circle.evening()
            move = seat.Move("bring together", seat.ONE, seat.TWO)
            if circle.truth != "already knows" or move not in circle.options(seat.ONE):
                continue
            before = circle.trust[seat.TWO]
            circle.act(move)
            self.assertEqual(circle.wrongs[seat.TWO, "set up"], "known")
            after = circle.trust[seat.TWO]
            circle._apologize(seat.TWO, None, True, None)
            self.assertTrue(after < circle.trust[seat.TWO] < before)
            tried += 1
        self.assertGreater(tried, 5)


class Playing(unittest.TestCase):
    def test_it_can_be_played_to_the_end_and_says_what_was_true_only_there(self):
        for number in range(10):
            with mock.patch.object(seat_play, "FIRST", DEVELOPMENT[number]), mock.patch("builtins.input", side_effect=["1", "9", "2", "0"] * 200):
                with contextlib.redirect_stdout(io.StringIO()) as shown:
                    seat_play.play(1)
            text = shown.getvalue()
            truth = text.index("=== What was true")
            self.assertEqual(text.count("=== Evening"), 6)
            self.assertIn("=== The same evenings without you", text)
            self.assertNotIn("{", text)
            for known in seat_play.TRUE.values():
                self.assertNotIn(seat.say(seat.Circle(DEVELOPMENT[number]), known), text[:truth])

    def test_the_circles_to_play_are_not_counted(self):
        for first, wanted in (count.COUNTED, count.CHECKED, count.LINES):
            self.assertTrue({9001, 9002, 9003}.isdisjoint(range(first, first + wanted)))
        self.assertEqual(seat_play.FIRST, 9001)


class Judging(unittest.TestCase):
    def test_gives_away(self):
        usual = dict.fromkeys(seat.TRUTHS, 0.25)
        self.assertFalse(count.gives_away(usual, usual, 100))
        self.assertTrue(count.gives_away(usual | {"nothing": 0.06}, usual, 20))
        self.assertTrue(count.gives_away(usual | {"the same": 0.8}, usual, 20))
        self.assertFalse(count.gives_away(usual | {"the same": 1}, usual, 19))

    def test_ending_alike_and_being_right_are_two_things(self):
        end = {"closeness": 70, "hurt": False, "honest": False, "worries": 2}
        alike = {"nothing": end, "ask": end, "tell": end, "share": end | {"honest": True}}
        self.assertEqual(count.like_nothing(alike), 0.5)
        self.assertFalse(count.all_alike(alike))
        self.assertTrue(count.as_good(alike["share"], end))
        self.assertFalse(count.as_good(end, alike["share"]))


if __name__ == "__main__":
    unittest.main()
