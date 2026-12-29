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
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("heron_case", ROOT / "tools" / "heron_case.py")
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)

CASE = tool.read()
NOTES = [x["id"] for x in CASE["thing"] + CASE["question"]]
THINGS = {t["id"]: t for t in CASE["thing"]}
# By the photo: the vase stood in its case while she says that it was taped up in front of her.
PHOTO = [["look", "photo"], ["ask", "i1"], ["compare", "photo", "i1"], ["ask", "e10"], ["compare", "photo", "e10"],
         ["ask", "e11"], ["look", "glove"], ["look", "plant"], ["look", "plant"]]
# By the rain: a dry rug, and who saw her instead.
RAIN = [["ask", "e2"], ["look", "rug"], ["compare", "rug", "e2"], ["ask", "e5"], ["ask", "i4"], ["ask", "n7"],
        ["look", "pot"], ["ask", "n8"], ["look", "plant"], ["look", "plant"]]


def played(*parts) -> "tool.Evening":
    return tool.Evening(CASE, [what for part in parts for what in part])


class TheText(unittest.TestCase):
    def test_what_was_asked_for(self):
        self.assertEqual(len(CASE["people"]), 4)
        self.assertEqual(CASE["people"]["imani"]["name"], "Imani Brooks")
        said = {x["id"]: x.get("text") or x["answer"] for x in CASE["thing"] + CASE["question"]}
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
        self.assertEqual(set(CASE["hurt"]) | {CASE["thief"]}, set(CASE["people"]))
        self.assertIn(CASE["timetable"], NOTES)

    def test_answers_are_short_and_american(self):
        text = (tool.HERE / "case.toml").read_text(encoding="utf-8").lower()
        for word in ("till roll", "cupboard", "colour", "grey", "favourite", "neighbour", "whilst", "shop", "queue",
                     "autumn", "film star", "torch", "centre"):
            self.assertNotRegex(text, rf"\b{word}\b")
        for q in CASE["question"]:
            self.assertLessEqual(len(q["answer"].split()), 45, q["id"])
            self.assertLessEqual(len(q["ask"]), 42, q["id"])  # one line on its button

    def test_nobody_sounds_guiltier(self):
        said = {who: [q["answer"] for q in CASE["question"] if q["who"] == who] for who in CASE["people"]}
        length = {who: sum(len(a.split()) for a in some) / len(some) for who, some in said.items()}
        others = [length[who] for who in length if who != CASE["thief"]]
        self.assertTrue(min(others) - 5 <= length[CASE["thief"]] <= max(others) + 5, length)
        self.assertNotIn("!", "".join(said[CASE["thief"]]))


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
            self.assertGreaterEqual(CASE["ends"] - game.minute, 25)
            game.do("accuse", CASE["thief"], shown)
            self.assertEqual(game.ending, "home")
        self.assertLessEqual({tuple(x) for x in PHOTO} & {tuple(x) for x in RAIN}, {("look", "plant")})

    @staticmethod
    def ends(route, who, shown):
        game = played(route)
        game.do("accuse", who, shown)
        return game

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
                game.ending, game.accused = ending, "theo"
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
        game = played(PHOTO, [["look", i] for i in ("mugs", "scale", "raw", "wheel", "mat", "flowers", "news", "sponges")])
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
        for what in (["look", "mat"], ["ask", "e1"], ["compare", *game.notes[:2]]):
            with self.assertRaises(tool.NotPossible):
                game.do(*what)
        self.assertTrue(all(p["here"] == (p["id"] == "edith") for p in game.view()["people"]))
        game.do("accuse", "edith", [])
        with self.assertRaises(tool.NotPossible):
            game.do("let go")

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
        for x in CASE["thing"] + CASE["question"]:
            text = json.dumps(x.get("text") or x["answer"])[1:-1]
            self.assertEqual(text in sent, x["id"] in game.notes, x["id"])
        for word in ("thief", "conflict", "happened", "leaves", "needs", "gone", "timetable"):
            self.assertNotIn(f'"{word}"', sent)
        for name in ("play.js", "page.html", "style.css", "closeups.js"):
            self.assertNotRegex((tool.HERE / name).read_text("utf-8"), r"(?i)\b(imani|theo|nora|edith)\b")

    def test_guessing_seldom_works(self):
        roll, ends = random.Random(1), collections.Counter()
        for _ in range(1500):
            game = tool.Evening(CASE)
            while game.minute < CASE["ends"] - 5:
                compare = len(game.notes) > 3 and roll.random() < 0.2
                game.do(*(("compare", *roll.sample(game.notes, 2)) if compare else roll.choice(game.moves())))
            game.do("accuse", roll.choice(list(CASE["people"])), roll.sample(game.notes, 3))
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
        conn.request(how, path, body and json.dumps(body), headers)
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
        self.assertEqual((state["at"], state["clock"], len(state["notes"])), ([1520.5, 700], "6:33 PM", 1))
        self.assertEqual([f.name for f in self.folder.iterdir()], ["EXAMPLE.heron.json"])

    def test_refusals_change_nothing(self):
        self.do("look", "photo")
        file = self.folder / "EXAMPLE.heron.json"
        kept = file.read_text()
        for what in (("look", "crack"), ("look", "nothing"), ("ask", "e5"), ("ask", "x"), ("fly",), ("look",),
                     ("compare", "photo", "rug"), ("accuse", "edith", ["rug"]), ("accuse", "edith", 3), ([],)):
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

    def test_only_its_own_files_are_served(self):
        for path in tool.FILES:
            self.assertEqual(self.ask("GET", path)[0], 200, path)
        self.assertIn("font-src 'self'", self.policy)
        for path in ("/case.toml", "/face/imani.png", "/../heron_case.py", "/SOLUTION.md", "/town.webp", "/art/none.webp"):
            self.assertEqual(self.ask("GET", path)[0], 404, path)

    def test_the_font_carries_its_license(self):
        self.assertIn("SIL OPEN FONT LICENSE", (tool.HERE / "font" / "OFL.txt").read_text("utf-8").upper())

    def test_nothing_in_the_game_knows_about_it(self):
        for file in (ROOT / "src").rglob("*.py"):
            self.assertIsNone(re.search(r"heron_case|kitchen_case|theft_case", file.read_text("utf-8")), file)

    def test_the_second_case_is_untouched(self):
        """Its code is borrowed, not changed: both can be open in one process."""
        spec = importlib.util.spec_from_file_location("kitchen_case", ROOT / "tools" / "kitchen_case.py")
        kitchen = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(kitchen)
        self.assertEqual((kitchen.FILE, kitchen.read()["starts"]), ("EXAMPLE.kitchen.json", 1080))


if __name__ == "__main__":
    unittest.main()
