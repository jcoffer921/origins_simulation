"""The Millbrook Library as a room to walk around in, to test painted scenes seen from a fixed slanted angle.

Usage: py -3.14 tools/library_room.py [PORT]

A trial, marked EXAMPLE, and no part of the game: nothing in src/ knows about it, and it keeps nothing. There is no
mystery and nobody talks. The walking figure is a copy of docs/design/animations/taller-walk-v1.0/walk.webp.
To throw it away, delete tools/library_room.py, tools/library_room/ and tests/test_library_room.py.
"""
import json
import pathlib
import sys
import tomllib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

HERE = pathlib.Path(__file__).with_suffix("")
SCRIPT = "text/javascript; charset=utf-8"
FILES = {"/": ("page.html", "text/html; charset=utf-8"), "/style.css": ("style.css", "text/css; charset=utf-8"),
         "/floor.js": ("floor.js", SCRIPT), "/room.js": ("room.js", SCRIPT),
         "/art/library.png": ("art/library.png", "image/png"), "/art/player.webp": ("art/player.webp", "image/webp")}


def read() -> dict:
    return tomllib.loads((HERE / "library.toml").read_text("utf-8"))


class Handler(BaseHTTPRequestHandler):
    timeout = 30

    def log_message(self, *_):
        pass

    def do_GET(self):
        port, path = self.server.server_address[1], urlsplit(self.path).path
        if self.headers.get("Host") not in (f"127.0.0.1:{port}", f"localhost:{port}"):
            return self._send(403, b"This request is not allowed.", "text/plain")
        if path == "/library":
            return self._send(200, json.dumps(read()).encode(), "application/json")
        if path == "/favicon.ico":
            return self._send(204, b"", "image/x-icon")
        if path not in FILES:
            return self._send(404, b"There is nothing here.", "text/plain")
        name, kind = FILES[path]
        self._send(200, (HERE / name).read_bytes(), kind)

    def _send(self, status: int, data: bytes, kind: str) -> None:
        self.send_response(status)
        for name, value in (("Content-Type", kind), ("Content-Length", str(len(data))), ("Cache-Control", "no-store"),
                            ("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; "
                             "img-src 'self'; connect-src 'self'"), ("X-Content-Type-Options", "nosniff")):
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)


def server(port: int) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    if len(sys.argv) > 2 or sys.argv[1:] and not sys.argv[1].isdigit():
        raise SystemExit(__doc__)
    try:
        serving = server(int(sys.argv[1]) if sys.argv[1:] else 8033)
    except OSError:
        raise SystemExit("That port is not available. Add another number.")
    print(f"Open http://127.0.0.1:{serving.server_address[1]}/  (Ctrl+C to stop)", flush=True)
    try:
        serving.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        serving.server_close()
