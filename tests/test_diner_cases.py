"""The theft cases in the browser (tools/diner_cases.py): the room, asking, the notebook, naming, and what the browser is given."""
import contextlib
import http.client
import itertools
import json
import pathlib
import re
import tempfile
import threading
import unittest
import urllib.parse

from origin.engine import theft_proof
from origin.knowledge.player import open_read
from tests import test_library_room as first
from tests.test_diner_told import lived
import diner_told as told  # tests.test_diner_told has put tools/ on the path
import diner_cases as tool
import theft_report

# Where each room is, and how to tell its floor from the next one's
ROOMS = {"front": (600, 650), "kitchen": (1060, 640), "office": (845, 335), "storeroom": (895, 560), "outside": (1405, 782)}
# Feet in front of a thing and behind it
SIDES = {"kitchen table": ((1150, 705), (1215, 595)), "desk": ((640, 440), (770, 330)), "office door": ((575, 600), (590, 540)), "kitchen door": ((960, 780), (965, 720)),
         "storeroom door": ((1020, 640), (965, 600)), "back door": ((1405, 782), (1375, 715)), "counter": ((700, 800), (880, 740)), "fourth booth": ((770, 900), (890, 790)),
         "between the front and the kitchen": ((1050, 815), (1060, 680)), "between the office and the storeroom": ((895, 560), (845, 340)), "middle lamp": ((470, 700), (470, 600))}


class Served(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(temp.cleanup)
        cls.cases, seed = [], 401
        while len(cls.cases) < 3 or not cls.cases[0].buyer:  # worlds of their own, with many thefts
            path = pathlib.Path(temp.name) / f"{seed}.save"
            lived((path, seed))
            with contextlib.closing(open_read(path)) as conn:
                for number in told.playable(conn):
                    case = told.Told(conn, number)
                    case.caller, case.reason
                    cls.cases.insert(0 if case.buyer else len(cls.cases), case)
            seed += 1
        cls.cases = cls.cases[:3]

    def setUp(self):
        self.serving = tool.server(0, self.cases)
        self.addCleanup(self.serving.server_close)
        threading.Thread(target=self.serving.serve_forever, daemon=True).start()
        self.addCleanup(self.serving.shutdown)
        self.port = self.serving.server_address[1]

    def ask(self, path, body=None, **headers):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        self.addCleanup(conn.close)
        conn.request("GET" if body is None else "POST", path, None if body is None else urllib.parse.urlencode(body),
                     {"Origin": f"http://127.0.0.1:{self.port}"} | headers)
        reply = conn.getresponse()
        return reply.status, reply.read()

    def token(self):
        return re.search(r'data-token="([^"]+)"', self.ask("/")[1].decode())[1]


class WhichCases(unittest.TestCase):
    def test_the_first_worlds_with_a_case_and_the_newest_case_of_each(self):
        """Counted again by another way of proving. Not with the three cases Jay plays, so that a failure gives nothing away."""
        self.assertEqual((tool.FIRST, tool.CASES, tool.YEARS), (201, 3, 10))
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            got = [(int(path.stem), tool.opened(path).theft) for path in tool.chosen(pathlib.Path(folder), 401, 2)]
            wanted = []
            for seed in itertools.count(401):
                with contextlib.closing(open_read(pathlib.Path(folder) / f"{seed}.save")) as conn:
                    rows = conn.execute("SELECT t.id, t.noticed, t.seen_at, k.kind FROM theft t JOIN workplace_kind k USING (workplace_id) ORDER BY t.day, t.id").fetchall()
                    cases = [theft_proof.load(conn, number) for number, noticed, _, kind in rows if noticed is not None and kind == "diner"]
                    able = [(number, case) for (number, *_), case in zip([row for row in rows if row[1] is not None and row[3] == "diner"], cases)
                            if [who for who in case.paths if theft_report.tried(case, who)] == [case.thief]]
                if able:
                    wanted.append((seed, able[-1][0]))
                if len(wanted) == 2:
                    break
        self.assertEqual(got, wanted)


class TheServer(Served):
    def test_only_its_own_files(self):
        for path in tool.FILES:
            self.assertEqual(self.ask(path)[0], 200, path)
        for path in ("/library", "/library/game.js", "/library/art/library.png", "/room.toml", "/lines.toml", "/../diner_told.py", "/art/library.png"):
            self.assertEqual(self.ask(path)[0], 404, path)
        self.assertEqual(self.ask("/case", Host="example.com")[0], 403)
        self.assertNotIn("spot", json.loads(self.ask("/room")[1]))

    def test_a_request_needs_the_token_and_the_right_page(self):
        token = self.token()
        self.assertEqual(self.ask("/ask", {"who": 1})[0], 403)
        self.assertEqual(self.ask("/ask", {"token": token, "who": 1}, Origin="http://example.com")[0], 403)
        for body in ({"who": "x"}, {}, {"who": 99}):
            self.assertEqual(self.ask("/ask", {"token": token} | body)[0], 404)
        self.assertEqual(self.ask("/other", {"token": token, "who": 1})[0], 404)

    def test_an_error_never_tells_whether_there_is_a_buyer(self):
        token, buyer = self.token(), self.cases[0].number[self.cases[0].buyer]
        for path in ("/ask", "/name"):
            self.assertEqual(self.ask(path, {"token": token, "who": buyer}), self.ask(path, {"token": token, "who": 98}))

    def test_what_arrives_before_anybody_is_asked(self):
        """Not the thief, no true room, no reason, no answer: nothing but the facts of the case."""
        got, case = "".join(self.ask(path)[1].decode("utf-8") for path in ("/", "/room", "/case")), self.cases[0]
        data = json.loads(self.ask("/case")[1])
        self.assertEqual(set(data), {"case", "of", "place", "date", "hours", "today", "facts", "times", "people", "callers", "notebook", "recap"})
        self.assertNotRegex(got.split("<body")[0] + json.dumps(data), r"thief|reason|claimed|silent|talks|witness|buyer|taken")
        for answer in case._answers.values():
            for text in answer["said"]:
                self.assertNotIn(json.dumps(text)[1:-1], got)
        self.assertNotIn(case.full[case.buyer], got)
        self.assertEqual({key for one in data["people"] for key in one}, {"id", "name", "age", "work", "portrait", "outfit", "x", "y", "way"})
        self.assertEqual([one["id"] for one in data["people"]], list(range(1, len(data["people"]) + 1)))  # in order of names
        self.assertEqual([one["name"] for one in data["people"]], sorted(one["name"] for one in data["people"]))

    def test_the_next_case_comes_only_after_naming(self):
        token = self.token()
        self.assertEqual(self.ask("/next", {"token": token})[0], 404)
        for number in (1, 2, 3):
            self.assertEqual(json.loads(self.ask("/case")[1])["case"], number)
            state = json.loads(self.ask("/name", {"token": token, "who": 1})[1])["state"]
            self.assertIsNotNone(state["recap"])
            self.assertEqual(self.ask("/ask", {"token": token, "who": 1})[0], 409)
            self.assertEqual(self.ask("/name", {"token": token, "who": 2})[0], 409)
            self.assertEqual(self.ask("/next", {"token": token})[0], 200 if number < 3 else 404)

    def test_it_works_offline_and_gives_no_case_away(self):
        for file in (*tool.HERE.glob("*.*"), pathlib.Path(tool.__file__), pathlib.Path(told.__file__)):
            text = file.read_text("utf-8").replace("http://127.0.0.1", "").replace("http://localhost", "")
            self.assertNotRegex(text, r"https?://|SOLUTION|heron|kitchen_case|pottery", file)


class InTheBrowser(Served):
    size, until, key, press, click = (getattr(first.InTheBrowser, name) for name in ("size", "until", "key", "press", "click"))

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        acceptance = first.module("browser_acceptance")
        program = next((p for p in acceptance.BROWSERS if pathlib.Path(p).exists()), None)
        if not program:
            raise unittest.SkipTest("needs Edge or Chrome")
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(folder.cleanup)
        tools, _ = cls.enterClassContext(acceptance.browser(program, pathlib.Path(folder.name) / "profile"))
        cls.page = acceptance.Page(tools, pathlib.Path(folder.name))

    def setUp(self):
        super().setUp()
        self.size(1920, 1080)
        self.page.goto(f"http://127.0.0.1:{self.port}/")
        self.until("window.trial && trial.ready")

    def button(self, text, inside="document"):
        self.page.js(f"[...{inside}.querySelectorAll('button')].find(one => one.textContent.includes({json.dumps(text)})).click()")

    def test_every_room_can_be_reached_with_everybody_in_place(self):
        """Also with the most people who fit, one on every spot."""
        for full in (False, True):
            if full:
                spots = [[one["x"], one["y"]] for one in told.room()["spot"]]
                self.page.js(f"trial.staff.splice(0, 99, ...{json.dumps(spots)}.map(([x, y]) => ({{ me: {{ x, y, way: 0 }}, drawn: {{ show() {{}}, remove() {{}} }} }}))); 0")
            for name, (x, y) in ROOMS.items():
                if full and name in ("storeroom", "outside", "office"):
                    x, y = {"storeroom": (935, 590), "outside": (1380, 760), "office": (640, 455)}[name]
                far = self.page.js(f"""(() => {{ trial.paused = true; trial.place(690, 866); trial.go({x}, {y}); let n = 0; while (trial.path.length && n++ < 900) trial.tick(0.05);
                    return Math.hypot(trial.me.x - {x}, 2 * (trial.me.y - {y})); }})()""")
                self.assertLess(far, 12, (name, full))

    def test_she_never_leaves_the_floor(self):
        moved, wrong = self.page.js("""(() => { trial.paused = true; const wrong = [], { me, floor } = trial; let moved = 0;
            for (let y = 290; y < 940; y += 12) for (let x = 120; x < 1470; x += 24) if (floor.open(x, y)) for (let i = 0; i < 8; i++) { trial.place(x, y); const a = i * Math.PI / 4;
                for (let t = 0; t < 20; t++) { trial.move(Math.sin(a), Math.cos(a), 0.05); if (!floor.open(me.x, me.y)) { wrong.push([x, y, i]); break; } } moved += Math.hypot(me.x - x, me.y - y) > 1; }
            return [moved, wrong]; })()""")
        self.assertEqual(wrong, [])
        self.assertGreater(moved, 2000)

    def test_furniture_and_walls_are_in_the_way(self):
        for name, (x, y) in {"booth": (200, 640), "counter": (720, 690), "stool": (645, 715), "table in the kitchen": (1180, 670), "desk": (690, 370), "stove": (1300, 590), "shelves": (780, 480),
                             "wall of the kitchen": (1100, 740), "outside": (300, 800), "pillar": (614, 866), "trash cans": (1480, 730)}.items():
            self.assertFalse(self.page.js(f"trial.floor.open({x}, {y})"), name)

    def test_who_is_in_front(self):
        for name, (front, back) in SIDES.items():
            self.assertFalse(self.page.js(f"trial.behind({json.dumps(name)}, {front[0]}, {front[1]})"), name)
            self.assertTrue(self.page.js(f"trial.behind({json.dumps(name)}, {back[0]}, {back[1]})"), name)

    def test_nobody_overlaps_or_blocks_a_doorway(self):
        spots = told.room()["spot"]
        for n, one in enumerate(spots):
            self.assertTrue(self.page.js(f"trial.floor.open({one['x']}, {one['y']})"), one)
            for other in spots[:n]:
                self.assertTrue(abs(one["x"] - other["x"]) >= 58 or abs(one["y"] - other["y"]) >= 155, (one, other))
            for x, y in ((578, 590), (960, 770), (985, 640), (1405, 750), (690, 880)):  # the four doors and the entrance
                self.assertGreater(((one["x"] - x) ** 2 + 4 * (one["y"] - y) ** 2) ** 0.5, 48, (one, x))

    def test_one_click_on_a_person_asks_and_fills_their_row(self):
        case = self.cases[0]
        who = next(one for one in case.people if case.answer(one["id"])["cells"])
        answer = case.answer(who["id"])
        self.click(who["x"], who["y"] - 60)
        self.until("!!document.querySelector('#talk blockquote')")
        text = self.page.js("document.getElementById('talk').innerText")
        for part in (who["name"], who["work"], f"“{' '.join(answer['said'])}”"):
            self.assertIn(part, text)
        self.press("Escape")
        self.press("KeyN")
        rows = self.page.js("[...document.querySelectorAll('#book tbody tr')].map(row => [...row.cells].map(one => one.textContent))")
        self.assertEqual(rows, [[who["name"], *(f"{cell['room']}, " + (f"with {', '.join(cell['with'])}" if cell["with"] else "no coworkers") for cell in answer["cells"])]])
        self.assertNotIn("alone", self.page.js("document.getElementById('book').innerText"))

    def test_a_whole_case_with_the_mouse_and_the_keyboard(self):
        case = self.cases[0]
        for one in case.people:
            self.page.js(f"trial.place({one['x']}, {one['y'] + 22})" if self.page.js(f"trial.floor.open({one['x']}, {one['y'] + 22})") else f"trial.place({one['x'] - 40}, {one['y']})")
            self.press("KeyE")
            self.until("!!document.querySelector('#talk blockquote')")
            self.assertIn(one["name"], self.page.js("document.getElementById('talk').innerText"))
            self.press("Escape")
        self.press("KeyN")
        book = self.page.js("document.getElementById('book').innerText")
        silent = [one for one in case.people if not case.answer(one["id"])["cells"]]
        self.assertEqual(book.count("Did not say"), len(silent))
        self.assertIn(f"Ask {case.full[case.buyer]}", book)
        self.button("Ask ", "document.getElementById('book')")
        self.until("!!document.querySelector('#talk blockquote')")
        self.press("Escape")
        self.button("Name someone")
        guess = next(one for one in case.people if one["id"] != case.number[case.thief])
        self.button(guess["name"], "document.getElementById('name')")
        self.button(f"Name {guess['name']}", "document.querySelector('#name footer')")
        self.until("!document.getElementById('recap').hidden")
        recap = self.page.js("document.getElementById('recap').innerText")
        self.assertIn(f"No. It was {case.full[case.thief]}, not {guess['name']}.", recap)
        self.button("Next case")
        self.until("trial.state.case === 2 && document.getElementById('recap').hidden")
        self.assertEqual(self.page.js("trial.staff.map(one => one.name)"), [one["name"] for one in self.cases[1].people])
        self.assertEqual(self.page.js("trial.state.notebook.length"), 0)

    def test_it_is_still_there_after_loading_again(self):
        who = self.cases[0].people[0]
        self.assertEqual(self.ask("/ask", {"token": self.token(), "who": who["id"]})[0], 200)
        self.page.goto(f"http://127.0.0.1:{self.port}/")
        self.until("window.trial && trial.ready")
        self.assertEqual(self.page.js("trial.state.notebook.map(row => row.id)"), [who["id"]])

    def test_nothing_is_fetched_from_elsewhere(self):
        asked = [e["params"]["request"]["url"] for e in self.page.tools.events if e.get("method") == "Network.requestWillBeSent"]
        self.assertTrue(asked)
        self.assertEqual([url for url in asked if not url.startswith(("http://127.0.0.1:", "blob:", "data:"))], [])


del Served  # only the two above are run


if __name__ == "__main__":
    unittest.main()
