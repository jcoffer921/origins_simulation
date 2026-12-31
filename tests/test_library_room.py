"""The library trial (tools/library_room.py): one painted room at a slanted angle, to walk around in."""
import http.client
import importlib.util
import json
import pathlib
import re
import struct
import tempfile
import threading
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
HERE = ROOT / "tools" / "library_room"


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    found = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(found)
    return found


tool = module("library_room")


def served():
    serving = tool.server(0)
    threading.Thread(target=serving.serve_forever, daemon=True).start()
    return serving


# Feet in front of a thing and behind it. The same height can be in front of one end and behind the other.
SIDES = {
    "display wall": (((730, 530), (900, 590)), ((760, 440), (900, 470), (1020, 545))),
    "photo table": (((760, 670), (690, 650)), ((800, 580), (900, 610))),
    "reading table": (((360, 610), (510, 600)), ((455, 465), (545, 520))),
    "left armchair": (((235, 650),), ((280, 610),)),
    "right armchair": (((440, 715),), ((460, 630),)),
    "round table": (((355, 702),), ((365, 640),)),
    "left front bookcase": (((690, 890),), ((520, 720), (610, 760))),
    "right front bookcase": (((925, 870),), ((985, 790), (1130, 735), (1180, 700))),
    "desk": (((1180, 610), (1390, 625)), ((1215, 470), (1290, 490))),
    "returns cart": (((1470, 632),), ()),
}


class TheTrial(unittest.TestCase):
    def setUp(self):
        serving = served()
        self.addCleanup(serving.server_close)
        self.addCleanup(serving.shutdown)
        self.port = serving.server_address[1]

    def ask(self, path, how="GET", **headers):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        self.addCleanup(conn.close)
        conn.request(how, path, headers=headers)
        reply = conn.getresponse()
        return reply.status, reply.read()

    def test_only_its_own_files_are_served(self):
        self.assertIn("EXAMPLE", self.ask("/")[1].decode())
        for path in tool.FILES:
            self.assertEqual(self.ask(path)[0], 200, path)
        self.assertEqual(json.loads(self.ask("/library")[1]), tool.read())
        for path in ("/library.toml", "/../library_room.py", "/case.toml", "/SOLUTION.md"):
            self.assertEqual(self.ask(path)[0], 404, path)
        self.assertEqual(self.ask("/", Host="example.com")[0], 403)
        self.assertEqual(self.ask("/", how="POST")[0], 501)  # nothing can be sent or kept

    def test_it_stands_apart_and_works_offline(self):
        for file in [ROOT / "tools" / "library_room.py", *(p for p in HERE.iterdir() if p.is_file())]:
            text = file.read_text("utf-8")
            self.assertNotRegex(text, r"case\.toml|SOLUTION|_case|pottery|three", file)
            self.assertNotRegex(text.replace("http://127.0.0.1", ""), r"https?://", file)
        for file in [*(ROOT / "src").rglob("*.py"), *(ROOT / "src").rglob("*.js"), *(ROOT / "tools").glob("*_case.py"), *(ROOT / "tools").glob("*_case/*.js")]:
            self.assertNotIn("library_room", file.read_text("utf-8"), file)

    def test_the_picture(self):
        room = tool.read()
        self.assertEqual(struct.unpack(">II", (HERE / "art" / "library.png").read_bytes()[16:24]), (room["width"], room["height"]))


class InTheBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        acceptance = module("browser_acceptance")
        program = next((p for p in acceptance.BROWSERS if pathlib.Path(p).exists()), None)
        if not program:
            raise unittest.SkipTest("needs Edge or Chrome")
        cls.serving = served()
        cls.addClassCleanup(cls.serving.server_close)
        cls.addClassCleanup(cls.serving.shutdown)
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(folder.cleanup)
        tools, _ = cls.enterClassContext(acceptance.browser(program, pathlib.Path(folder.name) / "profile"))
        cls.page = acceptance.Page(tools, pathlib.Path(folder.name))

    def setUp(self):
        self.size(1920, 1080)
        self.page.goto(f"http://127.0.0.1:{self.serving.server_address[1]}/")
        self.until("window.trial && trial.ready")

    def size(self, wide, high):
        self.page.tools.call("Emulation.setDeviceMetricsOverride", width=wide, height=high, deviceScaleFactor=1, mobile=False)

    def until(self, what, seconds=20):
        limit = time.monotonic() + seconds
        while not self.page.js(what):
            self.assertLess(time.monotonic(), limit, what)
            time.sleep(0.03)

    def key(self, code, down=True):
        self.page.tools.call("Input.dispatchKeyEvent", type="keyDown" if down else "keyUp", code=code, key=code)

    def press(self, code):
        self.key(code)
        self.key(code, False)

    def wheel(self, delta):
        self.page.tools.call("Input.dispatchMouseEvent", type="mouseWheel", x=900, y=500, deltaX=0, deltaY=delta)

    def click(self, x, y):
        x, y = self.page.js(f"trial.toScreen({x}, {y})")
        for kind in ("mousePressed", "mouseReleased"):
            self.page.tools.call("Input.dispatchMouseEvent", type=kind, x=x, y=y, button="left", clickCount=1)

    # --- Blocking ---

    def test_wasd_moves_her_on_the_screen(self):
        for code, across, down in (("KeyW", 0, -1), ("KeyS", 0, 1), ("KeyA", -1, 0), ("KeyD", 1, 0)):
            self.page.js("trial.place(1010, 650)")
            self.key(code)
            self.until("Math.hypot(trial.me.x - 1010, trial.me.y - 650) > 15")
            self.key(code, False)
            x, y = self.page.js("[trial.me.x - 1010, trial.me.y - 650]")
            self.assertEqual([(x > 1) - (x < -1), (y > 1) - (y < -1)], [across, down], code)

    def test_furniture_walls_and_people_are_in_the_way(self):
        blocked = {"display wall": (860, 530), "photo table": (800, 645), "reading table": (420, 540), "grandfather": (360, 510), "left armchair": (295, 645),
                   "right armchair": (438, 670), "round table": (358, 678), "left front bookcase": (560, 785), "right front bookcase": (1090, 800), "desk": (1300, 580),
                   "boy at the desk": (1250, 600), "librarian": (1365, 515), "returns cart": (1505, 600), "ladder": (277, 477), "left flowers": (620, 843), "right flowers": (795, 880),
                   "left pillar": (575, 866), "right pillar": (836, 900), "low bookcase": (150, 575), "left window seat": (560, 330), "right window seat": (1100, 330), "outside": (300, 760)}
        for name, (x, y) in blocked.items():
            self.assertFalse(self.page.js(f"trial.floor.open({x}, {y})"), name)

    def test_she_never_gets_into_anything(self):
        """From everywhere, in sixteen directions, also with a slow computer."""
        moved, wrong = self.page.js("""(() => { trial.paused = true; const wrong = [], { me, floor } = trial; let moved = 0;
            for (const [x, y] of trial.places(24)) for (let i = 0; i < 16; i++) { trial.place(x, y); const a = i * Math.PI / 8;
                for (let t = 0; t < 40; t++) { trial.move(Math.sin(a), Math.cos(a), 0.05); if (!floor.open(me.x, me.y)) { wrong.push([x, y, i]); break; } }
                moved += Math.hypot(me.x - x, me.y - y) > 1; }
            return [moved, wrong]; })()""")
        self.assertEqual(wrong, [])
        self.assertGreater(moved, 5000)

    def test_she_slides_along_the_slanted_lines(self):
        """Straight up against the front of the display wall, and straight down against the back of a bookcase."""
        for start, down, slope in (((860, 580), -1, 0.37), ((1090, 740), 1, -0.48)):
            x, y = self.page.js(f"(() => {{ trial.paused = true; trial.place{start}; for (let t = 0; t < 8; t++) trial.move(0, {down}, 0.05); const a = [trial.me.x, trial.me.y]; for (let t = 0; t < 6; t++) trial.move(0, {down}, 0.05); return [trial.me.x - a[0], trial.me.y - a[1]]; }})()")
            self.assertGreater(abs(x), 15)
            self.assertAlmostEqual(y / x, slope, 1)

    # --- Reaching places ---

    def test_a_click_takes_her_there(self):
        for x, y in ((760, 440), (1290, 490), (540, 480), (690, 890), (1100, 640)):
            self.click(x, y)
            self.until(f"Math.hypot(trial.me.x - {x}, trial.me.y - {y}) < 3")

    def test_she_reaches_every_open_place_from_the_door(self):
        self.reaches(740, 780)

    def test_she_reaches_every_open_place_from_behind_the_desk(self):
        self.reaches(1290, 490)

    def test_she_reaches_every_open_place_from_the_reading_corner(self):
        self.reaches(330, 480)

    def reaches(self, x, y):
        """The whole open floor hangs together, and every place on it can be walked to, in a straight try and without stopping short."""
        reached, lost, cut = self.page.js("""(() => { trial.paused = true; const all = trial.places(16), lost = [];
            const from = [X, Y]; for (const to of all) { trial.place(...from); trial.go(...to); for (let t = 0; t < 400 && trial.path.length; t++) trial.walk(0.05);
                if (Math.hypot(trial.me.x - to[0], trial.me.y - to[1]) > 2) lost.push([from, to, trial.me.x, trial.me.y]); }
            return [all.length, lost, trial.floor.cut]; })()""".replace("[X, Y]", f"[{x}, {y}]"))
        self.assertGreater(reached, 900)
        self.assertEqual(lost, [])
        self.assertLess(cut, 0.02)  # corners too narrow to get into, as a part of the floor

    def test_the_places_that_matter_are_open(self):
        for x, y in ((760, 440), (900, 470), (830, 565), (1290, 490), (455, 465), (310, 490), (1440, 640), (690, 890), (740, 780), (1130, 735), (520, 720)):
            self.assertTrue(self.page.js(f"trial.floor.open({x}, {y})"), (x, y))

    # --- In front and behind ---

    PIXELS = """((x, y) => { trial.paused = true; trial.place(x, y); trial.settle(); const { scene, picture } = trial, big = trial.room.maya, box = [Math.round(x) - 16 * big, Math.round(y) - 46 * big, 32 * big, 48 * big];
      const read = draw => { draw(); return scene.getContext("2d").getImageData(...box).data; }, bare = read(() => trial.compose(false)), alone = read(() => trial.compose(true, false)), now = read(() => trial.compose());
      let whole = 0, seen = 0, thin = 0; for (let i = 0; i < now.length; i += 4) { const far = (a, b) => Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]);
        const own = far(alone, bare); if (own < 24) continue; whole++; const left = far(now, bare) / own; if (left > 0.9) seen++; if (left > 0.3) thin++; }
      return { whole, seen: seen / whole, thin: thin / whole }; })"""

    def test_in_front_and_behind(self):
        for name, (front, behind) in SIDES.items():
            for at in front:
                self.assertTrue(self.page.js(f"trial.floor.open{at}"), (name, at))
                self.assertFalse(self.page.js(f"trial.behind('{name}', {at[0]}, {at[1]})"), (name, at))
            for at in behind:
                self.assertTrue(self.page.js(f"trial.floor.open{at}"), (name, at))
                self.assertTrue(self.page.js(f"trial.behind('{name}', {at[0]}, {at[1]})"), (name, at))
                self.assertLess(self.page.js(f"({self.PIXELS}){at}")["seen"], 1, (name, at))
        for at in ((690, 545), (760, 670), (1440, 640)):  # nothing is painted over her
            self.assertEqual(self.page.js(f"({self.PIXELS}){at}")["seen"], 1, at)

    def test_the_line_between_front_and_behind_slopes(self):
        """At one and the same height she is in front of the left end of the wall and behind its right end."""
        self.assertEqual(self.page.js("[trial.behind('display wall', 720, 545), trial.behind('display wall', 1035, 545)]"), [False, True])

    def test_never_fully_hidden(self):
        """At every open place. What hides her fades, and at least half of her is seen, whole or shining through."""
        least = self.page.js(f"(() => {{ let least = [2]; for (const at of trial.places(14)) {{ const {{ thin }} = ({self.PIXELS})(...at); if (thin < least[0]) least = [thin, at]; }} return least; }})()")
        print("\nleast of Maya seen:", least)
        self.assertGreater(least[0], 0.5)

    def test_it_fades_and_returns(self):
        wall = "trial.things.find(t => t.name === 'display wall').opacity"
        self.page.js("trial.place(860, 470)")
        self.until(f"{wall} < 0.5")
        self.page.js("trial.place(860, 590)")
        self.until(f"{wall} === 1")

    def test_what_hides_only_her_legs_stays_solid(self):
        for name, x, y in (("left armchair", 280, 610), ("photo table", 850, 560)):
            self.assertEqual(self.page.js(f"trial.paused = true; trial.place(330, 480); trial.settle(); trial.place({x}, {y}); trial.settle(); trial.things.find(t => t.name === '{name}').opacity"), 1, name)

    # --- The picture ---

    def test_the_painted_player_and_the_label_are_covered(self):
        """None of the marker's mint, the sweater's yellow or the label's dark blue is left where they were."""
        left = self.page.js("""(() => { trial.paused = true; trial.compose(false); const g = trial.scene.getContext("2d"), here = () => { const count = (x, y, w, h, is) => { const d = g.getImageData(x, y, w, h).data; let n = 0; for (let i = 0; i < d.length; i += 4) n += is(d[i], d[i + 1], d[i + 2]); return n; };
            return [count(714, 504, 28, 24, (r, g, b) => g > r + 30 && b > r), count(698, 560, 50, 55, (r, g, b) => r > 200 && g > 130 && b < 40), count(757, 474, 175, 42, (r, g, b) => b > r + 18), count(705, 608, 50, 66, (r, g, b) => b > r + 18)]; }, now = here(); g.drawImage(trial.painted, 0, 0); return [now, here()]; })()""")
        now, before = left
        self.assertTrue(all(n > 100 for n in before), before)  # it would notice them
        self.assertEqual(now, [0, 0, 0, 0])

    def test_the_wheel_goes_closer_and_follows_her(self):
        whole = self.page.js("trial.view()")
        self.assertLessEqual(whole["wide"] * whole["scale"], 1920)
        self.assertGreaterEqual(whole["wide"], 1672)
        self.wheel(-100)
        self.until("trial.view().scale === 2")
        for x, y in ((500, 640), (1100, 640)):
            self.page.js(f"trial.place({x}, {y})")
            self.until(f"(() => {{ const [a, b] = trial.toScreen({x}, {y}); return a > 500 && a < 1420 && b > 200 && b < 1000; }})()")
        self.wheel(100)
        self.until(f"trial.view().scale === {whole['scale']}")

    def test_pixels_stay_sharp(self):
        """Close up, every pixel of the picture is a whole square of screen pixels."""
        self.wheel(-100)
        self.until("trial.view().scale === 2")
        self.assertEqual(self.page.js("""(() => { trial.paused = true; trial.draw(); const c = document.getElementById("room"), v = trial.view(), x0 = (2 - v.left % 2) % 2 + 400, y0 = (2 - v.top % 2) % 2 + 400, d = c.getContext("2d").getImageData(x0, y0, 400, 200).data; let odd = 0;
            for (let y = 0; y < 200; y += 2) for (let x = 0; x < 400; x += 2) { const i = (y * 400 + x) * 4; for (const j of [i + 4, i + 1600, i + 1604]) odd += d[i] !== d[j] || d[i + 1] !== d[j + 1] || d[i + 2] !== d[j + 2]; } return [odd, c.width === innerWidth * devicePixelRatio]; })()"""), [0, True])

    # --- The photo table ---

    def test_e_opens_the_panel_and_esc_closes_it(self):
        shut = "document.getElementById('photos').hidden"
        self.page.js("trial.place(1100, 640)")
        self.press("KeyE")
        self.assertTrue(self.page.js(shut))  # too far away
        self.page.js("trial.place(760, 670)")
        self.press("KeyE")
        self.assertFalse(self.page.js(shut))
        self.key("KeyD")
        time.sleep(0.3)
        self.key("KeyD", False)
        self.assertEqual(self.page.js("[trial.me.x, trial.me.y]"), [760, 670])  # she stays where she is
        self.press("Escape")
        self.assertTrue(self.page.js(shut))

    def test_the_page_makes_no_mistakes(self):
        time.sleep(0.5)
        self.page.js("0")
        bad = [e for e in self.page.tools.events if e.get("method") == "Runtime.exceptionThrown" or e.get("method") == "Log.entryAdded" and e["params"]["entry"]["level"] in ("error", "warning")]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
