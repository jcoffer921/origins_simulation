"""The words of small moments: the file that holds them, and when each may be used."""
import collections
import dataclasses
import itertools
import pathlib
import random
import tempfile
import unittest

from origin.engine.rng import draw_many
from origin.world import lines as words
from origin.world.lines import Lines, LinesError, Moment, Person, fill, fits, read

MAYA, ELI = Person(1, "Maya", "Reed", "f"), Person(2, "Eli", "Hart", "m")
KEPT = read()
DETAILS = {line.code: line for line in KEPT.lines if not line.plain}
PLACE = "outside Millbrook School 1"


def moment(act="apologize", answer="none", ages=(30, 40), ties=("others",), sector="Hospitality",
           inside=True, month=5, **other) -> Moment:
    return Moment(act, answer, ages, frozenset(ties), sector, inside, month, **other)


def read_aloud(text, a=MAYA, b=ELI, place=PLACE) -> str:
    return "".join(piece if isinstance(piece, str) else piece[1]
                   for piece in fill(text, a, b, place)[0])


class TheFile(unittest.TestCase):
    def test_part_one_has_the_264_approved_lines(self):
        for table, act in (("C", "PJHAX"), ("T", "HAX"), ("W", "HAX"), ("N", "HAX"), ("F", "HAX")):
            for letter in act:
                numbers = [code for code in DETAILS if code[:2] == table + letter]
                self.assertGreaterEqual(len(numbers), 14 if table == "N" else 15)
        self.assertGreaterEqual(len(DETAILS), 264)

    def test_held_and_unused_lines_are_not_in_it(self):
        for code in ("NH08", "NA08", "NX08", "TP01", "WJ03", "NP15", "FP02", "FJ15"):
            self.assertNotIn(code, DETAILS)

    def test_every_act_that_others_can_see_has_plain_wording(self):
        for act, answers in words.OUTCOMES.items():
            for answer in answers:
                self.assertIn("{place}", KEPT.plain(act, answer).text)

    def test_every_line_reads_without_a_marker_left_in_it(self):
        for line in KEPT.lines:
            for a, b in ((MAYA, ELI), (ELI, MAYA), (Person(3, "Sky", "Bell", "x"), MAYA)):
                self.assertNotRegex(read_aloud(line.text, a, b), r"[{}]|  ")


class Checking(unittest.TestCase):
    def file(self, change) -> pathlib.Path:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = pathlib.Path(folder.name) / "lines.toml"
        path.write_text(change(words.FILE.read_text("utf-8")), "utf-8")
        return path

    def added(self, code="CP90", **entries):
        given = {"text": "{A} waved a flag at {B}.", "ages": "6-12", "place": "Outside school"}
        given = {key: value for key, value in (given | entries).items() if value is not None}
        texts = {True: "true", False: "false"}
        block = "".join(f"{key} = {texts[value] if isinstance(value, bool) else repr(value)}\n"
                        for key, value in given.items())
        return self.file(lambda text: f"{text}\n[lines.{code}]\n{block}")

    def refused(self, path, *said):
        with self.assertRaises(LinesError) as caught:
            read(path)
        for text in said:
            self.assertIn(text, str(caught.exception))

    def test_a_new_line_waits_for_jay_until_it_says_approved(self):
        found = read(self.added())
        self.assertEqual([line.code for line in found.waiting], ["CP90"])
        self.assertNotIn("CP90", [line.code for line in found.lines])
        found = read(self.added(approved=True))
        self.assertEqual(found.waiting, ())
        self.assertIn("CP90", [line.code for line in found.lines])

    def test_a_table_may_hold_any_number_of_lines(self):
        block = "".join(f"\n[lines.CP{n}]\ntext = '{{A}} counted to {n} with {{B}}.'\nages = '6-12'\n"
                        "place = 'Kitchen'\napproved = true\n" for n in range(200, 324))
        found = read(self.file(lambda text: text + block))
        self.assertEqual(len(found.lines), len(KEPT.lines) + 124)

    def test_a_fault_is_named_with_its_line(self):
        for entries, said in (
                ({"code": "CP1"}, "an ID is"), ({"code": "ZP16"}, "an ID is"),
                ({"code": "FZ16"}, "an ID is"),
                ({"code": "NH08"}, "left out"),
                ({"code": "TP01", "ages": "13-17"}, "only children"),
                ({"text": "{A} waved."}, "does not name {B}"),
                ({"text": "{A} waved at {B}"}, "full stop"),
                ({"text": "{A} waved at {B} {place}."}, "adds {place} itself"),
                ({"text": "{A} waved at {B} with {A.hers}."}, "marker"),
                ({"text": "{A} said “Hi to {B}."}, "pairs"),
                ({"text": '{A} said "Hi" to {B}.'}, "curly"),
                ({"text": DETAILS["CP01"].text}, "same words twice"),
                ({"text": None}, "no text"), ({"place": "Moon"}, "Moon"), ({"ages": "old"}, "old"),
                ({"ages": "3-5"}, "3-5"), ({"season": "Monsoon"}, "Monsoon"),
                ({"who": ["neighbors"]}, "who must be"), ({"color": "red"}, "unknown entry"),
                ({"mishap": True}, "only an apology"), ({"approved": "yes"}, "wrong kind"),
                ({"answer": "none"}, "cannot be shown"),
                ({"code": "FS90"}, "only brothers and sisters"),
                ({"code": "FS90", "who": ["family"], "place": "Kitchen"}, "Outside school"),
                ({"code": "FS90", "who": ["family"], "ages": "18+"}, "pupils"),
                ({"code": "FS90", "who": ["family"], "answer": "refused"}, "cannot be shown"),
                ({"code": "FR90"}, "only brothers and sisters"),
                ({"code": "FR90", "who": ["family"], "ages": "13-17"}, "only children"),
                ({"code": "FR90", "who": ["family"], "answer": "refused"}, "cannot be shown"),
                ({"code": "CJ90", "answer": "none", "after": "CP16"}, "turned down"),
                ({"code": "CH19", "answer": "none"}, "cannot be shown"),
                ({"code": "CA20", "answer": "refused"}, "cannot be shown"), ({"code": "CJ16"}, "which answer"),
                ({"swapped": True}, "swapped"), ({"subject": "a game"}, "only an argument"),
                ({"code": "CA20", "subject": "money"}, "money"),
                ({"code": "CA20", "subject": "chores"}, "chores"),
                ({"code": "CX16", "subject": "a game", "mishap": True}, "mishap"), ({"after": "CP01"}, "only an apology"),
                ({"code": "CX16", "after": "CA99"}, "CA99"),
                ({"code": "CX16", "after": "CP01"}, "CP01")):
            with self.subTest(entries):
                self.refused(self.added(**entries), entries.get("code", "CP90"), said)

    def test_a_line_cannot_lean_on_one_that_waits(self):
        path = self.file(lambda text: text.replace(
            "“You carried one.”\"\nages = \"18+\"\nplace = \"Outside shop\"\nwho = [\"family\", "
            "\"others\"]\nsubject = \"how to do a job\"\napproved = true", "“You carried one.”\"\nages = \"18+\"\nplace = "
            "\"Outside shop\""))
        self.refused(path, "FX03", "waiting for Jay")

    def test_missing_plain_wording_and_broken_files_are_refused(self):
        self.refused(self.file(lambda text: text.replace("refused = \"{A} offered", "x = \"{A} offered")),
                     "plain.help", "no wording for 'refused'")
        self.refused(self.file(lambda text: text + "\n[lines.CP01]\n"), "cannot be read")


class Reading(unittest.TestCase):
    def test_full_name_first_then_first_name_and_the_right_pronoun(self):
        self.assertEqual(read_aloud(DETAILS["CP01"].text),
                         "Maya Reed bounced a red ball to Eli Hart. He bounced it back.")
        self.assertEqual(read_aloud(DETAILS["CP01"].text, ELI, MAYA),
                         "Eli Hart bounced a red ball to Maya Reed. She bounced it back.")
        self.assertEqual(read_aloud(DETAILS["CP11"].text), "Maya Reed traced a circle in the air. "
                         "Eli Hart copied it, then drew a square for Maya.")
        other = Person(3, "Sky", "Bell")
        self.assertIn("They bounced", read_aloud(DETAILS["CP01"].text, MAYA, other))

    def test_only_first_names_are_spoken_and_the_page_is_told_who_is_missing(self):
        pieces, missing = fill(DETAILS["FX03"].text, MAYA, ELI, PLACE)
        self.assertEqual(missing, [ELI])
        self.assertTrue(pieces[-1].endswith("“Sorry I got the count wrong, Eli.”"))
        self.assertEqual(fill(DETAILS["CP01"].text, MAYA, ELI, PLACE)[1], [])

    def test_two_people_with_one_first_name_keep_their_full_names(self):
        twin = Person(3, "Maya", "Cole", "f")
        self.assertEqual(read_aloud(DETAILS["CP11"].text, MAYA, twin),
                         "Maya Reed traced a circle in the air. Maya Cole copied it, then drew a "
                         "square for Maya Reed.")

    def test_everyone_named_only_in_speech_is_reported(self):
        for line in DETAILS.values():
            pieces, missing = fill(line.text, MAYA, ELI, PLACE)
            named = {piece[0] for piece in pieces if not isinstance(piece, str)}
            self.assertEqual(named | set(missing), {MAYA, ELI}, line.code)


class Choosing(unittest.TestCase):
    def codes(self, *arguments, **options):
        return {line.code for line in KEPT.fitting(moment(*arguments, **options))}

    def drawn(self, what: Moment, times=600) -> collections.Counter:
        return collections.Counter(KEPT.choose(what, *draw_many(1, n, "line", 0, 2)).code
                                   for n in range(times))

    def test_a_line_shows_the_answer_that_was_given(self):
        ball = dict(ages=(8, 9), ties=["schoolmates"], sector="Education", inside=False)
        for answer in ("accepted", "refused", "none"):
            found = self.codes("join", answer, **ball)
            self.assertEqual("CJ01" in found, answer == "accepted")
            self.assertEqual("CJ03" in found, answer == "refused")
            self.assertEqual("CJ12" in found, answer == "none")
        self.assertEqual(self.codes("help", "refused", **ball), {"CH16", "CH17"})
        self.assertEqual(self.codes("argue", "none", **ball), {"CA16"})

    def test_chalk_is_not_for_winter_and_seven_is_not_for_nine(self):
        ball = dict(ages=(8, 8), ties=["family"], sector="Education", inside=False)
        self.assertIn("FP01", self.codes("play", "accepted", month=5, **ball))
        self.assertNotIn("FP01", self.codes("play", "accepted", month=1, **ball))
        self.assertIn("CH07", self.codes("help", "accepted", **ball))
        self.assertNotIn("CH07", self.codes("help", "accepted", **ball | {"ages": (8, 9)}))

    def test_the_count_is_apologized_for_only_after_that_argument(self):
        shop = dict(sector="Business", inside=False, ties=["family"])
        self.assertNotIn("FX03", self.codes(**shop))  # nothing public came before
        self.assertNotIn("FX03", self.codes(**shop, about=("FA02", True)))  # another argument
        self.assertNotIn("FX03", self.codes(**shop, about=("FA03", False)))  # Eli, not Dana
        after = moment(**shop, about=("FA03", True))
        self.assertIn("FX03", {line.code for line in KEPT.fitting(after)})
        # The line of its own argument is preferred, and a third are still plain.
        found = self.drawn(after)
        self.assertEqual(set(found), {"FX03", "plain.apologize.none"})
        self.assertAlmostEqual(found["plain.apologize.none"] / 600, 1 / 3, delta=0.06)

    def test_the_other_side_may_say_sorry_only_in_its_own_line(self):
        school = dict(ages=(8, 9), ties=["schoolmates"], sector="Education", inside=False)
        self.assertIn("CX02", self.codes(**school, about=("CA02", False)))
        self.assertNotIn("CX02", self.codes(**school, about=("CA02", True)))

    def test_a_mishap_line_needs_a_mishap_and_a_mishap_may_get_any_true_line(self):
        self.assertNotIn("WX06", self.codes(ties=["coworkers"]))
        with_one = self.drawn(moment(ties=["coworkers"], mishap=True))
        self.assertEqual(set(with_one), {"WX06", "plain.apologize.none"})
        found = set(self.drawn(moment(ties=["others"], mishap=True, sector="Business")))
        self.assertLessEqual({"NX10", "NX01", "plain.apologize.none"}, found)

    def test_declined_help_and_one_raised_voice_have_lines_of_their_own(self):
        for act, shown, usual in (("help", "refused", "accepted"), ("argue", "none", "answered")):
            mine = {code for code, line in DETAILS.items() if (line.act, line.answer) == (act, shown)}
            self.assertEqual(len(mine), 24 if act == "help" else 19)
            for answer in (shown, usual):
                found = set(self.drawn(moment(act, answer, ties=["others"])))
                self.assertTrue(found and all((code in mine) == (answer == shown)
                                              for code in found), found)

    def test_a_declined_game_standing_up_and_a_race_have_lines_of_their_own(self):
        mine = lambda act, answer: {  # noqa: E731
            code for code, line in DETAILS.items() if (line.act, line.answer) == (act, answer)}
        self.assertEqual(mine("play", "refused"), {f"CP{n}" for n in range(16, 25)} | {
            f"FP{n}" for n in range(16, 19)})
        self.assertEqual(mine("protect", "none"), {f"FS0{n}" for n in range(1, 9)})
        self.assertEqual(mine("compete", "accepted"), {f"FR0{n}" for n in range(1, 5)})
        school = dict(sector="Education", inside=False)
        for answer in ("accepted", "refused"):
            found = self.codes("play", answer, ages=(8, 9), ties=["others"], **school)
            self.assertTrue(found and all((code in mine("play", "refused")) == (answer == "refused")
                                          for code in found), found)
        family = dict(ties=["family", "schoolmates"], **school)
        self.assertEqual(self.codes("protect", ages=(15, 9), **family), mine("protect", "none"))
        self.assertEqual(self.codes("protect", ages=(18, 16), **family), set())
        self.assertEqual(self.codes("compete", "accepted", ages=(8, 9), **family), {"FR01"})
        self.assertEqual(self.codes("compete", "accepted", ages=(14, 9), **family), {"FR02"})

    def test_lines_that_were_not_approved_are_not_in_the_file(self):
        every = {line.code for line in (*KEPT.lines, *KEPT.waiting)}
        self.assertFalse(every & {"NH28", "NA26", "WA20"})
        self.assertLessEqual({"NA23", "NA27", "NA28", "NA41", "WA19", "WA22", "CA17", "CA19", "TA17",
                              "TA18", "FA16", "FA17"}, set(DETAILS))

    def test_an_argument_has_words_for_its_own_subject_only(self):
        found = collections.Counter(line.subject for line in DETAILS.values() if line.act == "argue")
        # The 12 for one raised voice say nothing about what it is about.
        self.assertEqual(found, {"a game": 34, "whose turn": 26, "how to do a job": 22,
                                 "noise or space": 20, "": 12})
        for subject in words.SUBJECTS[1:]:
            for answer in ("answered", "none"):
                for code in self.codes("argue", answer, subject=subject, sector="Business"):
                    self.assertIn(DETAILS[code].subject, ("", subject))
        self.assertIn("NA36", self.codes("argue", "answered", subject="how to do a job",
                                         sector="Business"))
        self.assertEqual(self.codes("argue", "answered", subject="chores", sector="Business"), set())

    def test_an_apology_never_has_the_words_for_another_subject(self):
        shop = dict(sector="Business", ties=["others"])
        about = lambda subject: self.codes(**shop, subject=subject, about=("NA28", True))
        self.assertIn("NX01", about("noise or space"))
        self.assertNotIn("NX01", about("a game"))
        # Of a quarrel that others never saw, the words may show nothing.
        self.assertNotIn("NX01", self.codes(**shop))
        self.assertIn("NX01", self.codes(**shop, mishap=True))  # a mishap has no subject

    def test_every_subject_has_words_wherever_it_can_be_seen(self):
        self.assertEqual({line.subject for line in DETAILS.values()} - {""},
                         set(words.SUBJECTS[1:]) - words.PRIVATE)

    def test_only_apologies_are_plain_by_choice(self):
        for act, answer in (("help", "accepted"), ("argue", "answered")):
            found = self.drawn(moment(act, answer, subject="whose turn"))
            self.assertFalse([code for code in found if code.startswith("plain")], act)

    def test_plain_when_nothing_fits(self):
        found = self.drawn(moment("help", "accepted", ages=(8, 40), ties=["family"]))
        self.assertEqual(set(found), {"plain.help.accepted"})

    def test_classmates_on_either_side_of_a_birthday(self):
        school = dict(sector="Education", inside=False)
        found = self.codes("help", "accepted", ages=(12, 13), ties=["schoolmates"], **school)
        self.assertEqual({code[0] for code in found}, {"C", "T"})
        self.assertEqual(self.codes("help", "accepted", ages=(12, 13), ties=["others"], **school), set())
        found = self.codes("help", "accepted", ages=(18, 17), ties=["schoolmates"], **school)
        self.assertEqual({code[0] for code in found}, {"T"})
        # An adult and a pupil who are not classmates never get a line for teens.
        self.assertEqual(self.codes("help", "accepted", ages=(17, 18), ties=["family"], **school), set())

    def test_every_line_can_appear_and_never_when_a_condition_is_untrue(self):
        """Every line, drawn 1,000 times: half where it is true, half with one thing changed."""
        chance = random.Random(5)
        for line in DETAILS.values():
            true = self.made_for(line)
            self.assertTrue(fits(line, true), line.code)
            only = Lines((*(one for one in KEPT.lines if one.plain), line))
            seen = {only.choose(true, chance.random(), chance.random()).code for _ in range(500)}
            self.assertIn(line.code, seen)
            untrue = self.untrue(line, true)
            self.assertGreaterEqual(len(untrue), 3)
            for wrong in itertools.islice(itertools.cycle(untrue), 500):
                self.assertNotEqual(only.choose(wrong, chance.random(), chance.random()).code,
                                    line.code, wrong)

    @staticmethod
    def made_for(line) -> Moment:
        sector, inside = words.PLACES[line.place]
        month = words.SEASONS[line.season][0] if line.season else 6
        given = dict(sector=sector or "Business", inside=inside, month=month, mishap=line.mishap,
                     subject=line.subject or "a game")
        if line.after and line.act == "apologize":
            code = "FA03" if line.after == words.ANY_ARGUMENT else line.after
            given["about"] = (code, not line.swapped)
        if line.act == "join" and line.after:
            given["before"] = frozenset({line.after})
        return moment(line.act, line.answer, (line.ages[0][0], line.ages[-1][0]), line.who, **given)

    @staticmethod
    def untrue(line, true) -> list[Moment]:
        def change(**what) -> Moment:
            return dataclasses.replace(true, **what)

        found = [change(ages=(4, 4)), change(inside=not true.inside), change(ties=frozenset()),
                 change(act="help" if line.act != "help" else "argue"),
                 change(answer="refused" if line.answer != "refused" else "accepted")]
        if words.PLACES[line.place][0]:
            found.append(change(sector="Agriculture"))
        if line.season:
            found.append(change(month=next(m for m in range(1, 13)
                                           if m not in words.SEASONS[line.season])))
        if line.mishap:
            found.append(change(mishap=False))
        if line.subject:
            found += [change(subject=other) for other in words.SUBJECTS if other != line.subject]
        if line.act == "apologize" and line.after:
            found.append(change(about=None))
            if line.after != words.ANY_ARGUMENT:
                found += [change(about=(line.after, line.swapped)), change(about=("WA15", True)),
                          change(about=("WA15", False))]
        if line.act == "join" and line.after:
            found.append(change(before=frozenset({"CP01"})))
        return [one for one in found if one.answer in words.OUTCOMES[one.act]]
