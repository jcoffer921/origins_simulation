"""Three theft cases to play, one after another, in a painted diner to walk around in (J2a.2b). Marked EXAMPLE.

Usage: py -3.14 tools/diner_cases.py [PORT]

The simulation made the cases itself: worlds from seed 201 on, ten years each, and of each world its newest theft in a
diner that was noticed and can be proven. The first three are taken as they are. Nothing is saved in any world, and it is
not part of the game yet. What a player can learn is decided in diner_told.py; the browser gets only what was learned.
Close it with Ctrl+C. Starting it again begins with the first case, and the cases are the same.
"""
import concurrent.futures
import contextlib
import dataclasses
import functools
import itertools
import json
import os
import pathlib
import secrets
import sys
import tempfile
import threading
from urllib.parse import parse_qs, urlsplit

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / "src")]

import diner_told as told  # noqa: E402
import library_room  # noqa: E402
from origin.config import before_friends  # noqa: E402
from origin.engine.clock import YEAR  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.knowledge.player import open_read  # noqa: E402
from origin.store.db import open_save  # noqa: E402
from origin.web import library  # noqa: E402
from origin.world.region import create_world  # noqa: E402

FIRST, CASES, YEARS = 201, 3, 10
HERE, SCRIPT = told.HERE, "text/javascript; charset=utf-8"
PICTURE = library.HERE.parent / "interiors" / "diner" / "room-empty.webp"
# Everything a browser may load. The rest of the folders is read here.
FILES = ({f"/library/{name}": (library.HERE / name, SCRIPT) for name in ("phaser.min.js", "floor.js", "picture.js", "figures.js", "person.js")}
         | {f"/library/{name}": (library.HERE / name, "text/css; charset=utf-8") for name in ("style.css", "panel.css")}
         | {f"/library/art/{name}.webp": (library.HERE / "art" / f"{name}.webp", "image/webp") for name in ("body", "head", "skin", "hair", "beard", "own")}
         | {"/": (HERE / "page.html", "text/html; charset=utf-8"), "/case.js": (HERE / "case.js", SCRIPT), "/case.css": (HERE / "case.css", "text/css; charset=utf-8"),
            "/diner.webp": (PICTURE, "image/webp")})


def newest(conn) -> int | None:
    return next(iter(told.playable(conn)), None)


def lived(job: tuple[str, int]) -> str | None:
    """A world of ten years in a file of its own, if it has a case."""
    folder, seed = job
    path, config = pathlib.Path(folder) / f"{seed}.save", before_friends()
    config = dataclasses.replace(config, work=config.work | {"theft": told.settings()})
    create_world(path, seed=seed, config=config)
    with contextlib.closing(open_save(path)) as store:
        advance(store, config, YEARS * YEAR)
        return str(path) if newest(store.conn) else None


def chosen(folder: pathlib.Path, first: int = FIRST, count: int = CASES) -> list[pathlib.Path]:
    """The first worlds that have a case, in the order of their seeds."""
    found, at_once = [], max(2, min(8, (os.cpu_count() or 2) // 2))
    with concurrent.futures.ProcessPoolExecutor(at_once) as pool:
        for start in itertools.count(first, at_once):
            found += filter(None, pool.map(lived, [(str(folder), seed) for seed in range(start, start + at_once)]))
            if len(found) >= count:
                return [pathlib.Path(path) for path in found[:count]]


def opened(path: pathlib.Path) -> told.Told:
    """The case of this world, with all that will be asked of it, so that the world can be closed again."""
    with contextlib.closing(open_read(path)) as conn:
        case = told.Told(conn, newest(conn))
        case.caller, case.reason  # read now, used later
        return case


class Game:
    """The player's way through the cases. It lives as long as the tool runs."""
    session = told.Session

    def __init__(self, cases: list[told.Told]):
        self._cases, self._at, self._lock, self.token = cases, 0, threading.Lock(), secrets.token_hex(16)
        self._session = self.session(cases[0])

    def state(self) -> dict:
        with self._lock:
            return self._state()

    def _state(self) -> dict:
        return {"case": self._at + 1, "of": len(self._cases)} | self._session.view()

    def ask(self, number: int) -> dict:
        with self._lock:
            answer = self._session.ask(number)
            return {"answer": {key: answer[key] for key in ("id", "name", "said")}, "state": self._state()}

    def name(self, number: int) -> dict:
        with self._lock:
            self._session.name(number)
            return {"state": self._state()}

    def next(self) -> dict:
        with self._lock:
            if self._session.view()["recap"] is None or self._at + 1 == len(self._cases):
                raise told.NotThere
            self._at += 1
            self._session = self.session(self._cases[self._at])
            return {"state": self._state()}


@functools.cache
def room() -> bytes:
    return json.dumps({key: value for key, value in told.room().items() if key != "spot"}).encode()


class Handler(library_room.Handler):
    game: Game = None
    acts = {"/ask": ("who",), "/name": ("who",)}  # what may be done, and the numbers it needs
    files = FILES
    images = "'self' blob: data:"  # Phaser hands pictures on inside the page

    def _json(self, data) -> None:
        self._send(200, json.dumps(data).encode(), "application/json")

    def _no(self, status: int) -> None:
        text = {403: b"This request is not allowed.", 404: b"There is nothing here.", 409: b"This case is over."}[status]
        self._send(status, text, "text/plain")

    def _allowed(self) -> bool:
        port = self.server.server_address[1]
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def do_GET(self):
        path = urlsplit(self.path).path
        if not self._allowed():
            return self._no(403)
        if path == "/":
            return self._send(200, FILES["/"][0].read_text("utf-8").replace("{token}", self.game.token).encode(), FILES["/"][1])
        if path == "/room":
            return self._send(200, room(), "application/json")
        if path == "/case":
            return self._json(self.game.state())
        if path == "/library":  # the first library keeps its room there
            return self._no(404)
        super().do_GET()

    def _act(self, path: str, given: dict) -> dict:
        return getattr(self.game, path[1:])(*(int(given[what]) for what in self.acts[path]))

    def do_POST(self):
        port, path = self.server.server_address[1], urlsplit(self.path).path
        try:
            body = self.rfile.read(max(0, min(4096, int(self.headers.get("Content-Length", 0))))).decode()
            given = {key: values[0] for key, values in parse_qs(body).items()}
            if (not self._allowed() or self.headers.get("Origin") not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}")
                    or not secrets.compare_digest(given.get("token", "").encode(), self.game.token.encode())):
                return self._no(403)
            if path == "/next":
                return self._json(self.game.next())
            if path not in self.acts:
                return self._no(404)
            self._json(self._act(path, given))
        except told.Done:
            self._no(409)
        except (told.NotThere, ValueError, KeyError):
            self._no(404)


def server(port: int, cases: list[told.Told]):
    return library_room.server(port, type("WithCases", (Handler,), {"game": Game(cases)}))


def main() -> None:
    if len(sys.argv) > 2 or sys.argv[1:] and not sys.argv[1].isdigit():
        raise SystemExit(__doc__)
    print("Making the worlds. This takes up to half a minute.", flush=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        cases = [opened(path) for path in chosen(pathlib.Path(folder))]
    library_room.main(__doc__, 8035, lambda port: server(port, cases))


if __name__ == "__main__":
    main()
