"""The third written story, outside the game. The names of the tests give nothing of it away."""
import contextlib
import io
import pathlib
import random
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))

import talk_friends  # noqa: E402
from talk import friends as story  # noqa: E402


class Friends(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.found = talk_friends.follow()

    def test_every_line_can_be_reached_and_every_ending(self):
        self.assertEqual(self.found["used"], {choice for place in story.PLACES.values() for choice in place})
        openings = {text for place in story.OPEN.values() for versions in place for _, text in versions}
        self.assertEqual(openings - self.found["shown"], set())
        endings = {end: {text for kept, where in self.found["combined"] if where == end for text in talk_friends.versions_of(story.MORE.get(end, ()), kept)} for end in story.ENDS}
        for end, place in story.MORE.items():
            self.assertEqual({text for versions in place for _, text in versions}, endings[end], end)
        self.assertEqual(set(self.found["ends"]), set(story.ENDS))
        self.assertEqual(set(story.LEFT), set(story.ENDS))
        for marks, text in story.FOLLOWED:
            self.assertTrue(any(talk_friends.fits(marks, kept) for kept, _ in self.found["combined"]), text)

    def test_nobody_speaks_of_what_they_have_not_heard(self):
        self.assertEqual(self.found["wrong"], set())

    def test_who_knows_what_fits_every_ending(self):
        knowing = {"saturdays", "slowly", "even", "porch", "truth"}
        for kept, end in self.found["combined"]:
            knows = "joan:knows" in kept
            self.assertEqual(knows, end in knowing, end)
            self.assertEqual(knows, "told" in kept or "brought it" in kept)
            self.assertTrue("truth" in kept or "told" not in kept)
            self.assertFalse({"truth", "bag"} <= kept)
            self.assertTrue("bag" in kept or "brought it" not in kept)
            self.assertEqual("joan:drunk" in kept, end in ("aloud", "shut", "tookback"))
            if end == "cornered":
                self.assertIn("truth", kept)
            if end == "lot":
                self.assertIn("lot", kept)
            for group in ("joan:", "event:", "word:", "last:"):
                self.assertEqual(sum(key.startswith(group) for key in kept), 1, group)

    def test_the_last_page_never_says_that_you_did_not_know_what_you_were_told(self):
        for kept, end in self.found["combined"]:
            if "joan:drunk" in kept and {"sober", "truth"} & kept:
                self.assertNotIn("You didn't know", talk_friends.after(kept, end))

    def test_an_ending_takes_up_what_the_player_brought_about(self):
        for kept, end in self.found["combined"]:
            for mark in ("lot", "joan:hint", "joan:sober", "joan:glove"):
                settled = (mark == "lot" and end == "lot") or (mark != "lot" and end in ("said", "cornered", "glove"))
                if mark in kept and not settled:
                    self.assertNotEqual(talk_friends.ending(kept, end), talk_friends.ending(kept - {mark}, end), (mark, end))

    def test_the_long_speech_takes_up_what_was_just_said(self):
        starts = {choice[1]: talk_friends.opening("think", frozenset(mark[1:] for mark in choice[3:] if mark[0] == "+"))[0] for choice in story.PLACES["saturday"]}
        self.assertEqual(len(set(starts.values())), 4)  # two of the five say the same thing

    def test_there_is_always_a_choice_and_one_that_is_not_kind(self):
        for place, seen in self.found["places"].items():
            for number, hard in seen:
                self.assertGreaterEqual(number, 3, place)
                self.assertTrue(hard, place)

    def test_each_choice_has_an_answer_of_its_own(self):
        answers = [choice[1] for place in story.PLACES.values() for choice in place]
        self.assertEqual(len(set(answers)), len(answers))

    def test_the_player_never_sees_how_a_choice_is_counted(self):
        for seed in range(30):
            draw = random.Random(seed)
            with contextlib.redirect_stdout(io.StringIO()) as shown:
                talk = talk_friends.play(lambda _="": str(draw.randint(1, 3)))
            self.assertIn("What was fixed before you began", talk[-1])
            self.assertNotRegex(shown.getvalue().lower(), r"\bhard\"|score\b(?! sheet)|best ending|\+|truth:|joan:|event:")


if __name__ == "__main__":
    unittest.main()
