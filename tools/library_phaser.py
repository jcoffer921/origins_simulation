"""The game's library by itself, for a look or a test without the rest of the game.

Usage: py -3.14 tools/library_phaser.py [PORT] [--world NAME]

Marked EXAMPLE. The library itself belongs to the game (origin.web.library), where it opens from the menu. With --world,
residents of saves/NAME.save walk around in it and can be talked to; here that works on a copy, so the save and its
answers stay as they are. Without it nobody is there.
"""
import json
import pathlib
import secrets
import sys
from urllib.parse import parse_qs, urlsplit

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / "src")]

import library_room  # noqa: E402
from origin.engine.commands import CommandError  # noqa: E402
from origin.knowledge.asking import NotThere  # noqa: E402
from origin.web import library, pages  # noqa: E402

SAVES = pathlib.Path(__file__).resolve().parents[1] / "saves"
read = library.room


class Handler(library_room.Handler):
    world = None
    files = {"/art/player.webp": library_room.FILES["/art/player.webp"]} | {f"/library/{name}": (file, kind if kind.startswith("image/") else f"{kind}; charset=utf-8") for name, (file, kind) in library.FILES.items()}  # the player's sheet is for the tests
    images = "'self' blob: data:"  # Phaser hands pictures on inside the page

    def _json(self, data) -> None:
        self._send(200, json.dumps(data).encode(), "application/json")

    def _allowed(self) -> bool:
        port = self.server.server_address[1]
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def do_GET(self):
        path, world = urlsplit(self.path).path, self.world
        if self._allowed():
            if path == "/":
                return self._send(200, pages.library("/", world.token if world else "", label="EXAMPLE").encode(), "text/html; charset=utf-8")
            if path == "/room":
                return self._json(library.room())
            if path == "/world":
                return self._json(world.lot if world else {"date": "", "people": []})
            if world and path.startswith("/person/"):
                try:
                    return self._json(world.talk(int(path.removeprefix("/person/"))))
                except (NotThere, ValueError):
                    return self._send(404, b"There is nothing here.", "text/plain")
        if path == "/library":  # the first version keeps its room there
            return self._send(404, b"There is nothing here.", "text/plain")
        super().do_GET()

    def do_POST(self):
        if self.world is None or urlsplit(self.path).path != "/ask":
            return self.send_error(501)
        port = self.server.server_address[1]
        try:
            body = self.rfile.read(min(4096, int(self.headers.get("Content-Length", 0)))).decode()
            given = {key: values[0] for key, values in parse_qs(body).items()}
            if (not self._allowed() or self.headers.get("Origin") not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}")
                    or not secrets.compare_digest(given.get("token", "").encode(), self.world.token.encode())):
                return self._send(403, b"This request is not allowed.", "text/plain")
            self._json(self.world.ask(given))
        except CommandError as error:
            self._send(409, str(error).encode(), "text/plain; charset=utf-8")
        except (NotThere, ValueError, KeyError):
            self._send(404, b"There is nothing here.", "text/plain")


def server(port: int, save: pathlib.Path | None = None):
    if save is None:
        return library_room.server(port, Handler)
    from library_world import World

    world = World(save)
    try:
        serving = library_room.server(port, type("WithAWorld", (Handler,), {"world": world}))
    except OSError:
        world.close()
        raise
    close = serving.server_close
    serving.server_close = lambda: (close(), world.close())
    return serving


if __name__ == "__main__":
    given, save = sys.argv[1:], None
    if "--world" in given:
        at = given.index("--world")
        if at + 1 == len(given) or not (save := SAVES / f"{pathlib.PurePath(given[at + 1]).name}.save").is_file():
            raise SystemExit(f"Name a world in {SAVES} after --world.")
        del given[at:at + 2]
    sys.argv[1:] = given
    library_room.main(__doc__, 8034, lambda port: server(port, save))
