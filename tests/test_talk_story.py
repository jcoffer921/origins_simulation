"""The second written story, outside the game. The names of the tests give nothing of it away."""
import contextlib
import io
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))

import talk_story  # noqa: E402
from talk import thanksgiving as story  # noqa: E402


class Story(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.found = talk_story.follow()

    def choices(self):
        for part in (story.ONE, story.TWO, story.THREE, story.CHOOSE, story.LAST):
            for place, choices in part.items():
                yield place, choices

    def test_every_line_can_be_reached_and_every_ending(self):
        everything = {choice[1] for _, choices in self.choices() for choice in choices} | set(story.REMEMBERS.values()) | set(story.BROKEN.values())
        self.assertEqual(self.found["shown"], everything | {text for text, _ in story.EVENT.values()})
        self.assertEqual(set(self.found["ends"]), set(story.ENDS))
        self.assertEqual(set(story.LEFT), set(story.ENDS))
        for key, _ in story.FOLLOWED:
            self.assertTrue(any(key in kept for kept, _ in self.found["combined"]), key)

    def test_nobody_speaks_of_what_they_have_not_heard(self):
        self.assertEqual(self.found["wrong"], set())

    def test_who_knows_what_fits_every_ending(self):
        for kept, end in self.found["combined"]:
            knows, heard = "truth" in kept, "nora:knows" in kept
            self.assertEqual(heard, bool({"event:shouting", "event:pretend"} & kept))
            self.assertTrue(knows or not heard)
            if end in ("never", "theirs"):
                self.assertFalse(knows)
            if end in ("told", "cold", "letter", "kept", "found", "unsaid"):
                self.assertTrue(knows)
            if end in ("found", "unsaid"):
                self.assertTrue(heard)
            if end in ("letter", "kept"):
                self.assertFalse(heard)
            self.assertEqual(knows, talk_story.value(kept, "word") is not None)
            self.assertEqual(sum(key.startswith("nora:") for key in kept), 1)
            self.assertEqual(sum(key.startswith("event:") for key in kept), 1)

    def test_there_is_always_a_choice_and_one_that_is_not_kind(self):
        for seen in self.found["places"].values():
            for number, hard in seen:
                self.assertGreaterEqual(number, 3)
                self.assertTrue(hard)

    def test_each_choice_has_an_answer_of_its_own(self):
        for place, choices in self.choices():
            self.assertEqual(len({choice[1] for choice in choices}), len(choices), place)

    def test_the_player_never_sees_how_a_choice_is_counted(self):
        for answers in ("1", "2", "3"):
            with contextlib.redirect_stdout(io.StringIO()) as shown:
                talk = talk_story.play(lambda _="": answers)
            self.assertIn("What was fixed before you began", talk[-1])
            self.assertNotRegex(shown.getvalue().lower(), r"hard|score|best ending|\+|truth:")


if __name__ == "__main__":
    unittest.main()
