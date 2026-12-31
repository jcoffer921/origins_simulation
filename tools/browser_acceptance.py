"""M1 acceptance in a real browser. Usage: py -3.14 tools/browser_acceptance.py OUT_DIR

Starts the player-view server, drives an installed Edge or Chrome (headless) through the
DevTools protocol with mouse clicks and typed text, then compares the century it clicked
through with a headless run. It also kills a century half way and inspects, cancels and
resumes it from the page. Screenshots and result.json go to OUT_DIR, which must be
empty or new. Standard library only; nothing leaves this machine.

Two controls have no clickable surface in a headless browser and are set from script:
drop-down choices and the date field. Their forms are still submitted by clicking.
"""
import argparse
import base64
import contextlib
import json
import os
import pathlib
import platform
import re
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from origin.engine.commands import Saves  # noqa: E402
from origin.store.db import open_save  # noqa: E402
from origin.store.digest import world_digest  # noqa: E402

SEED = 2026
BROWSERS = (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe")


class DevTools:
    """The little of the WebSocket protocol that one local DevTools page needs."""

    def __init__(self, url: str):
        host, _, path = url.removeprefix("ws://").partition("/")
        name, port = host.split(":")
        self.sock = socket.create_connection((name, int(port)), timeout=600)
        key = base64.b64encode(os.urandom(16)).decode()
        self.sock.sendall(
            f"GET /{path} HTTP/1.1\r\nHost: {host}\r\nUpgrade: websocket\r\n"
            f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n".encode())
        self.buffer = b""
        while b"\r\n\r\n" not in self.buffer:
            self.buffer += self.sock.recv(4096)
        head, self.buffer = self.buffer.split(b"\r\n\r\n", 1)
        if b" 101 " not in head.split(b"\r\n")[0]:
            raise RuntimeError("the browser refused the DevTools connection")
        self.number = 0
        self.events: list[dict] = []

    def _read(self, size: int) -> bytes:
        while len(self.buffer) < size:
            data = self.sock.recv(65536)
            if not data:
                raise RuntimeError("the browser closed the connection")
            self.buffer += data
        data, self.buffer = self.buffer[:size], self.buffer[size:]
        return data

    def _message(self) -> dict:
        whole = b""
        while True:
            first, second = self._read(2)
            size = second & 127
            if size == 126:
                size = struct.unpack(">H", self._read(2))[0]
            elif size == 127:
                size = struct.unpack(">Q", self._read(8))[0]
            data = self._read(size)
            if first & 15 in (0, 1):
                whole += data
                if first & 128:
                    return json.loads(whole)

    def call(self, method: str, **params) -> dict:
        self.number += 1
        data = json.dumps({"id": self.number, "method": method, "params": params}).encode()
        mask = os.urandom(4)
        size = len(data)
        if size < 126:
            head = struct.pack(">BB", 0x81, 0x80 | size)
        else:
            head = struct.pack(">BBH", 0x81, 0x80 | 126, size)
        self.sock.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))
        while True:
            message = self._message()
            if message.get("id") == self.number:
                if "error" in message:
                    raise RuntimeError(f"{method}: {message['error']['message']}")
                return message["result"]
            self.events.append(message)


class Page:
    def __init__(self, tools: DevTools, out: pathlib.Path):
        self.tools, self.out, self.shots = tools, out, 0
        for domain in ("Page", "Runtime", "Network", "Log"):
            tools.call(f"{domain}.enable")
        tools.call("Emulation.setFocusEmulationEnabled", enabled=True)

    def js(self, expression: str):
        result = self.tools.call("Runtime.evaluate", expression=expression, returnByValue=True)
        if "exceptionDetails" in result:
            raise RuntimeError(f"script failed: {expression}")
        return result["result"].get("value")

    def text(self) -> str:
        return self.js("document.body.innerText")

    def _loaded(self, act) -> None:
        """Do something that leads to a new page and wait for it."""
        self.js("window.__old = true")
        act()
        end = time.monotonic() + 600
        while time.monotonic() < end:
            with contextlib.suppress(RuntimeError):  # the old page may be going away
                if self.js("!window.__old && document.readyState === 'complete'"):
                    return
            time.sleep(0.02)
        raise RuntimeError("no new page appeared")

    def goto(self, url: str) -> None:
        self._loaded(lambda: self.tools.call("Page.navigate", url=url))

    def _click(self, find: str) -> None:
        point = self.js(f"(() => {{ const e = {find}; if (!e) return null;"
                        " e.scrollIntoView({block: 'center'});"
                        " const r = e.getBoundingClientRect();"
                        " return [r.x + r.width / 2, r.y + r.height / 2]; })()")
        if point is None:
            raise RuntimeError(f"not on the page: {find}")
        for kind in ("mousePressed", "mouseReleased"):
            self.tools.call("Input.dispatchMouseEvent", type=kind, x=point[0], y=point[1],
                            button="left", clickCount=1)

    @staticmethod
    def _named(selector: str, label: str) -> str:
        return (f"[...document.querySelectorAll({json.dumps(selector)})]"
                f".find(e => e.textContent.trim() === {json.dumps(label)})")

    def follow(self, label: str) -> None:
        self._loaded(lambda: self._click(self._named("a", label)))

    def press(self, label: str) -> None:
        self._loaded(lambda: self._click(self._named("button", label)))

    def drawn(self) -> None:
        """Until a page is drawn, the browser ignores keys and nothing has the focus yet. Only a
        script is quick enough to notice."""
        self.tools.call("Runtime.evaluate", awaitPromise=True, expression=(
            "new Promise(done => requestAnimationFrame(() => requestAnimationFrame("
            "() => setTimeout(done, 50))))"))

    def focused(self) -> str:
        self.drawn()
        return self.js("document.activeElement.textContent")

    def key(self, name: str, *, leads: bool = True) -> None:
        """Press a key. With `leads`, wait for the page it opens."""
        code, text = {"Enter": (13, "\r"), "Tab": (9, "")}[name]

        def press() -> None:
            for kind in ("keyDown", "keyUp"):
                self.tools.call("Input.dispatchKeyEvent", type=kind, key=name, code=name,
                                windowsVirtualKeyCode=code, text=text if kind == "keyDown" else "")

        self.drawn()
        self._loaded(press) if leads else press()

    def tick(self, field: str) -> None:
        self._click(f"document.querySelector('[name={field}]')")

    def type(self, field: str, value: str) -> None:
        self.tick(field)
        self.js(f"document.querySelector('[name={field}]').select()")
        self.tools.call("Input.insertText", text=value)

    def choose(self, field: str, value: str) -> None:
        self.js(f"document.querySelector('[name={field}]').value = {json.dumps(value)}")

    def rows(self, caption: str) -> list[list[str]]:
        return self.js(
            "(() => { const t = [...document.querySelectorAll('table')].find("
            f"t => t.caption.textContent === {json.dumps(caption)});"
            " return t ? [...t.rows].slice(1).map(r => [...r.cells].map(c => c.innerText.trim()))"
            " : []; })()")

    def shot(self, name: str) -> None:
        self.shots += 1
        data = self.tools.call("Page.captureScreenshot")["data"]
        (self.out / f"{self.shots:02d}-{name}.png").write_bytes(base64.b64decode(data))


def check(condition, what: str, done: list) -> None:
    if not condition:
        raise AssertionError(f"failed: {what}")
    done.append(what)
    print("ok ", what, flush=True)


@contextlib.contextmanager
def server(saves: pathlib.Path):
    process = subprocess.Popen(
        [sys.executable, "-u", "-m", "origin.web", "--saves", str(saves), "--port", "0"],
        stdout=subprocess.PIPE, text=True, env=os.environ | {"PYTHONPATH": str(ROOT / "src")})
    try:
        # The engine names itself first; the address follows.
        line = next(line for line in process.stdout if line.startswith("Open "))
        yield line.split()[1].rstrip("/")
    finally:
        process.terminate()
        process.wait(timeout=60)


def written(file: pathlib.Path) -> str:
    """What stands in the file, or nothing while it is missing or still being written."""
    try:
        return file.read_text().strip()
    except OSError:
        return ""


@contextlib.contextmanager
def browser(program: str, profile: pathlib.Path):
    process = subprocess.Popen(
        [program, "--headless=new", "--remote-debugging-port=0", f"--user-data-dir={profile}",
         "--no-first-run", "--no-default-browser-check", "--disable-background-networking",
         "--window-size=1200,900", "about:blank"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    tools = None
    try:
        marker = profile / "DevToolsActivePort"
        end = time.monotonic() + 60
        while not (told := written(marker)):
            if time.monotonic() > end:
                raise RuntimeError("the browser did not start")
            time.sleep(0.1)
        port = told.split()[0]
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list") as reply:
            target = next(t for t in json.load(reply) if t["type"] == "page")
        tools = DevTools(target["webSocketDebuggerUrl"])
        version = tools.call("Browser.getVersion")["product"]
        yield tools, version
    finally:
        if tools:
            with contextlib.suppress(RuntimeError, OSError):
                tools.call("Browser.close")
            tools.sock.close()
        with contextlib.suppress(subprocess.TimeoutExpired):
            process.wait(timeout=30)
        if process.poll() is None:
            process.kill()


def stopped(address: str) -> bool:
    """Whether nothing answers there any more, within a few seconds."""
    name, port = address.removeprefix("http://").split(":")
    for _ in range(50):
        try:
            socket.create_connection((name, int(port)), timeout=1).close()
        except OSError:
            return True
        time.sleep(0.1)
    return False


def digest(saves: Saves, name: str) -> str:
    store = open_save(saves.path(name))
    try:
        return world_digest(store)
    finally:
        store.close()


def by_keyboard(page: Page, address: str, done: list) -> None:
    """From the title to a new world and back to the menu, without the mouse."""
    page.goto(address + "/")
    page.key("Enter")
    check(page.js("location.pathname") == "/menu", "Enter leads from the title to the menu", done)
    check(page.focused() == "New World",
          "with no world yet, the menu starts at New World", done)
    page.shot("menu")
    page.key("Enter")
    page.tools.call("Input.insertText", text="keys")
    page.key("Enter")
    check("World keys" in page.text(), "makes a world from the keyboard", done)
    page.goto(address + "/menu")
    check(page.focused() == "Continue",
          "then the menu starts at Continue", done)
    seen = []
    for _ in range(6):
        seen.append(page.focused())
        page.key("Tab", leads=False)
    check(seen == ["Continue", "Millbrook Library", "New World", "Load World", "Settings", "Quit"],
          "Tab goes through the menu in order", done)
    page.goto(address + "/menu")
    page.key("Enter")
    check("World keys" in page.text(), "Continue opens the last world", done)
    page.follow("Find people")  # seed 1, where somebody has each of these names
    for typed, shown in (("Colon", "Colón"), ("OBrien", "O'Brien"), ("Renee", "Renée")):
        page.type("q", typed)
        page.press("Search")
        found = page.rows("Results")
        check(found and all(shown in row[0] for row in found), f"typing {typed} finds {shown}", done)


def fits_a_phone(page: Page, address: str, person: str, done: list) -> None:
    page.tools.call("Emulation.setDeviceMetricsOverride", width=390, height=844,
                    deviceScaleFactor=1, mobile=True)
    for path in ("/", "/menu", "/new", "/worlds", "/settings", "/w/family", "/w/family/people",
                 "/w/family/notices", f"/w/family/p/{person}"):
        page.goto(address + path)
        wide = page.js("document.documentElement.scrollWidth")
        check(wide <= 390, f"fits a phone: {path}", done)
    page.shot("phone")
    page.tools.call("Emulation.clearDeviceMetricsOverride")


def journey(page: Page, address: str, done: list) -> tuple[str, str]:
    """Generate, search, bookmark, move around, advance and save. Returns the person."""
    page.goto(address + "/new")
    page.type("name", "family")
    page.type("seed", str(SEED))
    page.press("New test world")
    check("Date 2026-01-01 · living 2000" in page.text(), "generates a world of 2,000", done)
    check([row[1] for row in page.rows("Settlements")] == ["1100", "600", "300"],
          "shows the three settlements", done)
    page.shot("overview")

    page.follow("Find people")
    page.choose("settlement", "Fairmont")
    page.press("Search")
    wanted = page.rows("Results")[0][0].split()[-1]  # a family name somebody there has
    page.type("q", wanted)
    page.press("Search")
    found = page.rows("Results")
    check(found and all(wanted in row[0] and row[2] == "Fairmont" for row in found),
          "searches by name and settlement", done)
    page.choose("settlement", "")
    page.choose("ages", "child")
    page.type("q", "")
    page.press("Search")
    check(all(int(row[1]) < 18 for row in page.rows("Results")), "filters by age group", done)
    page.follow("More people")
    check(all(int(row[1]) < 18 for row in page.rows("Results")), "pages through results", done)
    name = page.rows("Results")[0][0]
    page.follow(name)
    person = page.js("location.pathname").rsplit("/", 1)[1]
    check(page.js("document.querySelector('h1').textContent") == name, "opens a profile", done)
    page.press("Bookmark")
    check("Remove bookmark" in page.text(), "bookmarks a person", done)
    check(page.js("[...document.images].every(i => i.loading === 'lazy' || i.naturalWidth === 64)"
                  " && document.querySelectorAll('.face').length > 1"),
          "shows portraits of the person and the family", done)
    page.shot("profile")

    relative = page.rows("Family")[0][1]
    page.follow(relative)
    check(page.js("document.querySelector('h1').textContent") == relative,
          "follows a family link", done)
    check(any(row[1] == name for row in page.rows("Family")), "the family link leads back", done)
    page.js("document.querySelector('[name=as_of]').value = '2025-01-01'")
    page.press("Show")
    check("Not recorded for past dates" in page.text(), "shows an earlier date", done)
    page.follow("Overview")
    check("Viewing as of 2025-01-01" in page.text() and "Advance one month" not in page.text(),
          "keeps the earlier date while moving around", done)
    page.follow("Return to today")
    check([row[0] for row in page.rows("Bookmarks")] == [name], "lists the bookmark", done)
    check("Developer diagnostics" not in page.text(), "player server links no diagnostics", done)

    page.press("Advance one month")
    check("Date 2026-02-01" in page.text(), "advances one month", done)
    page.press("Advance one year")
    check("Date 2027-02-01" in page.text(), "advances one year", done)

    page.type("dest", "kept")
    page.press("Save")
    page.type("dest", "kept")
    page.press("Save")
    check("confirm that it should be overwritten" in page.text(),
          "refuses to overwrite without confirmation", done)
    page.goto(address + "/w/family")
    page.type("dest", "kept")
    page.tick("overwrite")
    page.press("Save")
    check("Date 2027-02-01" in page.text(), "overwrites once confirmed", done)
    return name, person


def century(page: Page, address: str, years: int, done: list) -> dict:
    page.goto(address + "/new")
    page.type("name", "century")
    page.type("seed", str(SEED))
    page.press("New test world")
    seconds = []
    for _ in range(years):
        start = time.perf_counter()
        page.press("Advance one year")
        seconds.append(time.perf_counter() - start)
    check(f"Date {2026 + years}-01-01" in page.text(),
          f"clicks through {years} years one at a time", done)
    page.shot("century")
    start = time.perf_counter()
    page.follow("Find people")
    directory = time.perf_counter() - start
    start = time.perf_counter()
    page.follow(page.rows("Results")[0][0])
    return {"years": years, "seconds_total": round(sum(seconds), 1),
            "seconds_slowest_year": round(max(seconds), 2),
            "people_page_seconds": round(directory, 2),
            "profile_page_seconds": round(time.perf_counter() - start, 2)}


def interruption(page: Page, address: str, saves: pathlib.Path, years: int, done: list) -> None:
    """Kill a real run part way, then use the page to look, cancel one copy and resume."""
    page.goto(address + "/new")
    page.type("name", "cut")
    page.type("seed", str(SEED))
    page.press("New test world")
    run = subprocess.Popen(
        [sys.executable, "-m", "origin", "--saves", str(saves), "advance", "cut",
         "--months", str(12 * years)], env=os.environ | {"PYTHONPATH": str(ROOT / "src")})
    time.sleep(3)
    if run.poll() is not None:
        raise RuntimeError("the run ended before it could be killed; use more --years")
    page.goto(address + "/w/cut")
    check("in progress in another" in page.text() and "Resume to" not in page.text()
          and "Advance one month" not in page.text(),
          "a run in another program is shown and offers no controls", done)
    if run.poll() is not None:
        raise RuntimeError("the run ended before it could be killed; use more --years")
    run.kill()
    run.wait()
    target = f"{2026 + years}-01-01"
    page.goto(address + "/w/cut")
    check("A run was interrupted" in page.text() and target in page.text(),
          "a killed run is explained on the page", done)
    check("Advance one month" not in page.text(), "no shorter advance is offered meanwhile", done)
    reached = page.js("document.querySelector('main strong').textContent")
    page.shot("interrupted")
    page.type("dest", "cancelled")
    page.press("Save")
    page.goto(address + "/w/cancelled")
    page.press(f"Cancel the rest and stay at {reached}")
    check(f"Date {reached}" in page.text(), "cancelling keeps the date reached", done)
    page.press("Advance one month")
    later = page.js("document.querySelector('main strong').textContent")
    check(reached < later < target and
          (int(later[:4]) - int(reached[:4])) * 12 + int(later[5:7]) - int(reached[5:7]) == 1,
          "one month then means one month", done)
    page.goto(address + "/w/cut")
    page.press(f"Resume to {target}")
    check(f"Date {target}" in page.text(), "resuming reaches the original date", done)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=pathlib.Path)
    parser.add_argument("--years", type=int, default=100, help="length of the century test")
    parser.add_argument("--browser", default=next(
        (path for path in BROWSERS if os.path.exists(path)), None))
    args = parser.parse_args()
    if not args.browser:
        parser.error("no browser found; give --browser")
    args.out.mkdir(parents=True, exist_ok=True)
    if any(args.out.iterdir()):
        parser.error("OUT_DIR must be empty")
    saves_path, done = args.out / "saves", []
    result = {"system": f"{platform.system()} {platform.release()}",
              "python": platform.python_version()}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile, \
            browser(args.browser, pathlib.Path(profile)) as (tools, version):
        result["browser"] = version
        page = Page(tools, args.out)
        with server(saves_path) as address:
            by_keyboard(page, address, done)
            name, person = journey(page, address, done)
            fits_a_phone(page, address, person, done)
        # A new server process: nothing but the files carries over.
        with server(saves_path) as address:
            page.goto(address + "/worlds")
            page.follow("kept")
            check("Date 2027-02-01" in page.text(), "reopens the saved copy", done)
            check([row[0] for row in page.rows("Bookmarks")] == [name],
                  "keeps the bookmark in the copy", done)
            page.follow(name)
            # A copy is a save of its own, with public numbers of its own. The bookmark still leads
            # to the same person, which the name and the life so far show.
            check(re.fullmatch(r"/w/kept/p/\d+", page.js("location.pathname")) and name in page.text(),
                  "finds the same person after reopening", done)
            page.shot("reopened")
            result["century"] = century(page, address, args.years, done)
            interruption(page, address, saves_path, args.years, done)
        with server(saves_path) as address:
            page.goto(address + "/menu")
            page.press("Quit")
            check("You can close this window" in page.text(), "Quit says goodbye", done)
            check(page.js("getComputedStyle(document.querySelector('.panel')).borderTopWidth")
                  == "4px", "the goodbye page has its style", done)
            page.shot("goodbye")
            check(stopped(address), "Quit stops the program", done)
        requests = [e["params"]["request"]["url"] for e in tools.events
                    if e.get("method") == "Network.requestWillBeSent"]
        check(all(url.startswith(("http://127.0.0.1:", "about:", "data:"))
                  for url in requests), "requests only this machine", done)  # data: is inline
        result["requests"] = len(requests)
        result["browser_messages"] = sorted({
            e["params"]["entry"]["text"] for e in tools.events
            if e.get("method") == "Log.entryAdded"})

    saves = Saves(saves_path)
    headless = Saves(args.out / "headless")
    headless.new_world("century", seed=SEED)
    headless.advance("century", "all", 0, months=12 * args.years)
    check(digest(saves, "century") == digest(headless, "century"),
          "browser and headless centuries give the same world", done)
    check(digest(saves, "cut") == digest(headless, "century"),
          "the killed and resumed century gives the same world", done)
    result["checks_passed"] = done
    (args.out / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "checks_passed"}, indent=2))


if __name__ == "__main__":
    main()
