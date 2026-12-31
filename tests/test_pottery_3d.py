"""The 3D trial (tools/pottery_3d.py): the pottery room without a mystery, seen from above and behind Maya."""
import hashlib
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
HERE = ROOT / "tools" / "pottery_3d"


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    found = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(found)
    return found


tool = module("pottery_3d")
ROOM = tool.read()


def served():
    serving = tool.server(0)
    threading.Thread(target=serving.serve_forever, daemon=True).start()
    return serving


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
        page = self.ask("/")[1].decode()
        self.assertIn("EXAMPLE", page)
        for path in re.findall(r'(?:src|href)="([^"]+)"', page):
            self.assertEqual(self.ask(path)[0], 200, path)
        self.assertEqual(json.loads(self.ask("/room")[1]), ROOM)
        for path in ("/room.toml", "/../pottery_3d.py", "/three/VERSION.txt", "/case.toml", "/SOLUTION.md"):
            self.assertEqual(self.ask(path)[0], 404, path)
        self.assertEqual(self.ask("/", Host="example.com")[0], 403)
        self.assertEqual(self.ask("/", how="POST")[0], 501)  # nothing can be sent or kept

    def test_it_stands_apart_and_works_offline(self):
        own = [ROOT / "tools" / "pottery_3d.py", *(p for p in HERE.iterdir() if p.is_file())]
        for file in own:
            text = file.read_text("utf-8")
            self.assertNotRegex(text, r"case\.toml|SOLUTION|kitchen_case|heron_case|pottery_walk", file)
            self.assertNotRegex(text.replace("http://127.0.0.1", ""), r"https?://", file)
        for file in [*(ROOT / "src").rglob("*.py"), *(ROOT / "src").rglob("*.js"), *(ROOT / "tools").glob("*_case.py"),
                     *(ROOT / "tools").glob("*_case/*.js"), *(ROOT / "tools").glob("pottery_walk*/*.js")]:
            self.assertNotIn("pottery_3d", file.read_text("utf-8"), file)

    def test_the_fixed_version_of_three(self):
        note = (HERE / "three" / "VERSION.txt").read_text("utf-8")
        self.assertIn("three.js 0.180.0", note)
        self.assertIn("MIT License", (HERE / "three" / "LICENSE").read_text("utf-8"))
        for name in ("three.module.min.js", "three.core.min.js"):
            data = (HERE / "three" / name).read_bytes().replace(b"\r\n", b"\n")
            self.assertIn(hashlib.sha256(data).hexdigest(), note, name)

    def test_the_errands_of_the_plan(self):
        self.assertEqual({who: [one["what"] for one in person["errand"]] for who, person in ROOM["people"].items()}, {
            "imani": ["rinse her hands", "fetch a tool", "look at how Nora is doing"],
            "theo": ["put a cup on the shelf", "check the kiln", "fetch a cup from the rack"],
            "nora": ["rinse her hands", "fetch clay", "put a pot on the rack"],
            "edith": ["weigh a parcel", "fetch paper", "bring a box to the main room"]})


# Ten minutes, as fast as the browser can, with Maya standing at `at`.
WATCH = """((at, minutes = 10, calm = false) => { const { Crowd, room } = trial, c = new Crowd(room), me = { x: at[0], z: at[1] };
  const seen = { walking: 0, door: 0, still: 0, wall: 0, inside: 0, through: 0, together: 0, trapped: 0, doing: {} }, idle = {}, was = {};
  for (let t = 0; t < minutes * 600; t++) { c.step(0.1, me, calm); let changed = false;
    const walking = c.people.filter(p => p.moving); seen.walking = Math.max(seen.walking, walking.length);
    if (walking.length === 2 && Math.hypot(walking[0].x - walking[1].x, walking[0].z - walking[1].z) < 0.4) seen.together++;
    for (const p of c.people) { const key = p.x + "," + p.z, moved = was[p.id] !== key, near = Math.hypot(p.x - at[0], p.z - at[1]); was[p.id] = key;
      if (!c.floor.open(p.x, p.z)) seen.wall++;
      if (!p.moving && c.floor.doorway(p.x, p.z)) seen.door++;
      // In the first minute somebody may still be where the test has put Maya
      if (t > 600) { if (near < 0.499 && !p.moving) seen.inside++; if (near < 0.4 && p.moving) seen.through++; seen.still = Math.max(seen.still, idle[p.id] = moved ? 0 : (idle[p.id] || 0) + 1); }
      if (moved && !p.moving) changed = true;
      if (p.doing) (seen.doing[p.id] ||= {})[p.doing] = 1; }
    // Somebody has just stopped: can Maya still get out, to the middle of the room and to both others?
    if (changed && t > 600 && c.people.every(p => p.moving || Math.hypot(p.x - at[0], p.z - at[1]) >= 0.499))
      if (!c.floor.reaches(me, [[0, 1.6], [-6.5, 1], [6, 1]], c.standing())) seen.trapped++; }
  seen.errands = Object.fromEntries(c.people.map(p => [p.id, p.errands])); return seen; })"""

GRID = """((step) => { const c = new trial.Crowd(trial.room), out = []; for (let z = -3.8; z < 3.9; z += step) for (let x = -8.6; x < 8.7; x += step)
  if (c.floor.open(x, z) && c.people.every(p => Math.hypot(p.x - x, p.z - z) >= 0.5)) out.push([+x.toFixed(2), +z.toFixed(2)]); return out; })"""

# How much of Maya can be seen: drawn white, and everything that is not faded black, against Maya alone.
SEEN = """(() => { if (window.seenOf) return; const { THREE, scene, camera, renderer, faders, maya } = trial, W = 192, H = 108, rt = new THREE.WebGLRenderTarget(W, H);
  const black = new THREE.MeshBasicMaterial({ color: 0 }), white = new THREE.MeshBasicMaterial({ color: 0xffffff }), data = new Uint8Array(W * H * 4);
  const count = () => { renderer.setRenderTarget(rt); renderer.setClearColor(0, 1); renderer.clear(); renderer.render(scene, camera); renderer.readRenderTargetPixels(rt, 0, 0, W, H, data); let n = 0; for (let i = 0; i < data.length; i += 4) n += data[i] > 128; return n; };
  window.seenOf = () => { const kept = [], shown = [], back = scene.background, shadows = renderer.shadowMap.enabled; scene.background = null; renderer.shadowMap.enabled = false;
    const own = new Set(); maya.traverse(o => own.add(o)); const all = []; scene.traverse(o => { if (o.isMesh && o.visible) all.push(o); });
    const thin = new Set(); for (const f of faders) if (f.opacity < 0.5) f.object.traverse(o => thin.add(o));
    for (const o of all) { kept.push([o, o.material]); o.material = own.has(o) ? white : black; if (thin.has(o)) { shown.push(o); o.visible = false; } }
    const some = count(); for (const o of all) if (!own.has(o) && o.visible) { shown.push(o); o.visible = false; } const whole = count();
    for (const o of shown) o.visible = true; for (const [o, m] of kept) o.material = m;
    renderer.setRenderTarget(null); scene.background = back; renderer.shadowMap.enabled = shadows; return whole ? some / whole : -1; }; })()"""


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
        self.motion("no-preference")
        self.page.goto(f"http://127.0.0.1:{self.serving.server_address[1]}/")
        self.until("window.trial && trial.ready")

    def motion(self, value):
        self.page.tools.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": value}])

    def until(self, what, seconds=30):
        limit = time.monotonic() + seconds
        while not self.page.js(what):
            self.assertLess(time.monotonic(), limit, what)
            time.sleep(0.05)

    def key(self, code, down=True):
        self.page.tools.call("Input.dispatchKeyEvent", type="keyDown" if down else "keyUp", code=code, key=code)

    def mouse(self, kind, x, y, button="none", **more):
        self.page.tools.call("Input.dispatchMouseEvent", type=kind, x=x, y=y, button=button, **more)

    def wheel(self, delta):
        self.mouse("mouseWheel", 600, 400, deltaX=0, deltaY=delta)

    # --- Maya ---

    def test_wasd_follows_the_camera(self):
        for turned, code, way in ((0, "KeyW", (0, -1)), (0, "KeyD", (1, 0)), (90, "KeyW", (-1, 0)), (90, "KeyA", (0, 1)), (180, "KeyS", (0, -1))):
            self.page.js(f"trial.place(0, 1.6); trial.eye.yaw = trial.eye.toYaw = {turned} * Math.PI / 180")
            self.key(code)
            self.until("Math.hypot(trial.me.x, trial.me.z - 1.6) > 0.3")
            self.key(code, False)
            x, z = self.page.js("[trial.me.x, trial.me.z - 1.6]")
            far = (x * x + z * z) ** 0.5
            self.assertAlmostEqual(x / far, way[0], 1, (turned, code))
            self.assertAlmostEqual(z / far, way[1], 1, (turned, code))

    def test_she_never_gets_into_anything(self):
        """From everywhere, in sixteen directions, for three seconds, also with a slow computer."""
        wrong = self.page.js(f"""(() => {{ trial.paused = true; const wrong = [], {{ crowd, me }} = trial; let moved = 0;
            for (const [x, z] of {GRID}(0.5)) for (let i = 0; i < 16; i++) {{ me.x = x; me.z = z; const a = i * Math.PI / 8;
                for (let t = 0; t < 60; t++) {{ trial.move(Math.sin(a), Math.cos(a), 0.05); if (!crowd.floor.open(me.x, me.z) || crowd.standing().some(p => Math.hypot(p.x - me.x, p.z - me.z) < 0.499)) {{ wrong.push([x, z, i]); break; }} }}
                moved += Math.hypot(me.x - x, me.z - z) > 0.01; }}
            return {{ moved, wrong }}; }})()""")
        self.assertEqual(wrong["wrong"], [])
        self.assertGreater(wrong["moved"], 3000)

    def test_a_click_takes_her_there(self):
        """Also around the table and into the other rooms. The click is a real one, on the floor as it is drawn."""
        for x, z in ((-1, 1.8), (0.5, -2.2), (-7, 0), (7.2, 0.3)):
            if abs(x) > 5:
                self.page.js("trial.place(0, 1.6)")  # from there the floor of both rooms can be seen
            self.page.js("trial.eye.zoom = trial.eye.toZoom = 2")
            time.sleep(0.3)
            sx, sy = self.page.js(f"trial.screen({x}, 0, {z})")
            self.mouse("mousePressed", sx, sy, "left", clickCount=1)
            self.mouse("mouseReleased", sx, sy, "left", clickCount=1)
            self.until(f"Math.hypot(trial.me.x - {x}, trial.me.z - {z}) < 0.3", 15)

    def test_she_reaches_every_place_by_clicking(self):
        lost = self.page.js(f"""(() => {{ trial.paused = true; const lost = [], {{ me }} = trial, all = {GRID}(0.8);
            for (const from of [[0, 2.5], [-6.5, 1], [6, 1]]) for (const to of all) {{ trial.place(...from); trial.go(...to); for (let t = 0; t < 400 && trial.path.length; t++) trial.walk(0.05);
                if (Math.hypot(me.x - to[0], me.z - to[1]) > 0.15) lost.push([from, to, me.x, me.z]); }}
            return lost; }})()""")
        self.assertEqual(lost, [])

    def test_somebody_who_stops_on_her_does_not_hold_her(self):
        self.assertTrue(self.page.js("""(() => { trial.paused = true; const p = trial.crowd.people[0]; trial.place(p.x + 0.1, p.z - 0.05); trial.go(0, 2); for (let t = 0; t < 200; t++) trial.walk(0.05);
            return Math.hypot(trial.me.x, trial.me.z - 2) < 0.2; })()"""))

    # --- The four others ---

    def fine(self, seen, at):
        self.assertLessEqual(seen["walking"], 2, at)
        self.assertEqual((seen["wall"], seen["door"], seen["inside"], seen["trapped"]), (0, 0, 0, 0), at)
        self.assertLess(seen["still"], 600, at)  # a minute without a step is stuck

    def test_ten_minutes(self):
        """Everybody does every errand, equally often, and at most two walk at once."""
        seen = self.page.js(f"{WATCH}([0, 2.5])")
        self.fine(seen, "start")
        for who, person in ROOM["people"].items():
            self.assertEqual(set(seen["doing"][who]), {one["what"] for one in person["errand"]})
        counts = list(seen["errands"].values())
        self.assertLessEqual(max(counts) - min(counts), 1)
        self.assertGreaterEqual(min(counts), 17)  # about every 30 seconds
        self.assertEqual((seen["through"], seen["together"]), (0, 0))

    def never_stuck(self, part):
        """At every place somebody goes to, in both doorways, and on a grid over the whole floor. Ten minutes each."""
        spots = [spot["at"] for p in ROOM["people"].values() for spot in (p, *p["errand"])]
        doors = [[(a + c) / 2, (b + d) / 2] for a, b, c, d in ROOM["doors"]]
        grid = self.page.js(f"{GRID}(0.7)")
        self.assertGreater(len(grid), 80)
        for at in (spots + doors + grid)[part::3]:
            seen = self.page.js(f"{WATCH}({json.dumps(at)})")
            self.fine(seen, at)
            self.assertGreaterEqual(min(seen["errands"].values()), 16, at)

    def test_nobody_gets_stuck_first_third(self):
        self.never_stuck(0)

    def test_nobody_gets_stuck_second_third(self):
        self.never_stuck(1)

    def test_nobody_gets_stuck_last_third(self):
        self.never_stuck(2)

    def test_they_really_walk_on_the_page(self):
        self.until("trial.crowd.people.some(p => p.moving)", 15)
        who = self.page.js("trial.crowd.people.find(p => p.moving).id")
        before = self.page.js(f"trial.figures.{who}.group.position.toArray()")
        self.until(f"trial.figures.{who}.group.position.toArray().join() !== '{','.join(map(str, before))}'")

    def test_the_check_for_being_trapped_can_fail(self):
        self.assertEqual(self.page.js("""(() => { const f = trial.crowd.floor, to = [[0, 1.6], [6, 1]], plug = [-0.1, 0.4, 0.9, 1.4].map(z => ({ x: -5, z }));
            return [f.reaches({ x: -6.5, z: 1 }, to, []), f.reaches({ x: -6.5, z: 1 }, to, plug)]; })()"""), [True, False])

    def test_reduced_motion(self):
        """They stay at their work, those who are out go back, and the camera is where it should be at once."""
        seen = self.page.js(f"{WATCH}([0, 2.5], 3, true)")
        self.assertEqual((seen["walking"], set(seen["errands"].values())), (0, {0}))
        self.assertTrue(self.page.js("""(() => { const c = new trial.Crowd(trial.room), me = { x: 0, z: 2.5 }; for (let i = 0; i < 100; i++) c.step(0.1, me, false); const out = c.people.some(p => p.mode !== "work");
            for (let i = 0; i < 600; i++) c.step(0.1, me, true); return out && c.people.every(p => p.x === p.home.at[0] && p.z === p.home.at[1]); })()"""))
        self.motion("reduce")
        self.wheel(100)
        self.until("trial.eye.toZoom === 2")
        self.assertEqual(self.page.js("""new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => { window.was = [trial.eye.zoom, trial.eye.at.x - trial.me.x]; done(); }))), 0"""), 0)
        self.until("window.was")
        self.assertEqual(self.page.js("window.was"), [2, 0])

    # --- The camera ---

    def test_the_wheel_goes_between_three_distances(self):
        far = "trial.camera.position.distanceTo(new trial.THREE.Vector3(trial.eye.at.x, trial.eye.at.y, trial.eye.at.z))"
        height = "trial.eye.pitch * 180 / Math.PI"
        self.assertEqual(self.page.js("trial.eye.toZoom"), 1)
        standard = self.page.js(far)
        self.wheel(-100)
        between = self.page.js(f"new Array(5).fill(0).map(() => {{ trial.eye.step(0.02, trial.me, false); return trial.eye.zoom; }})")
        self.assertTrue(0 < between[-1] < 1, between)  # it glides
        self.until("trial.eye.zoom < 0.001")
        self.assertAlmostEqual(self.page.js(height), 35, 0)
        close = self.page.js(far)
        self.wheel(-100)
        self.assertEqual(self.page.js("trial.eye.toZoom"), 0)
        for expected in (1, 2):
            time.sleep(0.3)
            self.wheel(100)
            self.until(f"Math.abs(trial.eye.zoom - {expected}) < 0.001")
        self.assertAlmostEqual(self.page.js(height), 60, 0)
        self.assertLess(close, standard)
        self.assertLess(standard, self.page.js(far))

    def test_the_right_button_turns_and_tilts(self):
        self.mouse("mousePressed", 600, 400, "right", buttons=2)
        self.mouse("mouseMoved", 700, 400, "right", buttons=2)
        self.until("Math.abs(trial.eye.toYaw) > 0.2")
        for y, limit in ((3000, 60), (-3000, 35)):
            self.mouse("mouseMoved", 700, y, "right", buttons=2)
            self.until(f"Math.abs(trial.eye.pitch * 180 / Math.PI - {limit}) < 0.1")
        self.mouse("mouseReleased", 700, -3000, "right")
        self.assertEqual(self.page.js("trial.path.length"), 0)  # turning is not a click

    def test_height_stays_between_35_and_60(self):
        self.assertTrue(self.page.js("""(() => { trial.paused = true; const e = trial.eye; let ok = true; for (let i = 0; i < 4000; i++) { e.wheel(i * 7 % 3 - 1); e.drag(i * 31 % 90 - 45, i * 53 % 400 - 200); e.step(0.03, trial.me, i % 5 === 0);
            const p = e.pitch * 180 / Math.PI; ok &&= p > 34.999 && p < 60.001; } return ok; })()"""))

    def test_one_key_switches_to_quarter_turns(self):
        self.page.js("trial.eye.yaw = trial.eye.toYaw = 0.6")
        self.key("KeyC")
        self.key("KeyC", False)
        self.until("Math.abs(trial.eye.yaw) < 0.001")
        self.key("KeyQ")
        self.key("KeyQ", False)
        self.until("Math.abs(Math.abs(trial.eye.yaw) - Math.PI / 2) < 0.001")
        self.key("KeyC")
        self.key("KeyC", False)
        self.key("KeyE")
        time.sleep(0.3)
        self.key("KeyE", False)
        self.assertNotAlmostEqual(self.page.js("Math.abs(trial.eye.toYaw % (Math.PI / 2))"), 0, 2)

    # --- What stands in between ---

    def test_what_is_in_the_way_fades_and_returns(self):
        wall = "trial.faders.find(f => f.name === 'front wall').opacity"
        self.page.js("trial.place(0, 3.4); trial.eye.set(0, 0, 35)")
        self.until(f"{wall} < 0.3")
        self.page.js("trial.place(0, -2)")
        self.until(f"{wall} === 1")

    def test_everything_that_stands_can_fade(self):
        self.assertEqual(self.page.js("""(() => { const known = new Set(); for (const f of trial.faders) f.object.traverse(o => known.add(o)); trial.maya.traverse(o => known.add(o)); const box = new trial.THREE.Box3(), out = [];
            trial.scene.traverse(o => { if (o.isMesh && !known.has(o)) { box.setFromObject(o); if (box.max.y > 0.1) out.push(o.name || o.uuid); } }); return out; })()"""), [])

    def never_hidden(self, zoom):
        """At every place she can stand, eight angles, each distance, and the lowest and highest camera. The others stand at their work."""
        self.page.js(SEEN)
        least = self.page.js(f"""(() => {{ trial.paused = true; let least = [2], n = 0; for (const at of {GRID}(0.5)) for (const zoom of [{zoom}]) for (let turn = 0; turn < 8; turn++) for (const height of [35, 60]) {{
            trial.place(...at); trial.eye.set(zoom, turn * Math.PI / 4, height); trial.settle(); const seen = seenOf(); n++; if (seen < least[0]) least = [seen, at, zoom, turn * 45, height]; }} return [n, ...least]; }})()""")
        print("\nleast of Maya seen, of", least[0], "views:", least[1:])
        self.assertGreater(least[0], 4000)
        self.assertGreater(least[1], 0.25, least)

    def test_never_fully_hidden_close(self):
        self.never_hidden(0)

    def test_never_fully_hidden_standard(self):
        self.never_hidden(1)

    def test_never_fully_hidden_far(self):
        self.never_hidden(2)

    def test_nor_while_she_walks_and_the_camera_turns(self):
        """With the real time things take to fade, people walking around, and the camera turning quickly."""
        self.page.js(SEEN)
        least = self.page.js("""(() => { trial.paused = true; const spots = [[0, 3.3], [-3, -2.4], [-6.5, 1], [-8, 0.8], [-6, -1.8], [0, -2.4], [3.5, 3.2], [3, 1.6], [6, -2], [8, 1], [5.6, 1.6], [-3.5, 3.4], [4.4, -2.4]]; let least = [2], n = 0;
            for (let t = 0; t < 7200; t++) { if (!trial.path.length) trial.go(...spots[n++ % spots.length]); if (t % 240 === 0) trial.eye.wheel(t % 960 < 480 ? 1 : -1); trial.eye.drag(t % 900 < 450 ? 9 : -5, t % 700 < 350 ? 2 : -2);
              trial.tick(1 / 60); if (t % 3 === 0) { const seen = seenOf(); if (seen < least[0]) least = [seen, t, trial.me.x, trial.me.z]; } } return [n, ...least]; })()""")
        print("\nleast of Maya seen on the way:", least)
        self.assertGreater(least[0], 12)
        self.assertGreater(least[1], 0.1, least)

    # --- The looks ---

    def test_one_key_switches_the_look_on_the_same_models(self):
        """Pixel-styled is made of equal squares; clean is not. Nothing in the scene is exchanged."""
        squares = """(() => { trial.paused = true; trial.draw(); const gl = trial.renderer.getContext(), n = trial.square, s = trial.renderer.domElement, w = Math.floor(s.width / n / 2) * n, h = 40 * n, d = new Uint8Array(w * h * 4);
            const y0 = Math.floor(s.height / n / 2) * n; gl.readPixels(0, y0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, d); let same = 0, all = 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4, j = ((y - y % n) * w + x - x % n) * 4; all++; same += d[i] === d[j] && d[i + 1] === d[j + 1] && d[i + 2] === d[j + 2]; }
            trial.paused = false; return [n, same / all]; })()"""
        parts = "(() => { const all = []; trial.scene.traverse(o => all.push(o.uuid)); return all.join(); })()"
        self.assertEqual(self.page.js("trial.look"), "pixel")
        before, (size, same) = self.page.js(parts), self.page.js(squares)
        self.assertGreaterEqual(size, 2)
        self.assertEqual(same, 1)
        self.key("KeyL")
        self.key("KeyL", False)
        self.until("trial.look === 'clean'")
        self.assertLess(self.page.js(squares)[1], 0.98)
        self.assertEqual(self.page.js(parts), before)

    def test_one_light_casts_shadows(self):
        self.assertEqual(self.page.js("(() => { let n = 0; trial.scene.traverse(o => { n += Boolean(o.isLight && o.castShadow); }); return n; })()"), 1)

    def test_the_page_makes_no_mistakes(self):
        time.sleep(1)
        self.page.js("0")
        bad = [e for e in self.page.tools.events if e.get("method") == "Runtime.exceptionThrown" or
               e.get("method") == "Log.entryAdded" and e["params"]["entry"]["level"] in ("error", "warning") and "favicon" not in e["params"]["entry"].get("url", "")
               or e.get("method") == "Runtime.consoleAPICalled" and e["params"]["type"] in ("error", "warning")]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
