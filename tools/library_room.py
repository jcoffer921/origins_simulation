"""The Millbrook Library as a room to walk around in, to test painted scenes seen from a fixed slanted angle.

Usage: py -3.14 tools/library_room.py [PORT]

A trial, marked EXAMPLE: the first version. The game has its own library (origin.web.library), and this one uses the
same floor, picture and room. It keeps nothing. There is no
mystery and nobody talks. The walking figure is a copy of docs/design/animations/taller-walk-v1.0/walk.webp.
To throw it away, delete tools/library_room.py, tools/library_room/ and tests/test_library_room.py.
"""
import json
import pathlib
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from origin.web import library  # noqa: E402

HERE = pathlib.Path(__file__).with_suffix("")
SCRIPT = "text/javascript; charset=utf-8"
GAMES = library.HERE
FILES = {"/": (HERE / "page.html", "text/html; charset=utf-8"), "/style.css": (GAMES / "style.css", "text/css; charset=utf-8"),
         "/floor.js": (GAMES / "floor.js", SCRIPT), "/room.js": (HERE / "room.js", SCRIPT), "/picture.js": (GAMES / "picture.js", SCRIPT),
         "/art/library.png": (GAMES / "art" / "library.png", "image/png"), "/art/player.webp": (HERE / "art" / "player.webp", "image/webp")}


def read() -> dict:
    return library.painted()


class Handler(BaseHTTPRequestHandler):
    timeout = 30
    files = FILES
    images = "'self'"

    @staticmethod
    def room() -> dict:
        return read()

    def log_message(self, *_):
        pass

    def do_GET(self):
        port, path = self.server.server_address[1], urlsplit(self.path).path
        if self.headers.get("Host") not in (f"127.0.0.1:{port}", f"localhost:{port}"):
            return self._send(403, b"This request is not allowed.", "text/plain")
        if path == "/library":
            return self._send(200, json.dumps(self.room()).encode(), "application/json")
        if path == "/favicon.ico":
            return self._send(204, b"", "image/x-icon")
        if path not in self.files:
            return self._send(404, b"There is nothing here.", "text/plain")
        file, kind = self.files[path]
        self._send(200, file.read_bytes(), kind)

    def _send(self, status: int, data: bytes, kind: str) -> None:
        self.send_response(status)
        for name, value in (("Content-Type", kind), ("Content-Length", str(len(data))), ("Cache-Control", "no-store"),
                            ("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; "
                             f"img-src {self.images}; connect-src 'self'"), ("X-Content-Type-Options", "nosniff")):
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)


def server(port: int, handler=Handler) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", port), handler)


def main(doc: str, port: int, make=server) -> None:
    if len(sys.argv) > 2 or sys.argv[1:] and not sys.argv[1].isdigit():
        raise SystemExit(doc)
    try:
        serving = make(int(sys.argv[1]) if sys.argv[1:] else port)
    except OSError:
        raise SystemExit("That port is not available. Add another number.")
    print(f"Open http://127.0.0.1:{serving.server_address[1]}/  (Ctrl+C to stop)", flush=True)
    try:
        serving.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        serving.server_close()


if __name__ == "__main__":
    main(__doc__, 8033)
