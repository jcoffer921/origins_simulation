"""The walking trial (tools/pottery_walk.py): the pottery without a mystery. Four people who walk for a reason."""
import http.client
import importlib.util
import json
import pathlib
import re
import tempfile
import threading
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    found = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(found)
    return found


tool = module("pottery_walk")
ROOM = tool.read()


class TheTrial(unittest.TestCase):
    def setUp(self):
        self.serving = tool.server(0)
        threading.Thread(target=self.serving.serve_forever, daemon=True).start()
        self.addCleanup(self.serving.server_close)
        self.addCleanup(self.serving.shutdown)
        self.port = self.serving.server_address[1]

    def ask(self, path, how="GET", **headers):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        self.addCleanup(conn.close)
        conn.request(how, path, headers=headers)
        reply = conn.getresponse()
        return reply.status, reply.read()

    def test_the_room(self):
        self.assertEqual(sorted(ROOM["people"]), ["edith", "imani", "nora", "theo"])
        for person in ROOM["people"].values():
            self.assertLessEqual(len(person["line"]), 90)
            self.assertNotRegex(person["line"], r"(?i)vase|heron|stole|theft|steal")
        self.assertEqual(json.loads(self.ask("/room")[1]), ROOM)

    def test_only_its_own_files_are_served(self):
        for path in ("/", "/figures.js", "/people.js", "/room.js", "/music.js", "/style.css", "/art/room-empty.webp", "/art/maya.png"):
            self.assertEqual(self.ask(path)[0], 200, path)
        for path in ("/room.toml", "/art/room-people.webp", "/case.toml", "/../pottery_walk.py", "/SOLUTION.md"):
            self.assertEqual(self.ask(path)[0], 404, path)
        self.assertEqual(self.ask("/", Host="example.com")[0], 403)
        self.assertEqual(self.ask("/", how="POST")[0], 501)  # nothing can be sent or kept

    def test_it_stands_apart(self):
        """It borrows two pictures from The Heron Vase, and nothing of its case. Nothing else knows about it."""
        for file in [ROOT / "tools" / "pottery_walk.py", *(ROOT / "tools" / "pottery_walk").iterdir()]:
            self.assertNotRegex(file.read_text("utf-8"), r"case\.toml|SOLUTION|kitchen_case", file)
        for file in [*(ROOT / "src").rglob("*.py"), *(ROOT / "tools").glob("*_case.py"), *(ROOT / "tools").glob("*_case/*.js")]:
            self.assertIsNone(re.search("pottery_walk", file.read_text("utf-8")), file)


# Ten minutes, as fast as the browser can. What came of it, with the player standing at `at`.
WATCH = """(at, minutes = 10, calm = false) => { const c = new Crowd(room), spots = {}, most = { walking: 0, door: 0, still: 0 }, idle = {}, was = {};
  const doors = {}; let furniture = 0, inside = 0;
  for (let t = 0; t < minutes * 600; t++) { c.step(0.1, { x: at[0], y: at[1] }, calm); let walking = 0;
    for (const p of c.people) { const key = p.x + "," + p.y, moved = was[p.id] !== key; was[p.id] = key; walking += p.moving;
      if (!c.open(p.x, p.y)) furniture++;
      // In the first minute somebody may still be where the test has put the player
      if (t > 600 && !p.moving && Math.abs(p.x - at[0]) < 30 && Math.abs(p.y - at[1]) < 12) inside++;
      doors[p.id] = !p.moving && c.doorway(p.x, p.y) ? (doors[p.id] || 0) + 1 : 0; most.door = Math.max(most.door, doors[p.id]);
      idle[p.id] = moved ? 0 : (idle[p.id] || 0) + 1; if (t > 600) most.still = Math.max(most.still, idle[p.id]);
      if (p.doing) (spots[p.id] ||= {})[p.doing] = Math.max((spots[p.id] || {})[p.doing] || 0, 0) + 0.1; }
    most.walking = Math.max(most.walking, walking); }
  return { most, furniture, inside, spots, errands: Object.fromEntries(c.people.map(p => [p.id, p.errands])) }; }"""


class Walking(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        acceptance = module("browser_acceptance")
        program = next((p for p in acceptance.BROWSERS if pathlib.Path(p).exists()), None)
        if not program:
            raise unittest.SkipTest("needs Edge or Chrome")
        cls.serving = tool.server(0)
        threading.Thread(target=cls.serving.serve_forever, daemon=True).start()
        cls.addClassCleanup(cls.serving.server_close)
        cls.addClassCleanup(cls.serving.shutdown)
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(folder.cleanup)
        tools, _ = cls.enterClassContext(acceptance.browser(program, pathlib.Path(folder.name) / "profile"))
        cls.page = acceptance.Page(tools, pathlib.Path(folder.name))

    def setUp(self):
        self.page.tools.call("Emulation.setEmulatedMedia", features=[])
        self.page.goto(f"http://127.0.0.1:{self.serving.server_address[1]}/")
        self.until("window.ready === true")

    def until(self, what, seconds=30):
        limit = time.monotonic() + seconds
        while not self.page.js(what):
            self.assertLess(time.monotonic(), limit, what)
            time.sleep(0.05)

    def test_figures(self):
        """The same size as the player, whole pixels, and all different from each other."""
        seen = self.page.js("""Object.fromEntries(Object.entries(figures).map(([who, c]) => {
            const d = c.getContext("2d").getImageData(0, 0, c.width, c.height).data; let hash = 7, soft = 0;
            for (let i = 0; i < d.length; i++) { hash = (hash * 31 + d[i]) % 1000003; if (i % 4 === 3 && d[i] && d[i] < 255) soft++; }
            return [who, [c.width, c.height, soft, hash]]; }))""")
        self.assertEqual(sorted(seen), ["edith", "imani", "nora", "theo"])
        self.assertEqual({tuple(one[:3]) for one in seen.values()}, {(160, 192, 0)})
        self.assertEqual(len({one[3] for one in seen.values()}), 4)

    def test_they_really_move_on_the_page(self):
        places = "JSON.stringify(crowd.people.map(p => [p.x, p.y]))"
        before = self.page.js(places)
        self.until(f"{places} !== {json.dumps(before)}", 15)

    def test_ten_minutes(self):
        """Everybody does every errand, equally often, and at most two walk at once."""
        seen = self.page.js(f"({WATCH})([810, 800])")
        for who, person in ROOM["people"].items():
            self.assertEqual(set(seen["spots"][who]), {one["what"] for one in person["errand"]})
            self.assertEqual(len(person["errand"]), 3)
        counts = list(seen["errands"].values())
        self.assertLessEqual(max(counts) - min(counts), 1)
        self.assertGreaterEqual(min(counts), 17)  # about every 30 seconds
        self.fine(seen)

    def fine(self, seen, at=None):
        self.assertLessEqual(seen["most"]["walking"], 2, at)
        self.assertEqual(seen["furniture"], 0, at)
        self.assertEqual(seen["most"]["door"], 0, at)
        self.assertLess(seen["most"]["still"], 600, at)  # a minute without a step is stuck
        self.assertEqual(seen["inside"], 0, at)

    def test_nobody_gets_stuck_wherever_the_player_stands(self):
        """At every place somebody goes to, in both doorways, and on a grid over the whole floor."""
        spots = [spot["at"] for p in ROOM["people"].values() for spot in (p, *p["errand"])]
        grid = self.page.js("""(() => { const c = new Crowd(room), out = []; for (let y = 440; y < 930; y += 40) for (let x = 40; x < 1650; x += 60) if (c.open(x, y)) out.push([x, y]); return out; })()""")
        doors = [[x + w // 2, y + h // 2 + 6] for x, y, w, h in ROOM["doors"]]
        self.assertGreater(len(grid), 80)
        for at in spots + doors + grid:
            seen = self.page.js(f"({WATCH})({json.dumps(at)})")
            self.fine(seen, at)
            self.assertGreaterEqual(min(seen["errands"].values()), 16, at)

    def test_reduced_motion(self):
        seen = self.page.js(f"({WATCH})([810, 800], 3, true)")
        self.assertEqual((seen["most"]["walking"], set(seen["errands"].values())), (0, {0}))
        # and those who are out when it is switched on go back to their work
        self.assertTrue(self.page.js("""(() => { const c = new Crowd(room), me = { x: 810, y: 800 }; for (let i = 0; i < 100; i++) c.step(0.1, me, false);
            for (let i = 0; i < 600; i++) c.step(0.1, me, true); return c.people.every(p => p.x === p.home.at[0] && p.y === p.home.at[1]); })()"""))

    def test_a_click_makes_them_wait_and_talk(self):
        """Whoever is on their way stops, waits for the player, says the line and finishes the errand."""
        self.until("crowd.people.some(p => p.moving && !crowd.doorway(p.x, p.y))")
        who = self.page.js("""(() => { const p = crowd.people.find(p => p.moving && !crowd.doorway(p.x, p.y)), r = canvas.getBoundingClientRect(), k = r.width / room.width;
            canvas.dispatchEvent(new PointerEvent("pointerdown", { clientX: r.left + p.x * k, clientY: r.top + (p.y - 90) * k, bubbles: true })); return p.id; })()""")
        self.until(f"speaking && speaking.id === '{who}'")
        self.assertEqual(self.page.js("document.getElementById('said').textContent"), f"{ROOM['people'][who]['name']}: {ROOM['people'][who]['line']}")
        self.assertFalse(self.page.js(f"crowd.people.find(p => p.id === '{who}').moving"))
        before = self.page.js(f"crowd.people.find(p => p.id === '{who}').errands")
        self.until("!speaking")
        self.page.js("for (let i = 0; i < 1200; i++) crowd.step(0.05, me, false)")  # a minute, at once
        self.assertGreater(self.page.js(f"crowd.people.find(p => p.id === '{who}').errands"), before)

    def test_everybody_can_be_reached_from_everywhere(self):
        """A click brings the player to anybody before they stop waiting, wherever both of them are."""
        lost = self.page.js("""(() => { const lost = []; let n = 0;
            for (let y = 440; y < 930; y += 60) for (let x = 40; x < 1650; x += 90) { if (!crowd.open(x, y)) continue;
              for (let i = 0; i < 4; i++) { crowd = new Crowd(room); speaking = goal = null; path = []; me.x = x; me.y = y;
                for (let t = 0; t < 200 + n * 37 % 900; t++) crowd.step(0.05, me, false);
                const p = crowd.people[i]; if (far(p) < 40) continue; n++; toward(p); let t = 0;
                while (speaking !== p && t++ < 240) { step(0.05); crowd.step(0.05, me, false); follow(); }
                if (speaking !== p) lost.push([x, y, p.id, Math.round(p.x), Math.round(p.y), Math.round(me.x), Math.round(me.y)]); } }
            return { n, lost }; })()""")
        self.assertGreater(lost["n"], 200)
        self.assertEqual(lost["lost"], [])

    def test_the_player_is_never_blocked(self):
        """Whoever walks can be walked through. Somebody who stops on the player does not hold them."""
        self.assertEqual(self.page.js("""(() => { const c = new Crowd(room), p = c.people[0]; p.moving = true; const through = c.free(p.x + 5, p.y, p);
            p.moving = false; return [through, c.free(p.x + 5, p.y, { x: 0, y: 0 }), c.free(p.x + 5, p.y, p)]; })()"""), [True, False, True])


if __name__ == "__main__":
    unittest.main()
