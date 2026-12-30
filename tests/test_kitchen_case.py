"""The second handwritten case (tools/kitchen_case.py). SPOILS IT: play first.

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
_spec = importlib.util.spec_from_file_location("kitchen_case", ROOT / "tools" / "kitchen_case.py")
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)

CASE = tool.read()
NOTES = [x["id"] for x in CASE["thing"] + CASE["question"]]
# By her chalk: the wiped line on the board, and the pink inside the lid.
CHALK = [["look", "board"], ["look", "board"], ["ask", "j2"], ["ask", "p4"], ["compare", "under", "j2"],
         ["ask", "j4"], ["look", "jar"], ["look", "jar"], ["look", "photo"], ["ask", "w8"]]
# By the hours: the rolls that never rose, and the coffee somebody made.
HOURS = [["ask", "w3"], ["ask", "j3"], ["ask", "p3"], ["compare", "p3", "w3"], ["ask", "p5"], ["look", "coffee"],
         ["compare", "coffee", "p5"], ["ask", "p6"], ["look", "station"], ["look", "photo"],
         ["look", "photo"], ["ask", "j6"]]


def played(*parts) -> "tool.Evening":
    return tool.Evening(CASE, [what for part in parts for what in part])


class TheText(unittest.TestCase):
    def test_what_was_asked_for(self):
        self.assertEqual((len(CASE["people"]), len(CASE["floor"]["rooms"])), (5, 3))
        self.assertGreaterEqual(len(CASE["end"]), 4)
        clues = {note for clue in CASE["clue"] for note in clue["notes"]}
        places = [t for t in CASE["thing"] if "at" in t]
        matters = {t.get("after", t["id"]) for t in CASE["thing"] if t["id"] in clues}
        self.assertGreaterEqual(len(matters), 4)
        self.assertGreaterEqual(len(places) - len(matters), 3)
        self.assertTrue(any({*clue["notes"]} <= {t["id"] for t in CASE["thing"]} for clue in CASE["clue"]))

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

    def test_answers_are_short_and_american(self):
        text = (tool.HERE / "case.toml").read_text(encoding="utf-8").lower()
        for word in ("till roll", "cupboard", "colour", "grey paste", "favourite", "neighbour", "whilst", "shop", "queue"):
            self.assertNotRegex(text, rf"\b{word}\b")
        for q in CASE["question"]:
            self.assertLessEqual(len(q["answer"].split()), 45, q["id"])

    def test_nobody_sounds_guiltier(self):
        """She is as brief as the others, and as calm."""
        said = {who: [q["answer"] for q in CASE["question"] if q["who"] == who] for who in CASE["people"]}
        length = {who: sum(len(a.split()) for a in some) / len(some) for who, some in said.items()}
        others = [length[who] for who in length if who != CASE["thief"]]
        self.assertTrue(min(others) - 3 <= length[CASE["thief"]] <= max(others) + 3, length)
        self.assertNotIn("!", "".join(said[CASE["thief"]]))


class TheFloor(unittest.TestCase):
    def test_everything_can_be_walked_to(self):
        floor = CASE["floor"]
        free = {(x, y) for r in floor["rooms"] + floor["doors"]
                for x in range(r["x"], r["x"] + r["w"]) for y in range(r["y"], r["y"] + r["h"])}
        solid = [f for f in floor["furniture"] if not f.get("wall")]
        solid += [t["at"] for t in CASE["thing"] if "at" in t and not t["at"].get("wall")]
        solid += [p | {"w": 1, "h": 1} for p in CASE["people"].values()]
        for s in solid:
            for x, y in itertools.product(range(s["x"], s["x"] + s["w"]), range(s["y"], s["y"] + s["h"])):
                free.discard((x, y))
        reached, edge = set(), [tuple(floor["start"])]
        self.assertIn(edge[0], free)
        while edge:
            at = edge.pop()
            if at in free and at not in reached:
                reached.add(at)
                edge += [(at[0] + 1, at[1]), (at[0] - 1, at[1]), (at[0], at[1] + 1), (at[0], at[1] - 1)]
        self.assertEqual(reached, free)  # no pocket to be stuck in
        for name, s in [(t["id"], t["at"]) for t in CASE["thing"] if "at" in t] + [
                (who, p | {"w": 1, "h": 1}) for who, p in CASE["people"].items()]:
            beside = {(x, y) for x in range(s["x"] - 1, s["x"] + s["w"] + 1) for y in range(s["y"] - 1, s["y"] + s["h"] + 1)}
            self.assertTrue(beside & reached, name)


class Playing(unittest.TestCase):
    def test_two_routes_reach_the_best_ending(self):
        for route, shown in ((CHALK, ["j4", "lid"]), (HOURS, ["p6", "station", "p3"])):
            game = played(route)
            self.assertGreaterEqual(CASE["ends"] - game.minute, 30)
            game.do("accuse", CASE["thief"], shown)
            self.assertEqual(game.ending, "home")
        self.assertLessEqual(len({tuple(x) for x in CHALK} & {tuple(x) for x in HOURS}), 1)

    def test_every_ending(self):
        self.assertEqual(self.ends(CHALK[:8], CASE["thief"], ["j4", "lid"]), "found")
        self.assertEqual(self.ends(CHALK, CASE["thief"], ["w8"]), "weak")
        self.assertEqual(self.ends(CHALK, CASE["thief"], []), "weak")
        self.assertEqual(self.ends(CHALK, "dex", ["j4", "lid"]), "wrong")
        game = played(CHALK)
        game.do("let go")
        self.assertEqual(game.ending, "nobody")
        for ending in CASE["end"]:
            game.ending, game.accused = ending, "dex"
            end = game.view()["ending"]
            self.assertTrue(end["happened"] and {c["found"] for c in end["clues"]} == {True, False})
            self.assertNotIn("{", json.dumps(end["text"]))

    @staticmethod
    def ends(route, who, shown):
        game = played(route)
        game.do("accuse", who, shown)
        return game.ending

    def test_one_kind_of_evidence_is_not_enough(self):
        everything = tool.Evening(CASE)
        everything.notes, everything.found = list(NOTES), [c["id"] for c in CASE["conflict"]]
        for shown in ({"under", "p4", "lid"}, {"under", "j2", "jar"}, {"p6", "station", "rolls"}, {"j4", "d4"}):
            self.assertTrue(tool.Evening(CASE).proves(shown), shown)  # sound without having compared
        for shown in ({"j4"}, {"under", "p6", "j2"}, {"lid", "jar", "board"}, {"rolls", "p3", "d4"},
                      {"w8", "photo2", "letter"}, {"w8", "letter", "j4"}):
            self.assertFalse(everything.proves(shown), shown)

    def test_time_passes_and_people_leave(self):
        game = played([["look", "cards"]] + CHALK + [["look", i] for i in ("pot", "mop", "pie", "jars", "coffee")])
        self.assertTrue(1140 <= game.minute < 1160, tool.clock(game.minute))
        self.assertFalse(game.here("dex"))
        with self.assertRaises(tool.NotPossible):
            game.do("ask", "d1")
        self.assertTrue(game.here("joan"))
        said = next(t["text"] for t in CASE["thing"] if t["id"] == "cards")
        for who, person in CASE["people"].items():
            if who != "walt":
                self.assertIn(f"{who.capitalize()} {tool.clock(person['leaves'])[:-3]}", said)

    def test_there_is_not_enough_time_for_everything(self):
        need = sum(CASE["minutes"]["look"] for _ in CASE["thing"]) + 3 * len(CASE["question"])
        self.assertGreater(need, 1.4 * (CASE["ends"] - CASE["starts"]))

    def test_at_eight_only_the_last_word_is_left(self):
        game = tool.Evening(CASE)
        while game.minute < CASE["ends"]:
            moves = game.moves()
            game.do(*(moves[0] if moves else ("compare", *game.notes[:2])))
        for what in (["look", "mop"], ["ask", "w1"], ["compare", *game.notes[:2]]):
            with self.assertRaises(tool.NotPossible):
                game.do(*what)
        self.assertTrue(all(p["here"] == (p["id"] == "walt") for p in game.view()["people"]))
        game.do("accuse", "joan", [])
        with self.assertRaises(tool.NotPossible):
            game.do("let go")

    def test_comparing(self):
        game = played(CHALK[:4])
        before = game.minute
        self.assertEqual(game.do("compare", "board", "p4")["new"], [])  # these two agree well enough
        self.assertEqual(game.minute, before + 5)
        self.assertEqual(game.do("compare", "j2", "under")["new"], ["joan"])
        self.assertTrue(game.do("compare", "under", "p4")["known"])
        self.assertEqual(game.minute, before + 10)
        for wrong in (("j2", "j2"), ("j2", "lid")):
            with self.assertRaises(tool.NotPossible):
                game.do("compare", *wrong)

    def test_the_page_is_told_only_what_was_found(self):
        game = played(CHALK[:3])
        sent = json.dumps(game.view())
        for x in CASE["thing"] + CASE["question"]:
            text = json.dumps(x.get("text") or x["answer"])[1:-1]
            self.assertEqual(text in sent, x["id"] in game.notes, x["id"])
        for word in ("thief", "conflict", "happened", "leaves", "needs"):
            self.assertNotIn(f'"{word}"', sent)
        for name in ("play.js", "draw.js", "page.html"):
            self.assertNotRegex((tool.HERE / name).read_text("utf-8"), r"(?i)\b(joan|priya|dex|owen|gladys)\b")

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
        return reply.status, json.loads(data) if "json" in reply.getheader("Content-Type") else data

    def do(self, *what, at=(200, 200)):
        return self.ask("POST", "/do", {"do": list(what) or None, "at": list(at)}, **{"X-Token": self.token})

    def test_it_goes_on_where_it_stopped(self):
        self.assertFalse(self.folder.exists())
        self.assertEqual(self.do("look", "board")[0], 200)
        self.assertEqual(self.do(at=(320.5, 190))[0], 200)  # only walked
        self.open()
        state = self.ask("GET", "/state")[1]
        self.assertEqual((state["at"], state["clock"], len(state["notes"])), ([320.5, 190], "6:04 PM", 1))

    def test_refusals_change_nothing(self):
        self.do("look", "board")
        kept = (self.folder / tool.FILE).read_text()
        for what in (("look", "lid"), ("look", "nothing"), ("ask", "j7"), ("ask", "x"), ("fly",), ("look",),
                     ("compare", "board", "lid"), ("accuse", "joan", ["lid"]), ("accuse", "joan", 3), ([],)):
            self.assertEqual(self.do(*what)[0], 400, what)
        self.assertEqual(self.do("look", "pot", at=(1e9, 0))[0], 400)
        self.token = "wrong"
        self.assertEqual(self.do("look", "pot")[0], 403)
        self.assertEqual(self.ask("GET", "/state", Host="elsewhere")[0], 403)
        self.assertEqual((self.folder / tool.FILE).read_text(), kept)

    def test_a_damaged_file_is_left_alone(self):
        self.folder.mkdir()
        for text in ("{", '{"done": [["ask", "j7"]], "at": null}', '{"done": 3, "at": null}', "[]"):
            (self.folder / tool.FILE).write_text(text)
            self.assertEqual(self.ask("GET", "/state")[0], 400)
            self.assertEqual(self.do("look", "board")[0], 400)
            self.assertEqual((self.folder / tool.FILE).read_text(), text)

    def test_conversation_portraits(self):
        self.assertIn(b'href="/conversation.css"', self.ask("GET", "/")[1])
        self.assertIn(b".cameo", self.ask("GET", "/conversation.css")[1])

    def test_only_its_own_files_are_served(self):
        for path in tool.FILES:
            self.assertEqual(self.ask("GET", path)[0], 200, path)
        for who in CASE["people"]:
            self.assertTrue(self.ask("GET", f"/face/{who}.png")[1].startswith(b"\x89PNG"))
        for path in ("/case.toml", "/face/x.png", "/../kitchen_case.py", "/SOLUTION.md"):
            self.assertEqual(self.ask("GET", path)[0], 404)

    def test_nothing_in_the_game_knows_about_it(self):
        for file in (ROOT / "src").rglob("*.py"):
            self.assertIsNone(re.search(r"kitchen_case|theft_case", file.read_text("utf-8")), file)


if __name__ == "__main__":
    unittest.main()
