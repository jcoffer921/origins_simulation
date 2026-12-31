"""The third handwritten case (tools/heron_case.py). SPOILS IT: play first.

It is one example, kept outside the game. These tests hold what Jay asked of it."""
import collections
import http.client
import importlib.util
import itertools
import json
import pathlib
import random
import re
import tempfile
import threading
import time
import unittest
import unittest.mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("heron_case", ROOT / "tools" / "heron_case.py")
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)

CASE = tool.read()
NOTES = [x["id"] for x in CASE["thing"] + CASE["question"] + CASE["reply"]]
SAID = CASE["question"] + CASE["reply"]
THINGS = {t["id"]: t for t in CASE["thing"]}
# By the photo: the vase stood in its case while she says that it was taped up in front of her.
PHOTO = [["look", "photo"], ["ask", "i1"], ["compare", "photo", "i1"], ["ask", "e10"], ["compare", "photo", "e10"],
         ["ask", "e11"], ["look", "glove"], ["look", "plant"], ["look", "plant"]]
# By the rain: a dry rug, and who saw her instead.
RAIN = [["ask", "e2"], ["look", "rug"], ["compare", "rug", "e2"], ["ask", "e5"], ["ask", "i4"], ["ask", "n7"],
        ["look", "pot"], ["ask", "n8"], ["look", "plant"], ["look", "plant"]]


def accuse(game, who, shown) -> "tool.Evening":
    """Fill in the theory, say it, hear the answer and hold to it."""
    for what in (["theory", who, list(shown)], ["say"], ["accuse"]):
        game.do(*what)
    return game


def played(*parts) -> "tool.Evening":
    return tool.Evening(CASE, [what for part in parts for what in part])


class TheText(unittest.TestCase):
    def test_what_was_asked_for(self):
        self.assertEqual(len(CASE["people"]), 4)
        self.assertEqual(CASE["people"]["imani"]["name"], "Imani Brooks")
        said = {x["id"]: x.get("text") or x["answer"] for x in CASE["thing"] + SAID}
        self.assertEqual(said["i1"], "I packed the heron vase at six. It stayed in the box.")
        self.assertEqual(said["photo"], "The heron vase in its display case. The print is marked 6:18 PM.")
        self.assertEqual(played([["look", "photo"], ["ask", "i1"]]).do("compare", "i1", "photo")["found"], True)
        clues = {note for clue in CASE["clue"] for note in clue["notes"]}
        matters = {t.get("after", t["id"]) for t in CASE["thing"] if t["id"] in clues}
        self.assertGreaterEqual(len(matters), 4)
        self.assertGreaterEqual(len([t for t in CASE["thing"] if "at" in t]) - len(matters), 6)

    def test_the_file_holds_together(self):
        self.assertEqual(len(NOTES), len(set(NOTES)))
        conflicts = {c["id"] for c in CASE["conflict"]}
        for q in CASE["question"]:
            for need in q.get("needs", ()):
                self.assertIn(need.lstrip("!"), conflicts if need[0] == "!" else NOTES)
        for c in CASE["conflict"]:
            self.assertLessEqual({*c["a"], *c["b"]}, set(NOTES))
            self.assertTrue(any("!" + c["id"] in q.get("needs", ()) for q in CASE["question"]), c["id"])
        pairs = collections.Counter(frozenset(p) for c in CASE["conflict"] for p in itertools.product(c["a"], c["b"]))
        self.assertEqual(max(pairs.values()), 1)
        for clue in CASE["clue"]:
            self.assertLessEqual(set(clue["notes"]), set(NOTES))
        for reply in CASE["reply"]:
            self.assertLessEqual({*reply.get("when", ()), *reply.get("unless", ())}, set(NOTES))
        for one in CASE["break"]:
            self.assertLessEqual(set(one.get("when", ())), set(NOTES))
        for who in CASE["people"]:  # the last answer, and the last word on a wrong theory, fit everything
            self.assertNotIn("when", [r for r in CASE["reply"] if r["who"] == who][-1])
            self.assertTrue(who == CASE["thief"] or "when" not in [b for b in CASE["break"] if b["who"] == who][-1])
        self.assertEqual(set(CASE["hurt"]) | {CASE["thief"]}, set(CASE["people"]))
        self.assertIn(CASE["timetable"], NOTES)

    def test_answers_are_short_and_american(self):
        text = (tool.HERE / "case.toml").read_text(encoding="utf-8").lower()
        # The portrait renderer calls its numeric hair field "grey".
        text = re.sub(r"\bgrey(?=\s*=\s*\d)", "", text)
        for word in ("till roll", "cupboard", "colour", "grey", "favourite", "neighbour", "whilst", "shop", "queue",
                     "autumn", "film star", "torch", "centre"):
            self.assertNotRegex(text, rf"\b{word}\b")
        for q in SAID:
            self.assertLessEqual(len(q["answer"].split()), 45, q["id"])
        for q in CASE["question"]:
            self.assertLessEqual(len(q["ask"]), 42, q["id"])  # one line on its button

    def test_nobody_sounds_guiltier(self):
        for lines in (CASE["question"], CASE["reply"]):
            said = {who: [q["answer"] for q in lines if q["who"] == who] for who in CASE["people"]}
            length = {who: sum(len(a.split()) for a in some) / len(some) for who, some in said.items()}
            others = [length[who] for who in length if who != CASE["thief"]]
            self.assertTrue(min(others) - 5 <= length[CASE["thief"]] <= max(others) + 5, length)
            self.assertNotIn("!", "".join(said[CASE["thief"]]))
        for reply in CASE["reply"]:  # everybody names something that can be checked
            self.assertTrue(set(reply["check"]) <= set(NOTES) and reply["check"], reply["id"])

    def test_people_send_you_to_everything(self):
        """Every thing is spoken of in an answer that needs nothing first."""
        sent = {thing for q in CASE["question"] if not q.get("needs") for thing in q.get("sends", ())}
        self.assertEqual(sent, {t["id"] for t in CASE["thing"] if "at" in t})
        for who in CASE["people"]:
            self.assertGreaterEqual(len({s for q in CASE["question"] if q["who"] == who for s in q.get("sends", ())}), 3)

    def test_a_closer_look_does_not_mark_what_matters(self):
        clues = {note for clue in CASE["clue"] for note in clue["notes"]}
        closer = [t for t in CASE["thing"] if "after" in t]
        idle = [t for t in closer if not {t["id"], t["after"]} & clues]
        self.assertGreaterEqual(len(idle), 4)


class TheRoom(unittest.TestCase):
    """The same sums as in play.js: a foot is 30 by 12, and the way is looked for in squares of 16."""

    @staticmethod
    def free(x, y, solid):
        inside = [(a, b) for a in (x - 15, x + 14) for b in (y - 12, y - 1)]
        within = lambda p, r: r[0] <= p[0] < r[0] + r[2] and r[1] <= p[1] < r[1] + r[3]  # noqa: E731
        if any(within(p, r) for p in inside for r in solid):
            return False
        # Solid things can be narrower than a foot
        if any(r[0] < x + 15 and x - 15 < r[0] + r[2] and r[1] < y and y - 12 < r[1] + r[3] for r in solid):
            return False
        return all(any(within(p, r) for r in CASE["floor"]["walk"]) for p in inside)

    def reached(self, solid):
        squares = {(i, j) for i in range(1672 // 16) for j in range(941 // 16)
                   if self.free(i * 16 + 8, j * 16 + 14, solid)}
        x, y = CASE["floor"]["start"]
        edge, seen = [(x // 16, (y - 6) // 16)], set()
        self.assertIn(edge[0], squares)
        while edge:
            at = edge.pop()
            if at in squares and at not in seen:
                seen.add(at)
                edge += [(at[0] + 1, at[1]), (at[0] - 1, at[1]), (at[0], at[1] + 1), (at[0], at[1] - 1)]
        return seen, squares

    def test_everything_can_be_walked_to(self):
        people = [p["solid"] for p in CASE["people"].values()]
        for solid in (CASE["floor"]["solid"] + people, CASE["floor"]["solid"]):
            seen, squares = self.reached(solid)
            self.assertEqual(seen, squares)  # no pocket to be stuck in
        seen, _ = self.reached(CASE["floor"]["solid"] + people)
        for one in [t for t in CASE["thing"] if "at" in t] + list(CASE["people"].values()):
            x, y = one["by"][0]
            self.assertTrue(any(abs(i * 16 + 8 - x) <= 24 and abs(j * 16 + 14 - y) <= 24 for i, j in seen), one["name"])

    def test_two_things_never_share_a_place(self):
        spots = [(o["name"], *spot) for o in [t for t in CASE["thing"] if "at" in t] + list(CASE["people"].values())
                 for spot in o["by"]]
        for one, other in itertools.combinations(spots, 2):
            if one[0] != other[0]:
                self.assertGreater(abs(one[1] - other[1]) + abs(one[2] - other[2]), 30, (one, other))

    def test_a_missing_picture_is_no_trouble(self):
        self.assertIn("onerror", (tool.HERE / "play.js").read_text("utf-8"))


class Playing(unittest.TestCase):
    def test_two_routes_reach_the_best_ending(self):
        for route, shown in ((PHOTO, ["photo", "e10", "glove"]), (RAIN, ["rug", "e2", "glove"]), (RAIN, ["i4", "e2", "crack"])):
            game = played(route, [["look", "glove"]] if route is RAIN and "glove" in shown else [])
            self.assertGreaterEqual(CASE["ends"] - game.minute, 35)  # room for mistakes
            self.assertEqual(accuse(game, CASE["thief"], shown).ending, "home")
            self.assertLessEqual(game.minute, CASE["ends"])
        self.assertLessEqual({tuple(x) for x in PHOTO} & {tuple(x) for x in RAIN}, {("look", "plant")})

    @staticmethod
    def ends(route, who, shown):
        return accuse(played(route), who, shown)

    def test_every_ending(self):
        self.assertEqual(self.ends(PHOTO[:7], CASE["thief"], ["photo", "e10", "glove"]).ending, "found")
        self.assertEqual(self.ends(PHOTO, CASE["thief"], ["crack", "photo"]).ending, "weak")
        self.assertEqual(self.ends(PHOTO, CASE["thief"], []).ending, "weak")
        self.assertEqual(self.ends(PHOTO, "imani", ["photo", "i1"]).ending, "wrong")
        game = played(PHOTO)
        game.do("let go")
        self.assertEqual(game.ending, "nobody")
        for ending in CASE["end"]:
            for route in (PHOTO, PHOTO[:3]):
                game = played(route)
                game.ending, game.theory = ending, ["theo", []]
                end = game.view()["ending"]
                self.assertTrue(end["happened"] and len(end["clues"]) == len(CASE["clue"]))
                self.assertNotIn("{", json.dumps(end["text"]))
                lost = CASE["vase"]["lost"] in end["text"]
                self.assertEqual(lost, route is not PHOTO and not CASE["end"][ending]["won"])

    def test_one_kind_of_evidence_is_not_enough(self):
        everything = tool.Evening(CASE)
        everything.notes, everything.found = list(NOTES), [c["id"] for c in CASE["conflict"]]
        for shown in ({"rug", "e2", "glove"}, {"photo", "e10", "glove"}, {"news", "photo", "glove"}, {"n7", "e4", "slip"},
                      {"photo", "e10", "e12"}, {"news", "e3", "e5"}, {"n7", "e2", "crack"}):
            self.assertTrue(tool.Evening(CASE).proves(shown), shown)  # sound without having compared
        for shown in ({"glove"}, {"glove", "hook", "t5"}, {"rug", "e2"}, {"news", "photo", "e3"}, {"photo", "photo2", "i1"},
                      {"crack", "dent", "letter"}, {"i4", "n7", "e2"}, {"t3", "slip", "card"}, {"crack", "photo", "i8"}):
            self.assertFalse(everything.proves(shown), shown)

    def test_nobody_leaves_unannounced(self):
        """When somebody goes home is shown only after it was learned, and it is true."""
        game = tool.Evening(CASE)
        self.assertFalse(any("until" in p for p in game.view()["people"]))
        game.do("look", CASE["timetable"])
        self.assertEqual({p["id"]: p["until"] for p in game.view()["people"]},
                         {who: tool.clock(p["leaves"]) for who, p in CASE["people"].items()})
        for who, person in CASE["people"].items():
            self.assertIn(f"{who.capitalize()} {tool.clock(person['leaves'])[:-3]}", THINGS[CASE["timetable"]]["text"])

    def test_time_passes_and_people_leave(self):
        game = played(PHOTO, [["look", i] for i in ("mugs", "scale", "raw")])
        self.assertTrue(1160 <= game.minute < 1175, tool.clock(game.minute))
        self.assertFalse(game.here("nora"))
        with self.assertRaises(tool.NotPossible):
            game.do("ask", "n1")
        self.assertTrue(game.here("edith"))

    def test_there_is_not_enough_time_for_everything(self):
        need = sum(CASE["minutes"]["look"] for _ in CASE["thing"]) + CASE["minutes"]["ask"] * len(CASE["question"])
        self.assertGreater(need, 1.4 * (CASE["ends"] - CASE["starts"]))

    def test_at_eight_only_the_last_word_is_left(self):
        game = tool.Evening(CASE)
        while game.minute < CASE["ends"]:
            moves = game.moves()
            game.do(*(moves[0] if moves else ("compare", *game.notes[:2])))
        for what in (["look", "mat"], ["ask", "e1"], ["compare", *game.notes[:2]], ["accuse"]):
            with self.assertRaises(tool.NotPossible):
                game.do(*what)
        self.assertTrue(all(p["here"] == (p["id"] == "edith") for p in game.view()["people"]))
        game.do("theory", "nora", [])
        game.do("say")  # one answer, even now, and no way back to the room
        self.assertIn("rain", game.view()["facing"]["called"])
        with self.assertRaises(tool.NotPossible):
            game.do("step back")
        game.do("accuse")
        with self.assertRaises(tool.NotPossible):
            game.do("let go")

    def test_a_theory_can_be_tested_first(self):
        game = played(PHOTO[:3])
        game.do("theory", "imani", ["photo"])
        with self.assertRaises(tool.NotPossible):
            game.do("accuse")  # nobody is accused before they have answered
        minute = game.minute
        game.do("say")
        facing = game.view()["facing"]
        self.assertEqual((facing["who"], game.minute), ("imani", minute))
        self.assertEqual(facing["text"], next(r["answer"] for r in CASE["reply"] if r["who"] == "imani"))
        for what in (["look", "rug"], ["ask", "i2"], ["say"], ["theory", "theo", []], ["let go"],
                     ["compare", "photo", "i1"]):
            with self.assertRaises(tool.NotPossible):
                game.do(*what)
        game.do("step back")
        self.assertEqual(game.minute, minute + CASE["minutes"]["step"])
        self.assertIsNone(game.view()["facing"])
        self.assertEqual(game.view()["theory"], {"who": "imani", "notes": ["photo"]})
        said = game.do("ask", "i2")["note"]  # they still answer, but more coolly
        self.assertIn(game.note(said)["tone"], CASE["people"]["imani"]["cool"])
        self.assertIsNone(game.note("i1").get("tone"))
        self.assertIsNone(game.note(game.do("ask", "n1")["note"]).get("tone"))

    def test_nothing_tells_who_did_it(self):
        """The same fields and the same choices, whoever is spoken to and whatever is shown."""
        seen = set()
        for who in CASE["people"]:
            game = played(PHOTO)
            game.do("theory", who, ["photo"])
            seen.add((json.dumps(sorted(game.do("say"))), json.dumps(sorted(game.view()["facing"]))))
            self.assertNotIn("ending", game.view())
            game.do("step back")
            self.assertEqual(len(CASE["people"][who]["cool"]), 3)
        self.assertEqual(len(seen), 1)

    def test_everybody_can_be_asked_again_and_again(self):
        game = tool.Evening(CASE | {"ends": 9999})
        for who in CASE["people"]:
            heard = []
            for _ in range(6):
                game.do("theory", who, [])
                game.do("say")
                heard.append(game.view()["facing"]["text"])
                game.do("step back")
            self.assertEqual(heard[1:], [CASE["again"][who]] * 5)
            self.assertNotEqual(heard[0], heard[1])

    def test_every_answer_can_be_heard(self):
        for reply in CASE["reply"]:
            game = tool.Evening(CASE)
            earlier = [r for r in CASE["reply"][:CASE["reply"].index(reply)] if r["who"] == reply["who"]]
            shown = [n for n in reply.get("when", ()) if not any(n in e.get("when", ()) for e in earlier)][:1]
            self.assertTrue(shown or "when" not in reply, reply["id"])
            game.notes = list(shown)
            game.do("theory", reply["who"], shown)
            self.assertEqual(game.do("say")["note"], reply["id"])

    def test_the_ending_says_where_it_broke_or_held(self):
        def point(who, shown):
            game = tool.Evening(CASE)
            game.notes, game.found = [n for n in NOTES if n not in missing], []
            view = accuse(game, who, shown).view()["ending"]
            self.assertLessEqual(len(re.findall(r"[.?!](?:\s|$)", view["point"])), 2, view["point"])
            return view["point"], view["won"]
        missing: set = set()
        for who in ("imani", "theo", "nora"):
            for shown in ([], ["photo"], ["glove"], ["plant"], ["letter"], ["box"]):
                text, won = point(who, shown)
                self.assertTrue(not won and "broke" in text and who.capitalize() in text)
        good = ["photo", "e10", "glove"]
        seen = point("edith", good)[0]
        self.assertTrue(seen.startswith("It held: Edith had the vase out at 6:18 and she"))
        self.assertTrue(seen.endswith(CASE["held"]["seen"]))
        self.assertEqual(point("edith", [*good, "mugs"])[0], seen)  # a note too many takes nothing away
        missing = {"crack"}
        self.assertTrue(point("edith", good)[0].endswith(CASE["held"]["unseen"]))
        for shown in ([], ["glove"], ["photo", "e10"], ["e5"]):
            text, won = point("edith", shown)
            self.assertTrue(not won and "broke" in text, shown)
        game = played(PHOTO)
        game.do("let go")
        self.assertEqual(game.view()["ending"]["point"], CASE["held"]["nobody"])

    def test_the_best_ending_needs_only_that_the_crack_was_seen(self):
        self.assertEqual(accuse(played(PHOTO), "edith", ["photo", "e10", "glove"]).ending, "home")
        self.assertEqual(accuse(played(PHOTO), "edith", ["photo", "e10", "glove", "i1"]).ending, "home")
        self.assertEqual(accuse(played(PHOTO[:7]), "edith", ["photo", "e10", "glove", "i1"]).ending, "found")

    def test_a_theory_is_a_person_and_up_to_four_notes(self):
        for shown in itertools.permutations(["photo", "e10", "glove"]):
            self.assertTrue(accuse(played(PHOTO), "edith", shown).view()["ending"]["won"], shown)
        game = played(PHOTO)
        four = ["photo", "e10", "glove", "i1"]
        game.do("theory", "edith", four)
        for wrong in ([[*four, "e11"]], [["photo", "photo"]], [["rug"]], [], [["photo"], ["e10"], []]):
            with self.assertRaises(tool.NotPossible):
                game.do("theory", "edith", *wrong)
        self.assertEqual(game.view()["theory"], {"who": "edith", "notes": four})

    def test_whatever_won_with_five_notes_wins_with_four(self):
        for found in ([], [c["id"] for c in CASE["conflict"]]):
            game = tool.Evening(CASE)
            game.notes, game.found = list(NOTES), found
            kinds = {frozenset(some): len(game.kinds(set(some))) for n in (1, 2) for some in itertools.combinations(NOTES, n)}
            matter = sorted({note for pair in itertools.combinations(NOTES, 2) for note, other in (pair, pair[::-1])
                             if kinds[frozenset(pair)] > kinds[frozenset([other])]})
            self.assertGreater(len(matter), 15)
            won = 0
            for five in itertools.combinations(matter, 5):
                if game.proves(set(five)):
                    won += 1
                    self.assertTrue(any(game.proves(set(four)) for four in itertools.combinations(five, 4)), five)
            self.assertGreater(won, 1000)

    # Evenings begun when a theory had the lines WHO, HOW and WHY

    def test_a_finished_evening_keeps_its_ending(self):
        good = [["photo", "e10"], ["glove"]]
        for route, lines, ending in ((PHOTO, [*good, []], "home"), (PHOTO, [*good, ["crack"]], "home"),
                                     (PHOTO, [*good, ["i1"]], "found"), (PHOTO[:7], [*good, ["i1"]], "found"),
                                     (PHOTO, [["i1", "e11"], ["plant", "photo"], ["glove"]], "found"),
                                     (PHOTO, [["photo"], [], []], "weak")):
            done = [*route, ["theory", "edith", *lines], ["say"], ["accuse"]]
            game = tool.Evening(CASE, done)
            self.assertEqual((game.ending, game.done), (ending, done), lines)
            end = game.view()
            self.assertEqual(end["theory"], {"who": "edith", "notes": [note for line in lines for note in line]})
            self.assertNotRegex(end["ending"]["point"], "HOW|WHY")
            self.assertNotIn("  ", end["ending"]["point"] + ".")
        wrong = tool.Evening(CASE, [*PHOTO, ["theory", "edith", *good, ["i1"]], ["say"], ["accuse"]]).view()["ending"]
        self.assertFalse(wrong["point"].endswith(CASE["held"]["seen"]) or wrong["point"].endswith(CASE["held"]["unseen"]))

    def test_an_evening_that_goes_on_keeps_the_notes_that_fit(self):
        old = ["theory", "edith", ["photo", "e10"], ["glove", "plant"], ["i1"]]
        four = {"who": "edith", "notes": ["photo", "e10", "glove", "plant"]}
        for route, after in ((PHOTO, []), (PHOTO, [["ask", "n1"]])):
            game = tool.Evening(CASE, [*route, old, *after])
            self.assertEqual(game.view()["theory"], four)
            again = tool.Evening(CASE, game.done)  # and it is the same the next time
            self.assertEqual((again.view(), again.done), (game.view(), game.done))
        few = tool.Evening(CASE, [*PHOTO, ["theory", "nora", [], ["glove"], ["i1"]]])
        self.assertEqual(few.view()["theory"], {"who": "nora", "notes": ["glove", "i1"]})
        # In the middle of an accusation the answer stands, and the rest goes once they step back
        game = tool.Evening(CASE, [*PHOTO, old, ["say"]])
        said = game.view()["facing"]
        self.assertEqual(len(game.view()["theory"]["notes"]), 5)
        game.do("step back")
        self.assertEqual(game.view()["theory"], four)
        again = tool.Evening(CASE, game.done)
        self.assertEqual(again.view(), game.view())
        game.do("say")
        game.do("accuse")
        self.assertEqual((said["who"], tool.Evening(CASE, game.done).ending), ("edith", game.ending))

    def test_a_question_shows_what_it_came_from(self):
        game = played([["look", "photo"], ["ask", "e10"], ["compare", "photo", "e10"]])
        asks = {a["id"]: a.get("shows") for p in game.view()["people"] for a in p["asks"]}
        self.assertEqual((asks["i3"], asks["e11"], asks["n1"]), ("photo", "photo", None))
        for q in CASE["question"]:  # and never something that has not been found
            shows = game.shows(q)
            self.assertTrue(shows is None or shows in game.notes and shows in THINGS)

    def test_the_page_is_told_only_what_was_found(self):
        game = played(PHOTO[:3])
        sent = json.dumps(game.view())
        for x in CASE["thing"] + SAID:
            text = json.dumps(x.get("text") or x["answer"])[1:-1]
            self.assertEqual(text in sent, x["id"] in game.notes, x["id"])
        for word in ("thief", "conflict", "happened", "leaves", "needs", "gone", "timetable", "check", "sends", "reply", "break", "held"):
            self.assertNotIn(f'"{word}"', sent)
        for name in ("play.js", "page.html", "style.css", "closeups.js", "music.js"):
            self.assertNotRegex((tool.HERE / name).read_text("utf-8"), r"(?i)\b(imani|theo|nora|edith)\b")

    # The timeline

    def test_the_timeline_shows_only_what_was_collected(self):
        """In every order: nothing before a note is there, and then exactly what that note says."""
        every = collections.defaultdict(list)
        for one in CASE["when"]:
            every[one["note"]].append(one)
        self.assertEqual(tool.Evening(CASE).view()["timeline"], [])
        dice = random.Random(8)
        for _ in range(40):
            game = tool.Evening(CASE)
            for note in dice.sample(NOTES, 25):
                game.notes.append(note)
                sent = game.view()["timeline"]
                self.assertEqual(sorted(map(str, sent)), sorted(str(one) for n in game.notes for one in every[n]))
        for steps in range(len(RAIN) + 1):  # and in a real evening
            game = played(RAIN[:steps])
            self.assertLessEqual({one["note"] for one in game.view()["timeline"]}, set(game.notes))

    def test_the_timeline_adds_nothing_to_a_note(self):
        """The words are the note's own, and so is every time and every name."""
        said = {"at six": 1080, "6:04": 1084, "five past": 1085, "6:10": 1090, "6:18": 1098, "twenty past": 1100,
                "6:20": 1100, "6:28": 1108, "seven or eight minutes": 1108, "half past five": 1050, "at five today": 1020}
        whole = {x["id"]: (x.get("ask", ""), x.get("text") or x["answer"], x.get("who")) for x in CASE["thing"] + SAID}
        for one in CASE["when"]:
            ask, text, who = whole[one["note"]]
            self.assertIn(one["words"], text)
            for minute in {one.get("from"), one.get("to")} - {None, 0, 1079}:
                self.assertTrue(any(at == minute and phrase in ask + text for phrase, at in said.items()), one)
            if {0, 1079} & {one.get("from"), one.get("to")}:
                self.assertRegex(text, "since Monday|this afternoon")
            if one["who"] not in (who, "room"):
                self.assertIn(one["who"].capitalize(), ask + text)
            self.assertLessEqual(set(one), {"note", "who", "from", "to", "words"})  # no word about its worth
        # Every note with a time before half past six is there, whether it matters or not
        there = {one["note"] for one in CASE["when"]}
        for note, (_, text, _) in whole.items():
            if any(phrase in text for phrase in said):
                self.assertIn(note, there)

    def test_true_false_and_mistaken_claims_look_alike(self):
        """Theo at the kiln is true, Edith on the step is a lie, and Imani is wrong about the box."""
        game = tool.Evening(CASE)
        for question in ("n4", "e2", "i1"):
            game.do("ask", question) if question in game.asks(game.questions[question]["who"]) else self.fail(question)
        sent = {(one["note"], one["who"]): one for one in game.view()["timeline"]}
        self.assertEqual(sent["n4", "theo"], {"note": "n4", "who": "theo", "to": 1100,
                                              "words": "Theo was in there fighting that lid until twenty past."})
        self.assertEqual(sent["e2", "edith"]["from"], 1100)
        self.assertEqual(sent["i1", "room"], {"note": "i1", "who": "room", "from": 1080, "words": "It stayed in the box."})
        before = json.dumps(game.view()["timeline"])
        game.do("ask", "i4")
        game.do("compare", "e2", "i4")  # a conflict that was found changes nothing on it either
        self.assertEqual(json.dumps([one for one in game.view()["timeline"] if one["note"] != "i4"]), before)

    def test_reading_the_timeline_costs_nothing(self):
        game = played(PHOTO[:3])
        minute, done = game.minute, list(game.done)
        game.view()
        self.assertEqual((game.minute, game.done), (minute, done))
        for what in ("timeline", "play again"):
            with self.assertRaises(tool.NotPossible):
                game.do(what)

    # Half an hour left, and the recap

    def test_one_notice_with_half_an_hour_left(self):
        def heard(*theory):
            game, words = tool.Evening(CASE), []
            game.do("ask", "i1")
            if theory:
                game.do("theory", *theory)
            while game.minute < CASE["ends"]:
                words.append((game.minute, game.do(*(game.moves() or [("compare", *game.notes[:2])])[0]).get("notice"), game.minute))
            return [w for w in words if w[1]]
        (before, words, after), = heard()  # once
        self.assertTrue(before < 1170 <= after)
        self.assertEqual(words, f"It is {tool.clock(after)}, and {1200 - after} minutes are left. "
                                "Your theory has no person and no notes yet.")
        self.assertTrue(heard("theo", [])[0][1].endswith("Your theory has a person, but no notes yet."))
        self.assertTrue(heard(None, ["i1"])[0][1].endswith("Your theory has notes, but no person yet."))
        full = [heard(who, ["i1"])[0][1] for who in CASE["people"]]
        self.assertEqual(len(set(full)), 1)  # the same, right or wrong
        self.assertTrue(full[0].endswith("Your theory has a person and notes."))

    def test_the_recap_counts_the_minutes(self):
        game = played(PHOTO)
        game.do("compare", "photo", "e10")  # noticed before, so it was free
        game.do("theory", "nora", ["photo"])
        game.do("say")
        game.do("step back")
        self.assertNotIn("spent", game.view())
        accuse(game, "edith", ["photo", "e10", "glove"])
        end = game.view()["ending"]
        self.assertEqual(end["spent"], {"look": [4, 20], "ask": [3, 12], "compare": [2, 10], "step": [1, 8]})
        self.assertEqual(sum(m for _, m in end["spent"].values()), game.minute - CASE["starts"])
        late = tool.Evening(CASE)
        late.minute = 1198
        late.do("look", "rug")
        self.assertEqual(late.spent["look"], [1, 2])  # there were only two minutes left

    def test_guessing_seldom_works(self):
        roll, ends = random.Random(1), collections.Counter()
        for _ in range(1500):
            game = tool.Evening(CASE)
            while game.minute < CASE["ends"] - 5:
                compare = len(game.notes) > 3 and roll.random() < 0.2
                game.do(*(("compare", *roll.sample(game.notes, 2)) if compare else roll.choice(game.moves())))
            accuse(game, roll.choice(list(CASE["people"])), roll.sample(game.notes, 4))
            ends[game.ending] += 1
        self.assertLess((ends["home"] + ends["found"]) / 1500, 0.05, ends)


class TheServer(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name) / "game"
        self.open()

    def open(self):
        self.serving = tool.server(self.folder, port=0)
        threading.Thread(target=self.serving.serve_forever, daemon=True).start()
        self.addCleanup(self.serving.server_close)
        self.addCleanup(self.serving.shutdown)
        self.token = self.ask("GET", "/state")[1].get("token", "")

    def ask(self, how, path, body=None, **headers):
        conn = http.client.HTTPConnection("127.0.0.1", self.serving.server_address[1], timeout=30)
        self.addCleanup(conn.close)
        conn.request(how, path, None if body is None else json.dumps(body), headers)
        reply = conn.getresponse()
        data = reply.read()
        self.policy = reply.getheader("Content-Security-Policy")
        return reply.status, json.loads(data) if "json" in reply.getheader("Content-Type") else data

    def do(self, *what, at=(800, 850)):
        return self.ask("POST", "/do", {"do": list(what) or None, "at": list(at)}, **{"X-Token": self.token})

    def test_it_goes_on_where_it_stopped(self):
        self.assertFalse(self.folder.exists())
        self.assertEqual(self.do("look", "photo")[0], 200)
        self.assertEqual(self.do(at=(1520.5, 700))[0], 200)  # only walked
        self.open()
        state = self.ask("GET", "/state")[1]
        self.assertEqual((state["at"], state["clock"], len(state["notes"])), ([1520.5, 700], "6:35 PM", 1))
        self.assertEqual([f.name for f in self.folder.iterdir()], ["EXAMPLE.heron.json"])

    def test_it_goes_on_in_the_middle_of_an_accusation(self):
        self.do("look", "photo")
        self.do("theory", "theo", ["photo"])
        self.do("theory", "nora", ["photo"])
        self.open()
        self.assertEqual(self.ask("GET", "/state")[1]["theory"], {"who": "nora", "notes": ["photo"]})
        said = self.do("say")[1]["state"]["facing"]
        self.open()
        state = self.ask("GET", "/state")[1]
        self.assertEqual((state["facing"], state["clock"]), (said, "6:35 PM"))
        kept = json.loads((self.folder / "EXAMPLE.heron.json").read_text())["done"]
        self.assertEqual(len(kept), 3)  # a theory that was changed is kept once
        self.assertEqual(self.do("step back")[1]["state"]["clock"], "6:43 PM")

    def test_playing_again_keeps_the_old_evening(self):
        def again(**headers):
            return self.ask("POST", "/again", {}, **({"X-Token": self.token} | headers))[0]
        file = self.folder / "EXAMPLE.heron.json"
        self.assertEqual(again(), 400)
        self.do("look", "photo")
        kept = file.read_text()
        self.assertEqual((again(), file.read_text()), (400, kept))  # not before the end
        for number in (1, 2):
            self.do("let go")
            kept = file.read_text()
            self.assertEqual(again(**{"X-Token": "wrong"}), 403)
            self.assertEqual(file.read_text(), kept)
            self.assertEqual(again(), 200)
            self.assertEqual((self.folder / f"EXAMPLE.heron.played-{number}.json").read_text(), kept)
            state = self.ask("GET", "/state")[1]
            self.assertEqual((state["at"], state["clock"], state["notes"], state["began"]), (None, "6:30 PM", [], False))
        self.open()
        self.assertEqual(self.do("look", "photo")[0], 200)

    def test_refusals_change_nothing(self):
        self.do("look", "photo")
        file = self.folder / "EXAMPLE.heron.json"
        kept = file.read_text()
        for what in (("look", "crack"), ("look", "nothing"), ("ask", "e5"), ("ask", "x"), ("fly",), ("look",),
                     ("compare", "photo", "rug"), ("accuse",), ("say",), ("step back",),
                     ("theory", "edith", ["rug"]), ("theory", "edith", 3), ("theory", "x", []),
                     ("theory", "edith", ["photo", "photo"]), ("theory", "edith", ["photo"], [], []), ("theory", "edith"),
                     ("theory", "edith", [["photo"]]), ([],)):
            self.assertEqual(self.do(*what)[0], 400, what)
        self.token = "wrong"
        self.assertEqual(self.do("look", "rug")[0], 403)
        self.assertEqual(file.read_text(), kept)

    def test_a_damaged_file_is_left_alone(self):
        self.folder.mkdir()
        file = self.folder / "EXAMPLE.heron.json"
        for text in ("{", '{"done": [["ask", "e5"]], "at": null}', "[]"):
            file.write_text(text)
            self.assertEqual(self.ask("GET", "/state")[0], 400)
            self.assertEqual(self.do("look", "photo")[0], 400)
            self.assertEqual(file.read_text(), text)

    def test_conversation_portraits(self):
        self.assertIn(b'href="/conversation.css"', self.ask("GET", "/")[1])
        self.assertIn(b".cameo", self.ask("GET", "/conversation.css")[1])
        for who in CASE["people"]:
            self.assertEqual(self.ask("GET", f"/face/{who}.png")[1], tool.base.face(CASE, who))

    def test_only_its_own_files_are_served(self):
        for path in tool.FILES:
            self.assertEqual(self.ask("GET", path)[0], 200, path)
        self.assertIn("font-src 'self'", self.policy)
        for path in ("/case.toml", "/face/unknown.png", "/../heron_case.py", "/SOLUTION.md", "/town.webp", "/art/none.webp"):
            self.assertEqual(self.ask("GET", path)[0], 404, path)

    def test_the_font_carries_its_license(self):
        self.assertIn("SIL OPEN FONT LICENSE", (tool.HERE / "font" / "OFL.txt").read_text("utf-8").upper())

    def test_the_music_gives_nothing_away(self):
        """It is made in the page and never hears about the game, so it cannot change with what is found."""
        page = (tool.HERE / "page.html").read_text("utf-8")
        music = (tool.HERE / "music.js").read_text("utf-8")
        self.assertEqual(self.ask("GET", "/music.js")[0], 200)
        self.assertIn('src="/music.js"', page)
        self.assertIn('id="music"', page)
        self.assertNotRegex(music, r"(?<!\.)\b(fetch|state|token|facing|theory|clock)\b|https?:")
        self.assertNotRegex((tool.HERE / "play.js").read_text("utf-8"), r"\bMusic\.")

    def test_people_move_only_when_asked_for(self):
        """Without --moving the game is as it was. With it, one word more is sent, and nothing else changes."""
        still = tool.Evening(CASE).view()
        self.assertNotIn("moving", still)
        with unittest.mock.patch.object(tool.Evening, "moving", True):
            self.assertEqual(tool.Evening(CASE).view(), still | {"moving": True})
        self.assertEqual(tool.arguments(["x"]), ("x", 8029, False))
        self.assertEqual(tool.arguments(["x", "8040", "--moving"]), ("x", 8040, True))
        self.assertEqual(tool.arguments(["--moving", "x"]), ("x", 8029, True))
        for wrong in ([], ["--moving"], ["--movng", "x"], ["x", "--movng"], ["x", "1", "2"]):
            with self.assertRaises(SystemExit):
                tool.arguments(wrong)

    def test_moving_gives_nothing_away(self):
        """What moves people hears who is in the room and the time that has passed on the screen, never the game."""
        motion = (tool.HERE / "motion.js").read_text("utf-8")
        self.assertNotRegex(motion, r"(?<!\.)\b(fetch|state|token|facing|theory|clock|notes|me|near|panel|random)\b|https?:")
        play = (tool.HERE / "play.js").read_text("utf-8")
        self.assertEqual(sorted(set(re.findall(r"Motion\.\w+\([^\n]*?\);", play))),
                         ["Motion.draw(b, still, art[\"room-empty\"], pose);", "Motion.pose(there, now);"])

    def test_nothing_in_the_game_knows_about_it(self):
        for file in (ROOT / "src").rglob("*.py"):
            self.assertIsNone(re.search(r"heron_case|kitchen_case|theft_case", file.read_text("utf-8")), file)

    def test_the_second_case_is_untouched(self):
        """Its code is borrowed, not changed: both can be open in one process."""
        spec = importlib.util.spec_from_file_location("kitchen_case", ROOT / "tools" / "kitchen_case.py")
        kitchen = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(kitchen)
        self.assertEqual((kitchen.FILE, kitchen.read()["starts"]), ("EXAMPLE.kitchen.json", 1080))


class InABrowser(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("browser_acceptance", ROOT / "tools" / "browser_acceptance.py")
        cls.tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.tool)
        cls.program = next((p for p in cls.tool.BROWSERS if pathlib.Path(p).exists()), None)
        if not cls.program:
            raise unittest.SkipTest("needs Edge or Chrome")


class PeopleMoving(InABrowser):
    """Small movements in place. They are never evidence: everybody moves alike, and nothing else does."""

    def test_small_movements(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            folder = pathlib.Path(folder)
            with self.tool.browser(self.program, folder / "profile") as (tools, _):
                page = self.tool.Page(tools, folder)
                with self.subTest("not asked for"):
                    self.start(page, folder / "still")
                    self.assertEqual(page.js("[still === null, panel.innerText.includes('People move')]"), [True, False])
                with unittest.mock.patch.object(tool.Evening, "moving", True):
                    self.start(page, folder / "moving")
                self.assertTrue(page.js("panel.innerText.includes('It never means anything.')"))
                self.alike(page)
                self.only_people(page)
                self.switch(page)

    def start(self, page, folder):
        serving = tool.server(folder, port=0)
        threading.Thread(target=serving.serve_forever, daemon=True).start()
        self.addCleanup(serving.server_close)
        self.addCleanup(serving.shutdown)
        page.goto(f"http://127.0.0.1:{serving.server_address[1]}/")
        self.until(page, "!panel.hidden")

    def until(self, page, what):
        limit = time.monotonic() + 30
        while not page.js(what):
            self.assertLess(time.monotonic(), limit, what)
            time.sleep(0.05)

    def alike(self, page):
        everybody = list(CASE["people"])
        self.assertEqual(sorted(page.js("Object.keys(Motion.PEOPLE)")), sorted(everybody))
        times = page.js("""(() => { const ids = Object.keys(Motion.PEOPLE), out = Object.fromEntries(ids.map(i => [i, [0, 0]])); let was = null;
            for (let t = 0; t < 114000; t += 50) { const now = Motion.pose(ids, t);
              if (was) for (const i of ids) for (const k of [0, 1]) out[i][k] += now[i][k] !== was[i][k];
              was = now; } return out; })()""")
        for part in (0, 1):
            counts = [times[who][part] for who in everybody]
            self.assertGreater(min(counts), 50)
            self.assertLessEqual(max(counts) - min(counts), 1)
        self.assertEqual({tuple(sorted(map(abs, p["by"]))) for who in page.js("Object.values(Motion.PEOPLE)") for p in who}, {(0, 2)})
        self.assertEqual(page.js("Object.keys(Motion.pose(['nora'], 0))"), ["nora"])  # whoever has left does not move

    def only_people(self, page):
        """Every pixel that changes is on somebody, and none is on a thing, but for the hands on the open box."""
        changed = page.js("""(() => { const c = sheetCanvas(), b = c.getContext("2d", { willReadFrequently: true }), out = {};
            const read = () => b.getImageData(0, 0, c.width, c.height).data;
            b.drawImage(still, 0, 0); const before = read();
            for (const who of Object.keys(Motion.PEOPLE)) { b.drawImage(still, 0, 0);
              Motion.draw(b, still, art["room-empty"], { [who]: [1, 1] }); const after = read(), box = [1e9, 1e9, 0, 0], on = {}; let n = 0;
              for (let i = 0; i < after.length; i += 4) if (after[i] !== before[i] || after[i + 1] !== before[i + 1] || after[i + 2] !== before[i + 2]) {
                const x = i / 4 % c.width, y = Math.floor(i / 4 / c.width); n++;
                box[0] = Math.min(box[0], x); box[1] = Math.min(box[1], y); box[2] = Math.max(box[2], x); box[3] = Math.max(box[3], y);
                for (const t of state.things) if (x >= t.at[0] && x < t.at[0] + t.at[2] && y >= t.at[1] && y < t.at[1] + t.at[3]) on[t.id] = (on[t.id] || 0) + 1; }
              out[who] = { n, box, on }; }
            return out; })()""")
        for who, person in CASE["people"].items():
            x, y, w, h = person["box"]
            left, top, right, bottom = changed[who]["box"]
            self.assertGreater(changed[who]["n"], 300, who)
            self.assertTrue(x <= left and y <= top and right < x + w and bottom < y + h, who)
            self.assertLessEqual(set(changed[who]["on"]), {"box"} if who == "edith" else set(), who)
            self.assertLess(changed[who]["on"].get("box", 0), 300)

    def switch(self, page):
        page.js("close()")
        self.until(page, "Object.values(posed).flat().some(Boolean)")
        page.js("dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyP' }))")
        self.until(page, "!Object.values(posed).flat().some(Boolean)")
        same = """(() => { const of = c => c.getContext("2d").getImageData(0, 0, c.width, c.height).data, a = of(base), b = of(still);
            return a.every((v, i) => v === b[i]); })()"""
        self.assertTrue(page.js(same))
        self.assertIn("off", page.js("$('news').textContent"))
        page.js("dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyP' }))")
        self.until(page, "Object.values(posed).flat().some(Boolean)")
        page.tools.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "reduce"}])
        self.until(page, "!Object.values(posed).flat().some(Boolean)")
        self.assertTrue(page.js(same))


class TheTheory(InABrowser):
    """The panel, clicked through: a person and four notes, and nothing about how or why."""

    def test_a_person_and_four_notes(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            folder = pathlib.Path(folder)
            long = sorted(NOTES, key=lambda n: -len(THINGS[n]["text"] if n in THINGS else
                                                    next(q for q in SAID if q["id"] == n)["answer"]))[:6]
            game = tool.Evening(CASE)
            game.notes, game.minute = long, CASE["ends"] - 1  # three have gone home, which their cards say
            with self.tool.browser(self.program, folder / "profile") as (tools, _), \
                    unittest.mock.patch.object(tool.base, "load", lambda _: (game, None)):
                page = self.tool.Page(tools, folder)
                serving = tool.server(folder / "game", port=0)
                threading.Thread(target=serving.serve_forever, daemon=True).start()
                self.addCleanup(serving.server_close)
                self.addCleanup(serving.shutdown)
                page.goto(f"http://127.0.0.1:{serving.server_address[1]}/")
                self.until(page, "!panel.hidden")
                self.assertNotRegex(page.js("panel.innerText"), r"\b(HOW|WHY)\b")  # the help, before the first step
                page.js("theory()")
                self.assertEqual(page.js("panel.querySelectorAll('.slot').length"), 4)
                self.assertTrue(page.js("[...panel.querySelectorAll('button')].some(b => b.textContent === 'Choose a person' && b.disabled)"))
                page.js("panel.querySelectorAll('.card')[1].click()")
                self.until(page, "panel.querySelectorAll('.card')[1].getAttribute('aria-pressed') === 'true'")
                for n in range(1, 5):  # the last place each time: a note goes into the first that is free
                    page.js("panel.querySelectorAll('.slot')[3].click()")
                    self.until(page, "panel.querySelector('.book') !== null")
                    page.js("panel.querySelector('.item').click()")
                    self.until(page, f"panel.querySelectorAll('.slot').length === 4 && panel.querySelectorAll('.slot:not(.none-yet)').length === {n}")
                self.assertNotRegex(page.js("panel.innerText"), r"\b(HOW|WHY)\b")
                self.fits(page)
                page.js("panel.querySelectorAll('.slot')[0].click()")
                page.js("[...panel.querySelectorAll('button')].find(b => b.textContent === 'Take it back').click()")
                self.until(page, "state.theory.notes.length === 3 && panel.querySelectorAll('.slot').length === 4")
                self.assertEqual(page.js("panel.querySelectorAll('.slot.none-yet').length"), 1)

    def fits(self, page):
        """The longest notes there are, and nothing is cut off."""
        self.assertEqual(page.js("""(() => { const sheet = panel.querySelector('.sheet'), out = [];
            if (sheet.offsetTop + sheet.offsetHeight > 941) out.push('sheet');
            for (const slot of panel.querySelectorAll('.slot')) if (slot.scrollHeight > slot.clientHeight + 14 || slot.scrollWidth > slot.clientWidth + 2) out.push(slot.textContent);
            return out; })()"""), [])

    def until(self, page, what):
        limit = time.monotonic() + 30
        while not page.js(what):
            self.assertLess(time.monotonic(), limit, what)
            time.sleep(0.05)


class TheEndPages(InABrowser):
    """Clicked through in a real browser, because what is shown when is decided there."""

    def test_a_lost_evening_warns_before_it_tells_what_came_of_it(self):
        evenings = {"wrong": (PHOTO, ["theory", "imani", ["photo"]]), "weak": (PHOTO[:3], ["theory", "edith", []]),
                    "nobody": (PHOTO[:3], None), "home": (PHOTO, ["theory", "edith", ["photo", "e10", "glove"]]),
                    "found": (PHOTO[:7], ["theory", "edith", ["photo", "e10", "glove"]])}
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            folder = pathlib.Path(folder)
            with self.tool.browser(self.program, folder / "profile") as (tools, _):
                page, warnings = self.tool.Page(tools, folder), {}
                for ending, (route, theory) in evenings.items():
                    with self.subTest(ending):
                        self.walk(page, folder / ending, ending, [*route, *([theory, ["say"], ["accuse"]] if theory else [["let go"]])], warnings)
                self.assertEqual(set(warnings), {"wrong", "weak", "nobody"})
                self.assertEqual(len(set(warnings.values())), 1)  # word for word, and laid out alike

    def walk(self, page, folder, ending, done, warnings):
        folder.mkdir()
        (folder / "EXAMPLE.heron.json").write_text(json.dumps({"done": done, "at": None}))
        serving = tool.server(folder, port=0)
        threading.Thread(target=serving.serve_forever, daemon=True).start()
        self.addCleanup(serving.server_close)
        self.addCleanup(serving.shutdown)
        end = tool.Evening(CASE, done).view()["ending"]
        printed = lambda text: re.sub(r"[“”‘’\"']", "", text)  # noqa: E731
        told = lambda: [line for line in end["text"] + [end["title"]] if printed(line) in printed(page.js("panel.innerText"))]  # noqa: E731
        press = lambda words: page.js(f"[...panel.querySelectorAll('button')].find(b => b.textContent.startsWith({json.dumps(words)})).click()")  # noqa: E731
        page.goto(f"http://127.0.0.1:{serving.server_address[1]}/")
        limit = time.monotonic() + 30
        while page.js("panel.hidden") and time.monotonic() < limit:
            time.sleep(0.05)
        self.assertEqual(tool.Evening(CASE, done).ending, ending)
        self.assertEqual(told(), [])
        verdict = lambda: printed(end["point"]) in printed(page.js("panel.innerText"))  # noqa: E731
        buttons = lambda: page.js("[...panel.querySelectorAll('button')].map(b => b.textContent)")  # noqa: E731
        theory = lambda: page.js("panel.querySelectorAll('.said-line').length")  # noqa: E731
        self.assertEqual(verdict(), end["won"])
        if not end["won"]:
            warnings[ending] = page.js("panel.innerHTML")
            self.assertEqual(theory(), 0)
            page.key("Enter", leads=False)
            self.assertEqual((verdict(), theory(), told()), (False, 1, []))
            self.assertLessEqual({"Recap", "Play again"}, set(buttons()))
            page.key("Enter", leads=False)  # and pressing it again gives nothing away either
            self.assertFalse(verdict() or told())
            press("Skip")
            self.assertEqual((verdict(), theory()), (False, 1))
            press("Show where")
            self.assertEqual((verdict(), theory()), (True, 1))
        press("What came of it")
        if not end["won"]:
            self.assertEqual(told(), [])  # only a warning so far, and Enter skips
            self.assertIn("spoil", page.js("panel.innerText"))
            self.assertTrue(page.js("document.activeElement.textContent.startsWith('Skip')"))
            press("Skip")
            self.assertEqual((told(), page.js("panel.getAttribute('aria-label')")), ([], "Your theory"))
            self.assertFalse(verdict())
            press("What came of it")
            press("Show")
        self.assertEqual(len(told()), len(end["text"]) + 1)


if __name__ == "__main__":
    unittest.main()
