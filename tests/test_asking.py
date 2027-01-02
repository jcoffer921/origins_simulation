"""Asking people about a public moment (docs/superpowers/specs/2026-12-28-asking-people.md).

Asking only reads the world. What was asked and answered is kept in the player's own file."""
import collections
import dataclasses
import json
import pathlib
import re
import shutil
import sqlite3
from unittest import mock

from origin.config import default_config
from origin.engine import calendar
from origin.engine.clock import DAY, YEAR
from origin.engine.commands import CommandError, Saves
from origin.engine.scheduler import advance
from origin.knowledge import asking, player
from origin.store import encounters, ownership
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.store.encounters import (
    ACCEPTED, NOT_ACCEPTED, OWN_FAULT, THEIR_FAULT, Side, why_code)
from origin.web import pages
from origin.world import answers, lines
from tests.helpers import StoreCase, engine, rust_built
from tests.test_small_moments import KEPT, NOW, Prepared
from tests.web_case import WebCase

RULES = asking.rules()
TODAY = NOW // DAY


def always(manner):
    """Everyone answers in this manner, whoever they are."""
    return mock.patch.object(asking, "manner", lambda *_: manner)


class TheAnswers(StoreCase):
    def test_the_approved_answers_are_there_and_the_three_others_are_not(self):
        kept = answers.read()
        self.assertEqual({name: len(texts) for name, texts in kept.items()}, {
            "a game": 4, "whose turn": 3, "how to do a job": 4, "noise or space": 3, "me": 6,
            "other": 6, "yes": 5, "no": 5, "hold": 7, "refuse": 6})
        everything = " ".join(sum(kept.values(), ()))
        for left_out in ("Whose turn, whose things", "Somebody was too loud", "in different ways"):
            self.assertNotIn(left_out, everything)

    def test_every_approved_answer_is_word_for_word_the_one_in_the_proposal(self):
        path = pathlib.Path(__file__).parents[1] / "docs/superpowers/specs/2026-12-28-asking-people.md"
        approved = dict(re.findall(r"\| (Q[A-Z]\d) \| “(.*)” \|", path.read_text("utf-8")))
        self.assertEqual(len(approved), 49)
        self.assertEqual(sorted(sum(answers.read().values(), ())), sorted(approved.values()))

    def test_every_public_subject_has_answers_and_no_private_one_has(self):
        self.assertEqual({name for name in answers.read() if name in lines.SUBJECTS},
                         set(lines.SUBJECTS[1:]) - lines.PRIVATE)

    def test_a_mistake_in_the_file_is_named(self):
        good = answers.FILE.read_text("utf-8")
        for old, new, said in (("I was. I can admit that.", "I was, again.", "again"),
                               ("I was. I can admit that.", "{A} was.", "{A}"),
                               ("I was. I can admit that.", "“I was.”", "quotation"),
                               ("I was. I can admit that.", "That one’s on me.", "twice"),
                               ("QM1 =", "QM2 =", "cannot be read"), ("[hold]", "[held]", "held")):
            with self.subTest(new):
                self.assertIn(old, good)
                path = self.directory / "answers.toml"
                path.write_text(good.replace(old, new), "utf-8")
                with self.assertRaisesRegex(answers.AnswersError, re.escape(said)):
                    answers.read(path)

    def test_the_other_goes_by_first_name_unless_both_have_the_same_one(self):
        dana, eli = lines.Person(1, "Dana", "Cole", "f"), lines.Person(2, "Eli", "Cole", "m")
        namesake = lines.Person(3, "Dana", "Hart", "f")
        self.assertEqual(answers.say("{B} was in the wrong.", dana, eli), "Eli was in the wrong.")
        self.assertEqual(answers.say("I accepted {B.his} apology.", dana, eli), "I accepted his apology.")
        self.assertEqual(answers.say("That was {B}.", dana, namesake), "That was Dana Hart.")


class HowSomeoneAnswers(StoreCase):
    def shares(self, traits=(), resentment=0, question="wrong"):
        found = collections.Counter(
            asking.manner(1, npc_id, "k", question, frozenset(traits), resentment)
            for npc_id in range(6000))
        return [found[name] / 60 for name in ("tell", "hold", "refuse")]

    def test_the_starting_shares_are_jays(self):
        self.assertEqual((RULES.tell, RULES.hold, RULES.refuse, RULES.questions_a_year, RULES.months,
                          RULES.youngest), (65, 25, 10, 6, 12, 13))
        for share, wanted in zip(self.shares(), (65, 25, 10)):
            self.assertAlmostEqual(share, wanted, delta=2)

    def test_personality_and_this_moment_move_them_and_never_settle_them(self):
        tell, hold, refuse = self.shares()
        self.assertGreater(self.shares({"Outgoing"})[0], tell + 8)
        for trait in ("Reserved", "Diplomatic"):
            self.assertGreater(self.shares({trait})[1], hold + 8)
        self.assertGreater(self.shares({"Stubborn"})[2], refuse + 5)
        self.assertGreater(self.shares(resentment=RULES.resentful_from)[2], refuse + 2)
        self.assertEqual(self.shares(resentment=RULES.resentful_from - 1)[2], refuse)
        for traits in ({"Reserved", "Diplomatic", "Stubborn"}, {"Outgoing", "Reserved"},
                       {"Outgoing", "Stubborn"}):
            self.assertGreater(min(self.shares(traits, 14)), 3)

    def test_refusing_is_for_the_whole_moment(self):
        for npc_id in range(500):
            said = {asking.manner(1, npc_id, "k", question, frozenset(), 0) == "refuse"
                    for question in ("about", "wrong")}
            self.assertEqual(len(said), 1)

    def test_the_numbers_are_in_one_place_and_not_saved_with_a_world(self):
        self.assertNotIn("asking", dataclasses.asdict(default_config()))
        path = self.directory / "values.json"
        path.write_text(json.dumps({"asking": json.loads(asking.CONFIG_PATH.read_text("utf-8"))["asking"]
                                    | {"questions_a_year": 9, "tell": 80}}), "utf-8")
        changed = asking.read_rules(path)
        self.assertEqual((changed.questions_a_year, changed.tell), (9, 80))


class Case(Prepared):
    """The four prepared people as grown-ups, and what they said and did."""

    def prepare(self, name, social=True):
        store = super().prepare(name, social)
        for npc_id in self.ids:
            self.age(npc_id, 40, store)
        return store

    def age(self, npc_id, years, store=None):
        (store or self.store).conn.execute("UPDATE npc SET birth_time = ? WHERE id = ?",
                                           (NOW - years * YEAR - 30 * DAY, npc_id))

    def setUp(self):
        super().setUp()
        self.saves = Saves(self.directory)
        self.file = self.directory / "w.asked.json"

    def talk(self, day=TODAY - 10, code="plain.argue.answered", *, blame=(OWN_FAULT, THEIR_FAULT),
             subject="a game", people=None, store=None, resent=(8, 8), reasons=("", ""), **options):
        """A public argument, or with states of an apology, an apology."""
        line = next(line for line in KEPT.lines if line.code == code)
        one, two = people or self.ids[:2]
        given = {"tie": "neighbors", "place": 2, "inside": False, "line": code} | options
        if line.act == "argue":
            given["subject"] = subject
        states = blame if line.act == "argue" else ("", blame)
        sides = [Side(i, why_code(reason, state), -3, -3, hurt)
                 for i, reason, state, hurt in zip((one, two), reasons, states, resent)]
        return encounters.save(store or self.store, at=int(day * DAY), act=line.act,
                               answer=line.answer, sides=sides, **given)

    def sorry(self, day=TODAY - 5, state=ACCEPTED, **options):
        return self.talk(day, "plain.apologize.none", blame=state, **options)

    def moments(self, npc_id=None, **options):
        """Where each moment on someone's page can be asked about, newest last."""
        return [item.get("ask") for item in self.view(**options).small_moments(npc_id or self.ids[0])]

    def page(self, where, at=None):
        """With the people by their internal numbers, as these tests name them."""
        view = self.view(at)
        page = asking.page(view, where["person"], where["key"], self.saves.asked("w"))
        return page and page | {"people": [person | {"id": view.numbers.whose(person["id"])}
                                           for person in page["people"]]}

    def ask(self, where, who, question, year=None, name="w"):
        who = self.view().numbers.person(who)
        self.saves.ask(name, where["person"], where["key"], who, question,
                       year or calendar.to_date(self.store.sim_time).year)

    def said(self, name="w"):
        return [entry["said"] for entry in self.saves.asked(name).answers]

    def questions(self, where, who, at=None):
        person, = (p for p in self.page(where, at)["people"] if p["id"] == who)
        return [question["id"] for question in person["questions"]]


class WhatCanBeAsked(Case):
    def test_both_people_of_an_argument_and_only_who_was_apologized_to(self):
        dana, eli, *_ = self.ids
        self.talk(), self.sorry()
        argument, apology = self.moments()
        self.assertEqual([self.questions(argument, i) for i in (dana, eli)], [["about", "wrong"]] * 2)
        self.assertEqual([self.questions(apology, i) for i in (dana, eli)], [[], ["accepted"]])
        self.assertEqual(self.moments(), self.moments(eli))  # both pages lead to the same place

    def test_only_arguments_and_apologies(self):
        self.save(TODAY - 9, "plain.help.accepted", place=3, inside=True)
        self.save(TODAY - 8, "CP01")
        self.assertEqual(self.moments(), [None, None])

    def test_what_it_was_about_is_offered_by_the_line_and_never_by_the_saved_subject(self):
        shown = next(line for line in KEPT.lines if line.act == "argue" and line.subject == "a game")
        hidden = next(line for line in KEPT.lines if line.act == "argue" and not line.subject
                      and not line.plain)
        for code, offered in ((shown.code, False), (hidden.code, True), ("plain.argue.none", True)):
            for number, subject in enumerate(("a game", "whose turn", "noise or space")):
                self.talk(TODAY - 9 + number, code, subject=subject)
            for where in self.moments()[-3:]:
                self.assertEqual("about" in self.questions(where, self.ids[0]), offered, code)
            self.store = self.prepare(f"{code}.save")  # a fresh one for the next line
            self.saves.asked = lambda _: asking.NOTHING

    def test_twelve_months_and_no_more(self):
        today = calendar.to_date(NOW)
        first = calendar.to_time(today.replace(year=today.year - 1)) // DAY
        self.talk(first - 1), self.talk(first)
        self.assertEqual([where["open"] for where in self.moments()], [False, True])
        old, recent = self.moments()
        self.assertIsNone(self.page(old))
        self.assertIsNotNone(self.page(recent))

    def test_people_under_thirteen_all_read_the_same(self):
        dana, eli, *_ = self.ids
        self.age(eli, 12)
        self.talk(), self.sorry(), self.sorry(TODAY - 4, people=(eli, dana), state=NOT_ACCEPTED)
        argument, received, made = self.moments()
        self.assertFalse(received["open"])  # nobody else could be asked
        self.assertIsNone(self.page(received))
        shown = []
        for where in (argument, made):
            child, = (p for p in self.page(where)["people"] if p["id"] == eli)
            shown.append(child)
            with self.assertRaises(asking.NotThere):
                self.ask(where, eli, "wrong")
        self.assertEqual(shown[0], shown[1])
        self.assertTrue(shown[0]["young"])
        self.assertEqual(self.questions(argument, dana), ["about", "wrong"])

    def test_turning_thirteen_opens_it(self):
        dana, eli, *_ = self.ids
        self.age(dana, 12), self.age(eli, 12)
        self.talk()
        self.assertFalse(self.moments()[0]["open"])
        self.age(dana, 13)
        self.assertTrue(self.moments()[0]["open"])

    def test_a_private_unknown_or_closed_moment_is_not_there(self):
        self.private(TODAY - 20)
        self.talk()
        where, = self.moments()
        self.save(TODAY - 8, "plain.help.accepted")
        other = self.ids[2]
        shown = [self.view().numbers.person(i) for i in self.ids]
        for person, key in ((where["person"], "0" * 16), (shown[2], where["key"]),
                            (max(shown[:2]), where["key"]), (999, where["key"]),
                            (self.ids[0], where["key"])):
            self.assertIsNone(asking.page(self.view(), person, key, asking.NOTHING))
            with self.assertRaises(asking.NotThere):
                self.saves.ask("w", person, key, shown[0], "wrong", 2028)
        for who, question in ((other, "wrong"), (self.ids[0], "accepted"), (self.ids[0], "why")):
            with self.assertRaises(asking.NotThere):
                self.ask(where, who, question)
        self.assertFalse(self.file.exists())

    def test_nobody_can_be_asked_about_standing_up_for_a_sibling(self):
        dana, eli, june, ada = self.ids
        quarrel = self.talk(code="CA02", people=(eli, june), subject="whose turn")
        before = self.page(self.moments(eli)[0])
        self.save(TODAY - 10, "plain.protect.none", dana, eli, june, tie="household", follows=quarrel)
        self.assertEqual(self.moments(dana), [None])
        self.assertEqual(self.page([w for w in self.moments(eli) if w][0]), before)
        self.assertEqual(len(self.moments(june)), 1)
        self.assertNotIn("Dana", json.dumps(before))

    def test_two_of_a_kind_on_one_day_are_numbered_as_they_happened(self):
        for _ in range(2):
            self.talk()
        first, second = self.moments()
        self.assertNotEqual(first["key"], second["key"])
        self.assertEqual({self.page(w)["same"] for w in (first, second)}, {(1, 2), (2, 2)})
        self.talk(TODAY - 1)
        self.assertEqual(self.moments()[:2], [first, second])

    def test_the_summary_since_a_date_gives_the_same_addresses(self):
        self.talk(TODAY - 10 + .1), self.talk(TODAY - 10 + .9)
        everything = {w["key"] for w in self.moments()}
        late, = self.view().small_moments(self.ids[0], int((TODAY - 9.5) * DAY))
        self.assertIn(late["ask"]["key"], everything)
        self.assertEqual(self.page(late["ask"])["same"], (2, 2))

    def test_an_example_has_nothing_to_ask(self):
        self.talk()
        view = self.view()
        view.example = True
        self.assertEqual([item.get("ask") for item in view.small_moments(self.ids[0])], [None])

    def test_worlds_from_before_subjects_leave_that_question_out(self):
        self.talk()
        before, = self.moments()
        policy = json.loads(self.store.conn.execute("SELECT settings FROM world_policy").fetchone()[0])
        del policy["social"]["subjects"]
        self.store.conn.execute("UPDATE world_policy SET settings = ?", (json.dumps(policy),))
        self.assertEqual(self.moments(), [before])
        self.assertEqual(self.questions(before, self.ids[0]), ["wrong"])
        with self.assertRaises(asking.NotThere):
            self.ask(before, self.ids[0], "about")


class Telling(Case):
    """What someone tells is their own saved side."""

    def answer(self, where, who, question):
        view = self.view()
        return asking.reply(view, where["person"], where["key"], view.numbers.person(who), question)

    def test_what_is_told_is_what_they_think(self):
        dana, eli, *_ = self.ids
        texts = answers.read()

        def of(name, other):
            return {text.replace("{B.his}", "his").replace("{B}", other) for text in texts[name]}

        with always("tell"):
            for number, subject in enumerate(("a game", "whose turn", "how to do a job", "noise or space")):
                self.talk(TODAY - 30 + number, subject=subject)
                where = self.moments()[-1]
                self.assertIn(self.answer(where, eli, "about"), of(subject, ""))
                self.assertIn(self.answer(where, dana, "wrong"), of("me", ""))
                self.assertIn(self.answer(where, eli, "wrong"), of("other", "Dana"))
            for number, (state, name) in enumerate(((ACCEPTED, "yes"), (NOT_ACCEPTED, "no"))):
                self.sorry(TODAY - 5 + number, state, people=(eli, dana))
                self.assertIn(self.answer(self.moments()[-1], dana, "accepted"), of(name, "Eli"))

    def test_the_manner_is_settled_before_anyone_looks_at_the_answer(self):
        """Other blame, other reasons, other subjects and private quarrels change no manner."""
        def manners(blame, reasons, subject, private):
            store = self.prepare(f"m{len(list(self.directory.iterdir()))}.save")
            for number in range(40):
                day = TODAY - 50 + number
                cause = self.private(day - .5, store=store) if private else None
                self.talk(day, subject=subject, blame=blame, reasons=reasons, store=store,
                          follows=cause, tie="family" if private else "neighbors")
            view, seen = self.view(store=store), []
            for item in view.small_moments(self.ids[0]):
                for who in self.ids[:2]:
                    for question in ("about", "wrong"):
                        words = asking.reply(view, item["ask"]["person"], item["ask"]["key"],
                                             view.numbers.person(who), question)
                        seen.append(words if words in {*kept["hold"], *kept["refuse"]} else "told")
            return [asking.page(view, item["ask"]["person"], item["ask"]["key"], asking.NOTHING)
                    for item in view.small_moments(self.ids[0])], seen

        kept = answers.read()
        first = manners((OWN_FAULT, THEIR_FAULT), ("", ""), "a game", False)
        self.assertEqual(first, manners((THEIR_FAULT, OWN_FAULT), ("Selfish", "resentment"),
                                        "noise or space", True))
        self.assertGreater(len(set(first[1])), 3)

    def test_a_missing_view_is_never_made_up(self):
        self.talk(blame=("", ""))
        where, = self.moments()
        with always("tell"):
            self.assertIn(self.answer(where, self.ids[0], "wrong"), answers.read()["hold"])


class ThePlayersFile(Case):
    def test_an_answer_is_kept_and_asking_twice_costs_nothing(self):
        self.talk()
        where, = self.moments()
        dana, eli, *_ = self.ids
        self.assertEqual(self.page(where)["left"], 6)
        with always("tell"):
            self.ask(where, dana, "wrong")
            kept = self.file.read_bytes()
            self.ask(where, dana, "wrong")
        with always("refuse"):
            self.ask(where, dana, "wrong")
        self.assertEqual(self.file.read_bytes(), kept)
        page = self.page(where)
        self.assertEqual(page["left"], 5)
        answer, = page["people"][0]["answers"]
        self.assertIn(answer["said"], answers.read()["me"])
        self.assertEqual(answer["asked"], calendar.to_date(NOW).isoformat())
        self.assertEqual(self.questions(where, dana), ["about"])

    def test_a_refusal_costs_one_and_closes_the_moment_for_them_alone(self):
        self.talk()
        where, = self.moments()
        dana, eli, *_ = self.ids
        with always("refuse"):
            self.ask(where, dana, "wrong")
            self.ask(where, dana, "about")  # a page that was still open: nothing is spent
        self.assertEqual((self.page(where)["left"], self.questions(where, dana)), (5, []))
        self.assertEqual(self.questions(where, eli), ["about", "wrong"])
        self.assertEqual(len(self.said()), 1)

    def test_six_a_calendar_year_and_unused_ones_are_lost(self):
        for number in range(4):
            self.talk(TODAY - 10 + number)
        places = self.moments()
        with always("hold"):
            for where in places[:3]:
                for who in self.ids[:2]:
                    self.ask(where, who, "wrong")
            self.assertEqual(self.page(places[3])["left"], 0)
            self.saves = Saves(self.directory)  # reopened
            with self.assertRaisesRegex(CommandError, "2028"):
                self.ask(places[3], self.ids[0], "wrong")
            self.ask(places[0], self.ids[0], "wrong")  # answered already
            self.assertEqual(len(self.said()), 6)
            self.store.sim_time = calendar.add_months(NOW, 6)
            self.assertEqual(self.page(places[3])["left"], 6)
            with self.assertRaisesRegex(CommandError, "year"):
                self.ask(places[3], self.ids[0], "wrong", year=2028)  # a page from last year
            self.ask(places[3], self.ids[0], "wrong")
        self.assertEqual(self.page(places[3])["left"], 5)

    def test_an_answer_stays_when_the_moment_is_too_old_to_ask_about(self):
        self.talk()
        where, = self.moments()
        with always("hold"):
            self.ask(where, self.ids[0], "wrong")
        self.store.sim_time = calendar.add_months(NOW, 36)
        page = self.page(where)
        self.assertFalse(page["open"])
        self.assertEqual([p["questions"] for p in page["people"]], [[], []])
        self.assertEqual(len(page["people"][0]["answers"]), 1)
        with self.assertRaises(asking.NotThere):
            self.ask(where, self.ids[1], "wrong")

    def test_an_earlier_date_shows_answers_and_takes_no_questions(self):
        self.talk()
        where, = self.moments()
        with always("hold"):
            self.ask(where, self.ids[0], "wrong")
        page = self.page(where, at=(TODAY - 3) * DAY)
        self.assertFalse(page["today"])
        self.assertEqual(len(page["people"][0]["answers"]), 1)
        self.assertIsNone(self.page(where, at=(TODAY - 11) * DAY))

    def test_the_same_answer_without_the_file_and_years_later(self):
        for number in range(3):
            self.talk(TODAY - 10 + number)
        places = self.moments()

        def everything():
            view = self.view()
            return [asking.reply(view, w["person"], w["key"], view.numbers.person(who), question)
                    for w in places
                    for who in self.ids[:2] for question in ("about", "wrong")]

        before = everything()
        self.ask(places[0], self.ids[0], "wrong")
        first = self.said()
        self.file.unlink()
        self.ask(places[0], self.ids[0], "wrong")
        self.assertEqual(self.said(), first)
        self.assertEqual(first[0], before[1])
        for day in range(3):  # more happens afterwards, and feelings change
            self.talk(TODAY - 2 + day / 4)
        self.assertEqual(everything(), before)

    def test_the_file_holds_no_internal_number_and_not_how_they_answered(self):
        number = self.talk()
        where, = self.moments()
        with always("hold"):
            self.ask(where, self.ids[0], "wrong")
        data = json.loads(self.file.read_text("utf-8"))
        self.assertEqual(set(data), {"save", "answers"})
        entry, = data["answers"]
        self.assertEqual(set(entry), {"asked", "person", "moment", "question", "said"})
        # The names the file has always used, so that answers from before still fit. No page has them.
        self.assertEqual((entry["person"], entry["moment"]), (self.ids[0], "5a2d7d594efa0280"))
        self.assertNotEqual(where["key"], entry["moment"])
        self.assertRegex(where["key"], r"^[0-9a-f]{16}$")
        self.assertNotIn("hold", self.file.read_text("utf-8"))
        self.assertLess(number, 99)  # so that the check above means something

    def test_a_damaged_file_is_kept_and_what_can_be_read_is_still_shown(self):
        self.talk()
        where, = self.moments()
        with always("tell"):
            self.ask(where, self.ids[0], "wrong")
            good = json.loads(self.file.read_text("utf-8"))
            entry = good["answers"][0]
            for number, (text, left) in enumerate((
                    (b"", 6), (b"{\"save\"", 6), (b"\xff\xfe\x00", 6), (b"[]", 6), (b"[" * 100_000, 6),
                    (json.dumps(good | {"save": "another"}).encode(), 6),
                    (json.dumps(good | {"answers": 5}).encode(), 6),
                    (json.dumps(good | {"more": 1}).encode(), 5),
                    *((json.dumps(good | {"answers": [entry, entry | wrong]}).encode(), 5) for wrong in (
                        {"asked": "soon"}, {"person": "1"}, {"person": True}, {"moment": "x"},
                        {"question": "why"}, {"said": ""}, {"said": 4}, {"extra": 1}, {})),
                    (json.dumps(good | {"answers": [entry, 7]}).encode(), 5)), 1):
                with self.subTest(text[:300]):
                    self.file.write_bytes(text)
                    page = self.page(where)  # it opens
                    self.assertTrue(page["fault"])
                    self.assertEqual(page["left"], left)
                    self.assertEqual(self.file.read_bytes(), text)  # looking changes nothing
                    self.ask(where, self.ids[1], "wrong")
                    kept = self.directory / f"w.asked.kept-{number}.json"
                    self.assertEqual(kept.read_bytes(), text)
                    page = self.page(where)
                    self.assertFalse(page["fault"])
                    self.assertEqual(page["left"], left - 1)

    def test_a_missing_file_is_no_fault(self):
        self.talk()
        self.assertFalse(self.page(self.moments()[0])["fault"])

    def test_if_the_answer_cannot_be_written_nothing_is_spent(self):
        self.talk()
        where, = self.moments()
        self.ask(where, self.ids[0], "wrong")
        before = self.file.read_bytes()
        with mock.patch("os.replace", side_effect=OSError("disk full")), \
                self.assertRaisesRegex(CommandError, "not used"):
            self.ask(where, self.ids[1], "wrong")
        self.assertEqual(self.file.read_bytes(), before)
        self.assertEqual([p.name for p in self.directory.glob("*.tmp")], [])

    def test_while_another_program_runs_the_world_nothing_is_spent(self):
        self.talk()
        where, = self.moments()
        owner = ownership.Ownership(self.saves.path("w"))
        self.addCleanup(owner.close)
        with owner.held(AssertionError()), self.assertRaisesRegex(CommandError, "running|progress"):
            self.ask(where, self.ids[0], "wrong")
        self.assertFalse(self.file.exists())
        self.ask(where, self.ids[0], "wrong")

    def test_a_copy_of_the_world_takes_the_answers_along(self):
        self.talk()
        where, = self.moments()
        self.ask(where, self.ids[0], "wrong")
        self.saves.copy("w", "copy")
        self.assertEqual(self.said("copy"), self.said())
        self.assertFalse(self.saves.asked("copy").fault)
        # The answer still belongs to the same moment. Only its address differs in the copy.
        conn = player.open_read(self.saves.path("copy"))
        view = player.PlayerView(conn)
        there = view.small_moments(self.ids[0], answered=self.saves.asked("copy").moments)[0]["ask"]
        self.assertNotEqual((there["person"], there["key"]), (where["person"], where["key"]))
        self.assertTrue(there["answered"])
        conn.close()
        self.saves.ask("copy", there["person"], there["key"], view.numbers.person(self.ids[1]),
                       "wrong", 2028)
        self.assertEqual(len(self.said()), 1)
        old = (self.directory / "copy.asked.json").read_bytes()
        self.saves.copy("w", "copy", overwrite=True)
        self.assertEqual(self.said("copy"), self.said())
        self.assertEqual((self.directory / "copy.asked.kept-1.json").read_bytes(), old)

    def test_broken_answers_spend_nothing_and_stop_nothing_else(self):
        self.talk()
        where, = self.moments()
        with mock.patch.object(answers, "FILE", self.directory / "gone.toml"):
            self.assertEqual(self.moments(), [where])
            with self.assertRaisesRegex(CommandError, "origin.world.answers"):
                self.ask(where, self.ids[0], "wrong")
        self.assertFalse(self.file.exists())


class TheWorldIsNeverChanged(StoreCase):
    """A world where many questions were asked is identical to one where none were."""

    def lived(self, name, ask, version="auto", steps=(6, 6), reopen=False):
        saves = Saves(self.directory / version)
        saves.new_world(name, seed=5)
        asked = 0
        with engine(version):
            for number, months in enumerate(steps):
                saves.advance(name, f"s{number}", saves.status(name)["revision"], months=months)
                if reopen:
                    saves = Saves(self.directory / version)
                if ask:
                    asked += self.ask_everyone(saves, name)
        store = self.track(open_save(saves.path(name)))
        return world_digest(store), asked

    @staticmethod
    def ask_everyone(saves, name):
        conn = player.open_read(saves.path(name))
        try:
            view = player.PlayerView(conn)
            year = calendar.to_date(view.now).year
            found = {(w["person"], w["key"]) for npc_id, in conn.execute(
                "SELECT DISTINCT npc_id FROM encounter_side ORDER BY 1 LIMIT 300").fetchall()
                for item in view.small_moments(npc_id) if (w := item.get("ask")) and w["open"]}
            wanted = [(*where, person["id"], question["id"]) for where in sorted(found)
                      for person in asking.page(view, *where, asking.NOTHING)["people"]
                      for question in person["questions"]][:40]
        finally:
            conn.close()
        with mock.patch.object(asking, "rules", lambda: dataclasses.replace(RULES, questions_a_year=99)):
            for one in wanted:
                saves.ask(name, *one, year)
        return len(saves.asked(name).answers)

    def test_stepped_skipped_reopened_and_in_both_versions(self):
        found = set()
        for version in ("python", "rust") if rust_built() else ("python",):
            digest, asked = self.lived("asked", True, version, reopen=True)
            self.assertGreater(asked, 40)
            found |= {digest, self.lived("silent", False, version)[0],
                      self.lived("skipped", True, version, steps=(12,))[0]}
        self.assertEqual(len(found), 1)

    def test_the_same_answers_ten_years_later_without_the_file(self):
        saves = Saves(self.directory)
        saves.new_world("home", seed=5)
        saves.advance("home", "go", 0, months=6)
        self.ask_everyone(saves, "home")
        before = saves.asked("home").answers
        (self.directory / "home.asked.json").unlink()
        saves.advance("home", "on", saves.status("home")["revision"], months=120)
        conn = player.open_read(saves.path("home"))
        self.addCleanup(conn.close)
        view = player.PlayerView(conn)
        pairs = {talk.key: (talk.person, talk.address) for entry in before
                 for talk in asking.talks(view, view.seen(entry["person"])).values()}
        with mock.patch.object(asking, "rules", lambda: dataclasses.replace(RULES, months=999)):
            self.assertEqual([entry["said"] for entry in before], [
                asking.reply(view, *pairs[entry["moment"]], view.numbers.person(entry["person"]),
                             entry["question"]) for entry in before])

    def test_asking_leaves_the_save_file_byte_for_byte(self):
        saves = Saves(self.directory)
        saves.new_world("home", seed=5)
        saves.advance("home", "go", 0, months=3)
        before = saves.path("home").read_bytes()
        self.assertGreater(self.ask_everyone(saves, "home"), 5)
        self.assertEqual(saves.path("home").read_bytes(), before)


class InTheBrowser(WebCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        saves = Saves(cls.template.name)
        saves.advance("home", "go", 0, months=11)

    def setUp(self):
        super().setUp()
        self.serve()
        conn = player.open_read(self.saves.path("home"))
        self.addCleanup(conn.close)
        view = player.PlayerView(conn)
        self.view = view
        for npc_id, in conn.execute(
                "SELECT s.npc_id FROM encounter e JOIN encounter_side s ON s.encounter_id = e.id"
                " JOIN moment_line l ON l.number = e.line WHERE l.code = 'plain.argue.answered'"
                " ORDER BY e.id, s.role"):
            for item in view.small_moments(npc_id):
                where = item.get("ask")
                if where and where["open"]:
                    page = asking.page(view, where["person"], where["key"], asking.NOTHING)
                    if [len(p["questions"]) for p in page["people"]] == [2, 2]:
                        self.where, self.people = where, [p["id"] for p in page["people"]]
                        self.path = f"/w/home/p/{where['person']}/moment/{where['key']}"
                        return
        self.fail("no argument to ask about")

    def press(self, who, question, path=None, **changed):
        block = next(b for b in re.findall(r"<form.*?</form>", self.get(path or self.path)[1], re.S)
                     if f'name="who" value="{who}"' in b)
        fields = dict(re.findall(r'type="hidden" name="(\w+)" value="([^"]*)"', block))
        return self.request("POST", "/w/home/ask", fields | {"question": question} | changed)

    def test_conversation_uses_both_residents_faces_before_and_after_asking(self):
        page = self.get(self.path)[1]
        self.assertIn('href="/conversation.css"', page)
        self.assertEqual(self.get("/conversation.css")[0], 200)
        portraits = re.findall(r'<span class="cameo".*?src="(data:image/png;base64,[^"]+)"', page)
        self.assertEqual(len(portraits), 2)
        for who in self.people:
            profile = self.get(f"/w/home/p/{who}")[1]
            self.assertNotIn('class="cameo"', profile)
            self.assertIn(re.search(r'<img class="face" src="([^"]+)"', profile)[1], portraits)
        self.press(self.people[0], "about")
        answered = self.get(self.path)[1]
        self.assertEqual(answered.count('class="cameo"'), 2)
        for portrait in portraits:
            self.assertIn(portrait, answered)

    def test_from_a_persons_page_to_an_answer_and_back(self):
        one, two = self.people
        for npc_id in self.people:
            self.assertIn(f'<a href="{self.path}">Ask about this</a>', self.get(f"/w/home/p/{npc_id}")[1])
        page = self.get(self.path)[1]
        self.assertIn("6 questions left in 2026", page)
        self.assertEqual(page.count("What was it about?"), 2)
        with always("tell"):
            status, _, headers = self.press(one, "wrong")
        self.assertEqual((status, headers["Location"]), (303, self.path))
        page = self.get(self.path)[1]
        self.assertIn("5 questions left in 2026", page)
        self.assertIn(" said: “", page)
        for npc_id in self.people:
            self.assertIn(f'<a href="{self.path}">What they said</a>', self.get(f"/w/home/p/{npc_id}")[1])

    def test_pressing_twice_or_reloading_spends_one_question(self):
        block = self.get(self.path)[1]
        with always("tell"):
            self.press(self.people[0], "wrong")
            fields = {"token": self.server.RequestHandlerClass.keywords["token"],
                      "person": self.where["person"], "moment": self.where["key"],
                      "who": self.people[0], "year": 2026, "question": "wrong"}
            for _ in range(2):
                self.assertEqual(self.request("POST", "/w/home/ask", fields)[0], 303)
        first = self.get(self.path)
        self.assertEqual(self.get(self.path), first)
        self.assertIn("5 questions left", first[1])
        self.assertNotEqual(block, first[1])

    def test_an_earlier_date_offers_no_question(self):
        date = calendar.to_date(self.view.now - DAY).isoformat()
        with always("tell"):
            self.press(self.people[0], "wrong")
        page = self.get(f"{self.path}?as_of={date}")[1]
        self.assertIn(" said: “", page)
        self.assertNotIn("<form", page)
        self.assertIn(f'<a href="{self.path}">Return to today</a>', page)
        self.assertIn(f"{self.path}?as_of={date}", self.get(f"/w/home/p/{self.people[0]}?as_of={date}")[1])

    def test_every_wrong_address_gives_the_same_page(self):
        conn = self.view.conn
        private, = conn.execute("SELECT s.npc_id FROM encounter e JOIN encounter_side s ON"
                                " s.encounter_id = e.id WHERE e.place IS NULL LIMIT 1").fetchone()
        key, person = self.where["key"], self.where["person"]
        other = max(self.people)
        wanted = self.request("GET", f"/w/home/p/{private}/moment/{'0' * 16}")
        self.assertEqual(wanted[0], 404)
        changed = key[:-1] + ("0" if key[-1] != "0" else "1")
        for path in (f"p/{person}/moment/{changed}", f"p/{other}/moment/{key}", f"p/999999/moment/{key}",
                     f"p/0{person}/moment/{key}", f"p/{person}/moment/{key.upper()}x",
                     f"p/{person}/moment/1", f"p/{person}/moment/", f"p/{person}/moment/{key}?as_of=2026-01-01"):
            with self.subTest(path):
                self.assertEqual(self.request("GET", f"/w/home/{path}")[:2], wanted[:2])
        fields = {"token": self.server.RequestHandlerClass.keywords["token"], "person": person,
                  "moment": key, "who": self.people[0], "year": 2026, "question": "wrong"}
        for wrong in ({"moment": changed}, {"person": other}, {"who": 999999}, {"question": "why"},
                      {"question": "accepted"}, {"question": ""}, {"moment": ""}):
            with self.subTest(wrong):
                self.assertEqual(self.request("POST", "/w/home/ask", fields | wrong)[:2], wanted[:2])
        self.assertFalse((self.directory / "home.asked.json").exists())

    def test_a_question_needs_this_page_and_this_browser(self):
        for wrong in ({"token": "x"},):
            self.assertEqual(self.press(self.people[0], "wrong", **wrong)[0], 403)
        self.assertEqual(self.press(self.people[0], "wrong", year="2025")[0], 400)
        self.assertFalse((self.directory / "home.asked.json").exists())

    def test_an_answer_is_on_no_other_page(self):
        paths = ["/", "/menu", "/worlds", "/w/home", "/w/home/people", "/w/home/people?q=wrong",
                 "/w/home/notices", *(f"/w/home/p/{i}" for i in (*self.people, *map(self.public, (1, 2, 3))))]
        self.saves.set_bookmark("home", self.view.numbers.whose(self.people[0]), True)

        def read():
            return {path: re.sub(r'name="(token|operation)" value="[^"]*"', "", self.get(path)[1])
                    .replace("What they said", "Ask about this") for path in paths}

        read()  # the first look at a world is remembered for Continue
        before = read()
        with always("tell"):
            self.press(self.people[0], "wrong")
        self.assertEqual(read(), before)
        said, = (entry["said"] for entry in self.saves.asked("home").answers)
        self.assertIn(pages.e(said), self.get(self.path)[1])

    def test_a_moment_page_has_no_code_and_no_internal_number(self):
        page = self.get(self.path)[1]
        main = page[page.index("<main"):page.index("</main>")]
        for word in ("plain", "argue", "encounter", "household", "neighbors", "resentment"):
            self.assertNotIn(word, main)
        names = {self.view._name(self.view.numbers.whose(i)) for i in self.people}
        self.assertEqual(set(re.findall(r">([A-Z][a-z]+ [A-Z][a-zA-Z'’-]+)</a>", main)) & names, names)

    def test_a_damaged_file_is_said_and_stops_no_page(self):
        (self.directory / "home.asked.json").write_bytes(b"\xff{")
        for path in ("/w/home", f"/w/home/p/{self.people[0]}", self.path):
            self.assertEqual(self.get(path)[0], 200)
        self.assertIn("could not be read", self.get(self.path)[1])
        self.assertEqual(self.press(self.people[0], "wrong")[0], 303)
        self.assertEqual((self.directory / "home.asked.kept-1.json").read_bytes(), b"\xff{")

    def test_when_none_are_left_the_page_says_so_and_has_no_button(self):
        with mock.patch.object(asking, "rules", lambda: dataclasses.replace(RULES, questions_a_year=1)), \
                always("tell"):
            self.assertIn("1 question left in 2026", self.get(self.path)[1])
            self.press(self.people[0], "wrong")
            page = self.get(self.path)[1]
        self.assertIn("No questions left in 2026", page)
        self.assertNotIn("<form", page)

    def test_the_overview_says_how(self):
        self.assertIn("Ask about this", self.get("/w/home")[1])


if __name__ == "__main__":
    import unittest

    unittest.main()
