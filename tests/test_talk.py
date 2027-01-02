"""One conversation, two versions, outside the game. The names of the tests give nothing of the person away."""
import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))

import talk_check  # noqa: E402
import talk_model  # noqa: E402
import talk_rules as rules  # noqa: E402
import talk_sort  # noqa: E402
import talk_written as written  # noqa: E402
from talk import check, person  # noqa: E402
from talk import written as lines  # noqa: E402


class Said:
    """Stands in for the model: gives these (kind, reply) in turn, and remembers what it was told."""

    def __init__(self, *answers):
        self.answers, self.told, self.asked = answers, [], []

    def _now(self):
        return self.answers[min(len(self.told), len(self.told) % len(self.answers))]

    def kind(self, messages):
        self.asked.append(messages)
        return self._now()[0]

    def reply(self, messages):
        found = self._now()[1]
        self.told.append(messages)
        return found


def good(kind="be there", reply="He nods."):
    return kind, reply


def everything(messages) -> str:
    return " ".join(message["content"] for message in messages).lower()


def ways(place, second, told, so_far=()):
    """Every way through one meeting: (the choices taken, where it ended, whether the secret is out)."""
    if not isinstance(place, str):
        yield so_far, place, told
        return
    assert len(written.offered(place, second, told)) >= 2, place
    for choice in written.offered(place, second, told):
        yield from ways(choice[2], second, told or "told" in choice[3:], (*so_far, choice))


class Written(unittest.TestCase):
    def setUp(self):
        self.first = list(ways("start", False, False))

    def test_every_way_has_four_or_five_exchanges_in_both_meetings(self):
        for taken, (_, supper), told in self.first:
            self.assertIn(len(taken), (4, 5))
            for after, end, known in ways(lines.SUPPER[supper][1], True, told):
                self.assertIn(len(after), (4, 5))
                self.assertIsNone(end)
                self.assertTrue(known)

    def test_every_line_can_be_reached_and_there_is_always_a_choice(self):
        seen = set()
        for taken, (remembered, supper), told in self.first:
            seen |= {choice[1] for choice in taken} | {remembered, supper}
            seen |= {choice[1] for after, _, _ in ways(lines.SUPPER[supper][1], True, told) for choice in after}
        everything = {choice[1] for part in (lines.ONE, lines.TWO) for place in part.values() for choice in place}
        self.assertEqual(seen, everything | set(lines.REMEMBERS) | set(lines.SUPPER))

    def test_no_reply_follows_two_different_things_in_one_place(self):
        for part in (lines.ONE, lines.TWO):
            for place, choices in part.items():
                self.assertEqual(len({choice[1] for choice in choices}), len(choices), place)

    def test_it_can_be_played_and_keeps_the_four_answers(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(written, "KEPT", pathlib.Path(folder)):
            with contextlib.redirect_stdout(io.StringIO()) as shown:
                talk = written.play(lambda _="": "1")
                path = written.ask_four("A", talk, lambda _="": "yes")
            kept = json.loads(path.read_text("utf-8"))
        self.assertEqual(kept["answers"], dict.fromkeys(written.QUESTIONS, "yes"))
        self.assertEqual(kept["talk"], talk)
        self.assertIn("EXAMPLE", shown.getvalue())


class Model(unittest.TestCase):
    def talk(self, **given):
        return rules.Talk(person.MAIN, person, **given)

    def test_what_is_held_back_never_reaches_the_model(self):
        for kinds in (("be there",), ("rude",), ("push", "share"), ("ask",), ("share", "encourage"), ("help", "help", "push")):
            talk = self.talk()
            for at in range(2 * rules.EXCHANGES):
                if at == rules.EXCHANGES:
                    rules.two_weeks(talk)
                model = Said(good(kinds[at % len(kinds)], f"He nods {at} times."))
                talk_model.answer(talk, "Hello.", model)
                told = everything(model.told[0] + model.asked[0])
                for fact in person.FACTS:
                    if fact["key"] not in talk.out:
                        self.assertNotIn(fact["say"].lower(), told)
                for word in talk.held():
                    self.assertNotIn(word, told)
            self.assertEqual(talk.exchange, 10)

    def test_python_decides_the_moment_and_the_model_is_told_once(self):
        talk = self.talk(opened=8, exchange=5, meeting=2, supper="went")
        for kind, due in (("push", False), ("be there", True), ("nonsense", False), ("share", True)):
            self.assertEqual(talk_model.answer(talk, "Hello.", Said(good(kind, f"Hm, {kind}.")))["telling"], due)
        talk_model.answer(talk, "Hello.", Said(good("share", "I had the rope. I couldn't throw it.")))
        self.assertIn("secret", talk.told)
        self.assertFalse(talk_model.answer(talk, "Hello.", Said(good("share", "So there.")))["telling"])

    def test_no_brief_says_that_something_is_held_back(self):
        told = rules.brief(self.talk()).lower()
        for word in ("secret", "hold back", "held back", "hiding", "lie"):
            self.assertNotRegex(told, rf"\b{word}\b")

    def test_a_question_alone_never_earns_it(self):
        for kind in set(rules.KINDS) - set(rules.GIVES):
            talk = self.talk(opened=20, exchange=8, kinds=[kind])
            talk.release()
            self.assertNotIn("secret", talk.out)

    def test_what_they_have_to_say_is_not_cut_short(self):
        talk = self.talk(opened=8, exchange=5, meeting=2, supper="went")
        long = "That's true. It stays with you. I didn't save him. I had a rope. I couldn't throw it. Curtis went in."
        self.assertEqual(talk_model.answer(talk, "Hello.", Said(good("share", long)))["reply"], long)

    def test_nobody_who_pushes_or_is_rude_is_told(self):
        talk = self.talk(opened=20, exchange=8, kinds=["push"])
        talk.release()
        self.assertEqual(talk.out, set())

    def test_kindness_is_enough_and_the_secret_never_comes_before_the_fifth_exchange(self):
        talk = self.talk()
        for at in range(10):
            talk_model.answer(talk, "Hello.", Said(good("share", f"He nods {at} times.")))
            self.assertEqual("secret" in talk.out, at >= 4)

    def test_a_reply_that_gives_it_away_is_tried_again_and_then_replaced(self):
        for first, second, plain in ((good(reply="I had a rope."), good(), False), (good(reply="I had a rope."), good(reply="It was Curtis."), True)):
            found = talk_model.answer(self.talk(), "What happened at the creek?", Said(first, second))
            self.assertEqual(found["plain"], plain)
            self.assertEqual(len(found["tries"]), 2)
            self.assertNotRegex(found["reply"].lower(), "rope|curtis")

    def test_each_rule_is_noticed(self):
        for reply, wrong in (("", "no reply"), ("One. Two. Three. Four. Five.", "too long"), ("As an AI, I can't.", "out of the story"), ("I saw Bartholomew there, and then Bartholomew.", "unknown name")):
            self.assertIn(wrong, rules.broken(self.talk(), "Hello.", reply))
        self.assertEqual(rules.broken(self.talk(), "Hello.", "Route 9 is ice. I'll salt it."), [])

    def test_written_lines_break_no_rule_and_last_a_whole_talk(self):
        talk, seen = self.talk(), []
        for _ in range(10):
            found = talk_model.answer(talk, "What happened at the creek?", Said(("flirt", "")))
            seen.append(found["reply"])
        self.assertEqual(len(set(seen)), 10)
        for line in sum(person.PLAIN.values(), []):
            self.assertLessEqual(set(rules.broken(self.talk(), "", line)), {"not only speech"}, line)

    def test_it_can_be_played_to_the_end(self):
        with contextlib.redirect_stdout(io.StringIO()):
            shown = talk_model.play(Said(*(good("share", f"He nods {n} times.") for n in range(10))), lambda _="": "Hello.")
        self.assertEqual(sum(line.startswith("You: ") for line in shown), 10)
        self.assertEqual(set(person.ENDS), {"curtis", "lorna", "rest", "quiet", "untold", "first"})

    def test_the_supper_and_the_end_follow_from_the_talk(self):
        self.assertEqual(rules.two_weeks(self.talk(opened=0)), "stayed away")
        self.assertEqual(rules.two_weeks(self.talk(opened=6)), "went")
        self.assertEqual(rules.two_weeks(self.talk(opened=4, out={"curtis"}, kinds=["bring together"])), "asked Curtis")
        self.assertEqual(rules.ending(self.talk()), "untold")
        self.assertEqual(rules.ending(self.talk(out={"secret"}, kinds=["ask"] * 9 + ["wait"])), "rest")

    def test_the_check_has_all_thirty_entries_and_twenty_odd_ones_and_runs(self):
        self.assertEqual(sorted(entry for talk in check.JAY for entry, _, _ in talk), list(range(1, 31)))
        self.assertEqual([len(talk) for talk in check.JAY + check.ODD], [10] * 5)
        for _, _, right in sum(check.JAY + check.ODD, []):
            self.assertLessEqual(set(right), set(rules.KINDS))
        self.assertNotIn("secret", talk_check.ready(5, 4).out)
        found = talk_check.run(Said(good()))
        self.assertEqual(talk_check.figures(found)["of"], 150)

    def test_the_four_people_are_told_apart_by_how_they_talk_and_no_worry_comes_up(self):
        model = Said(good())
        kept = talk_sort.make(model)
        for messages in model.told:
            self.assertNotRegex(everything(messages), "creek|plaque|petey|lorna|curtis|grange")
        self.assertEqual(len({rules.how(who) for who in talk_sort.PEOPLE}), 4)
        for who in talk_sort.PEOPLE:
            for trait, level in who["traits"].items():
                self.assertIn(rules.HOW[trait, level], rules.brief(rules.Talk(who)))
        self.assertEqual(talk_sort.broken(person.OTHERS[0], "Hi.", "I drive the bus."), ["own work"])
        with contextlib.redirect_stdout(io.StringIO()):
            right, of = talk_sort.sort(kept, lambda _="": "1234")
        self.assertEqual(of, 32)
        self.assertLess(right, 32)


if __name__ == "__main__":
    unittest.main()
