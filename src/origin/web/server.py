"""The local observer. Loopback only; it asks the command service and the views."""
import contextlib
import datetime
import functools
import json
import pathlib
import re
import secrets
import socket
import sys
import threading
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from origin.engine import calendar
from origin.engine.clock import DAY
from origin.engine.commands import CommandError, Saves
from origin.knowledge import asking, developer, player
from origin.store.db import SaveError
from origin.web import library, pages
from origin.web.viewer import Viewer
from origin.world import answers, lines

_CSS = pathlib.Path(__file__).with_name("style.css")
CONVERSATION_CSS = _CSS.with_name("conversation.css")
_ASSETS = _CSS.with_name("assets")
# The only pictures served, by the name in their address.
_ART = {"title": _ASSETS / "title" / "background.webp"} | {
    name: _ASSETS / "towns" / f"{name}.webp" for names in pages.SCENES.values() for name in names}
_NO_SCRIPTS = "default-src 'none'; style-src 'self'; img-src 'self' data:; form-action 'self'"
# The library is drawn by a script. Phaser hands pictures on inside the page.
_OWN_SCRIPTS = ("default-src 'none'; script-src 'self'; style-src 'self'; "
                "img-src 'self' blob: data:; connect-src 'self'; form-action 'self'")
_MOST_BYTES = 10_000
_SLOT = r"([A-Za-z0-9_-]{1,40})"
# Connections wait on their own threads, but requests are answered one at a time, so
# there is only ever one writer.
_TURN = threading.Lock()


class _NotFound(Exception):
    pass


class _Forbidden(Exception):
    pass


class Handler(BaseHTTPRequestHandler):
    timeout = 30  # an idle or stalled connection is dropped

    def __init__(self, *args, saves: Saves, token: str, developer_mode: bool):
        self.saves, self.token, self.developer_mode = saves, token, developer_mode
        self.viewer = Viewer(saves.folder)
        super().__init__(*args)

    def log_message(self, *_):
        pass  # requests name people; they are not kept

    def _send(self, status: int, body: str | bytes = "", *, kind: str = "text/html",
              location: str | None = None, policy: str = _NO_SCRIPTS) -> None:
        picture = isinstance(body, bytes)
        if kind == "text/html" and body:
            chosen = self.viewer.read()
            body = body.replace('<html lang="en">', f'<html lang="en" data-theme="{chosen["theme"]}"'
                                                    f' data-text="{chosen["text"]}">', 1)
        data = body if picture else body.encode()
        self.send_response(status)
        self.send_header("Content-Type", kind if picture else f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "max-age=3600" if picture else "no-store")
        self.send_header("Content-Security-Policy", policy)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        if location:
            self.send_header("Location", location)
        self.end_headers()
        self.wfile.write(data)

    def _handle(self, action) -> None:
        try:
            port = self.server.server_address[1]
            if self.headers.get("Host") not in (f"127.0.0.1:{port}", f"localhost:{port}"):
                raise _Forbidden
            with _TURN:
                action(urlsplit(self.path))
        except _Forbidden:
            self._send(403, pages.message("Refused", "This request is not allowed."))
        except (_NotFound, asking.NotThere):
            self._send(404, pages.message("Not found", "There is nothing to show here."))
        except answers.AnswersError:
            self._send(400, pages.message("Not done", "The file of answers cannot be used. To see "
                                                      "why, run py -3.14 -m origin.world.answers"))
        except (CommandError, SaveError) as error:  # both are safe to show
            self._send(400, pages.message("Not done", str(error)))
        except ValueError:
            self._send(400, pages.message("Not done", "That input was not understood."))
        except Exception as error:
            # The kind and the place are enough to diagnose; a message could name a person.
            print(f"request failed: {type(error).__name__}", file=sys.stderr)
            traceback.print_tb(error.__traceback__, file=sys.stderr)
            self._send(500, pages.message("Failed", "Something went wrong. The last saved "
                                                    "state is kept."))

    def do_GET(self):
        self._handle(self._get)

    def do_POST(self):
        # Read first, before taking a turn: a stalled form holds up nobody, and a refusal
        # sent over an unread body can be lost with the connection.
        length = self.headers.get("Content-Length") or "0"
        length = int(length) if length.isascii() and length.isdigit() else _MOST_BYTES + 1
        self.body = self.rfile.read(length) if length <= _MOST_BYTES else None
        self._handle(self._post)

    def _slot(self, name: str) -> pathlib.Path:
        path = self.saves.path(name)
        if not path.is_file():
            raise _NotFound
        return path

    def _continue(self) -> str | None:
        """The world last looked at, or else the newest. Never one that would not open."""
        last = self.viewer.read()["last"]
        names = sorted((save["name"] for save in self.saves.list()), reverse=True, key=lambda name: (
            name == last, self.saves.path(name).stat().st_mtime))
        for name in names:
            with contextlib.suppress(SaveError):
                player.open_read(self.saves.path(name)).close()
                return name
        return None

    def _get(self, url) -> None:
        query = {key: values[0] for key, values in parse_qs(url.query).items()}
        if url.path == "/":
            return self._send(200, pages.title())
        if url.path == "/menu":
            last = self._continue()
            return self._send(200, pages.menu(last, self.token, last is not None and self._library_in(last)))
        if url.path == "/worlds":
            return self._send(200, pages.worlds(
                [save | {"before": player.made_before(self.saves.path(save["name"]))}
                 for save in self.saves.list()]))
        if url.path == "/new":
            return self._send(200, pages.new_world(self.token))
        if url.path == "/settings":
            return self._send(200, pages.settings(self.viewer.read(), self.token))
        if url.path == "/lines" and self.developer_mode:
            try:
                return self._send(200, pages.lines_page(lines.read(), ""))
            except lines.LinesError as error:
                return self._send(200, pages.lines_page(None, str(error)))
        if art := re.fullmatch(r"/art/([a-z-]+)\.webp", url.path):
            if art[1] not in _ART:
                raise _NotFound
            return self._send(200, _ART[art[1]].read_bytes(), kind="image/webp")
        if url.path.startswith("/library/"):
            if (name := url.path.removeprefix("/library/")) not in library.FILES:
                raise _NotFound
            file, kind = library.FILES[name]
            data = file.read_bytes()
            return self._send(200, data if kind.startswith("image/") else data.decode(), kind=kind)
        if url.path == "/style.css":
            return self._send(200, _CSS.read_text("utf-8"), kind="text/css")
        if url.path == "/conversation.css":
            return self._send(200, CONVERSATION_CSS.read_text("utf-8"), kind="text/css")
        match = re.fullmatch(rf"/w/{_SLOT}(/.*)?", url.path)
        if not match:
            raise _NotFound
        slot, rest = match[1], match[2] or ""
        path = self._slot(slot)
        try:
            conn = player.open_read(path)
        except SaveError as error:
            before = player.made_before(path)
            if not before:
                raise
            return self._send(400, pages.old_world(before, str(error)))
        try:
            self._world_page(conn, slot, rest, query)
        finally:
            conn.close()

    def _library_in(self, slot: str) -> bool:
        with contextlib.closing(player.open_read(self.saves.path(slot))) as conn:
            return library.stands_in(player.PlayerView(conn))

    def _library(self, view, slot: str, rest: str) -> None:
        """The room, and what it asks about its world as it is now."""
        if not library.stands_in(view):
            raise _NotFound
        if rest == "":
            return self._send(200, pages.library(f"/w/{slot}/library/", self.token, f"/w/{slot}"),
                              policy=_OWN_SCRIPTS)
        if rest == "/room":
            return self._json(library.room())
        if rest == "/world":
            return self._json(library.world(view))
        if person := re.fullmatch(r"/person/(\d{1,12})", rest):
            return self._json(library.talk(view, int(person[1]), self.saves.asked(slot)))
        raise _NotFound

    def _json(self, data) -> None:
        self._send(200, json.dumps(data), kind="application/json")

    def _world_page(self, conn, slot: str, rest: str, query: dict) -> None:
        if rest == "/library" or rest.startswith("/library/"):
            return self._library(player.PlayerView(conn), slot, rest.removeprefix("/library"))
        as_of = query.get("as_of", "")
        # A date means its last second, so everything the page dates that day is included.
        view = player.PlayerView(conn, calendar.to_time(
            datetime.date.fromisoformat(as_of)) + DAY - 1 if as_of else None)
        # Pages name people by their public numbers. What the player keeps beside the save, and the
        # view itself, go by the internal ones.
        if rest == "":
            marks = [(npc_id, p) for npc_id in self.saves.bookmarks(slot) if (p := view.profile(npc_id))]
            marks.sort(key=lambda mark: (mark[1]["name"].casefold(), mark[1]["id"]))
            people = [npc_id for npc_id, _ in marks]
            with contextlib.suppress(OSError):  # only Continue would miss it
                self.viewer.change(last=slot)
            changes = view.since_last_advance(people) or {}
            small = view.small_since_last_advance(people, self.saves.asked(slot).moments)
            marks = [p | {"changes": changes.get(npc_id, []), "small": small.get(npc_id, [])}
                     for npc_id, p in marks]
            return self._send(200, pages.world(
                slot, view.overview(), marks, view.recent(), view.last_advance(),
                self.saves.status(slot), self.token, secrets.token_hex(16), self.developer_mode, as_of,
                view.example, self.saves.bookmark_fault(slot), library.stands_in(view), view.preset))
        if rest == "/people":
            wanted, place = query.get("q", ""), query.get("settlement", "")
            ages = query.get("ages", "")
            found = view.people(wanted, place or None, int(query.get("after", 0)),
                                ages=ages or None)
            return self._send(200, pages.people(
                slot, found, view.settlements(), wanted, place, ages,
                as_of, view.preset))
        if rest == "/notices":
            place = query.get("settlement", "")
            found = view.notices(place or None, max(0, int(query.get("after", 0))))
            return self._send(200, pages.notices(
                slot, found, view.settlements(), place, as_of, view.preset))
        if person := re.fullmatch(r"/p/(\d{1,12})", rest):
            npc_id = view.numbers.whose(int(person[1]))
            data = None if npc_id is None else view.profile(npc_id)
            if data is None:
                raise _NotFound
            return self._send(200, pages.profile(
                slot, data, view.timeline(npc_id),
                view.small_moments(npc_id, answered=self.saves.asked(slot).moments),
                npc_id in self.saves.bookmarks(slot), self.token, as_of, self.developer_mode,
                view.example, view.preset))
        if moment := re.fullmatch(r"/p/([1-9][0-9]{0,11})/moment/([0-9a-f]{16})", rest):
            data = asking.page(view, int(moment[1]), moment[2], self.saves.asked(slot))
            if data is None:
                raise _NotFound
            return self._send(200, pages.moment(slot, data, self.token, as_of))
        if not self.developer_mode:
            raise _NotFound
        if rest == "/dev":
            return self._send(200, pages.developer(
                slot, "Diagnostics", developer.overview(conn), days=True))
        if rest == "/dev/days":
            week = query.get("week")
            return self._send(200, pages.developer_days(slot, developer.days(
                view, int(query.get("lot", 1)), datetime.date.fromisoformat(week) if week else None)))
        if rest == "/dev/towns":
            return self._send(200, pages.developer_towns(slot, developer.towns(view)))
        if rest == "/dev/thefts":
            return self._send(200, pages.developer_thefts(slot, developer.thefts(view)))
        if person := re.fullmatch(r"/dev/p/(\d{1,12})", rest):
            npc_id = view.numbers.whose(int(person[1]))
            data = None if npc_id is None else developer.profile(conn, npc_id, at=view.as_of)
            if data is None:
                raise _NotFound
            return self._send(200, pages.developer(slot, f"Record {person[1]}", data))
        raise _NotFound

    def _post(self, url) -> None:
        port = self.server.server_address[1]
        if self.body is None:
            raise _Forbidden
        fields = {key: values[0]
                  for key, values in parse_qs(self.body.decode()).items()}
        if (self.headers.get("Origin") not in
                (f"http://127.0.0.1:{port}", f"http://localhost:{port}")
                or not secrets.compare_digest(fields.get("token", "").encode(),
                                              self.token.encode())):
            raise _Forbidden
        if url.path == "/new":
            self.saves.new_world(fields.get("name", ""), seed=int(fields.get("seed", "")))
            return self._send(303, location=f"/w/{fields['name']}")
        if url.path == "/settings":
            self.viewer.change(theme=fields.get("theme", ""), text=fields.get("text", ""))
            return self._send(303, location="/settings")
        if url.path == "/quit":
            self._send(200, pages.goodbye())
            # From another thread, since stopping waits for the loop that started this request, and
            # late enough for the browser to fetch the style and picture of the page just sent.
            return threading.Timer(1.5, self.server.shutdown).start()
        match = re.fullmatch(rf"/w/{_SLOT}/(advance|resume|cancel|copy|bookmark|ask|library/ask)",
                             url.path)
        if not match:
            raise _NotFound
        slot, what = match[1], match[2]
        path = self._slot(slot)
        if what == "advance":
            self.saves.advance(slot, fields.get("operation", ""), int(fields.get("revision", "")),
                               months=int(fields.get("months", "")))
            return self._send(303, location=f"/w/{slot}")
        if what in ("resume", "cancel"):
            act = self.saves.resume if what == "resume" else self.saves.cancel_remaining
            act(slot, fields.get("operation", ""), int(fields.get("revision", "")))
            return self._send(303, location=f"/w/{slot}")
        if what == "copy":
            self.saves.copy(slot, fields.get("dest", ""),
                            overwrite=fields.get("overwrite") == "yes")
            return self._send(303, location=f"/w/{slot}")
        person = int(fields.get("person", ""))
        if what == "ask":
            moment = fields.get("moment", "")
            self.saves.ask(slot, person, moment, int(fields.get("who", "")),
                           fields.get("question", ""), int(fields.get("year", "")))
            return self._send(303, location=f"/w/{slot}/p/{person}/moment/{moment}")
        if what == "library/ask":
            who = int(fields.get("who", ""))
            try:
                self.saves.ask(slot, person, fields.get("moment", ""), who,
                               fields.get("question", ""), int(fields.get("year", "")))
            except CommandError as error:  # the room shows this in its panel, not as a page
                return self._send(409, str(error), kind="text/plain")
            with contextlib.closing(player.open_read(path)) as conn:
                return self._json(library.talk(player.PlayerView(conn), who, self.saves.asked(slot)))
        as_of = fields.get("as_of", "")
        past = f"?as_of={datetime.date.fromisoformat(as_of)}" if as_of else ""
        with contextlib.closing(player.open_read(path)) as conn:
            npc_id = player.PlayerView(conn).numbers.whose(person) or 0  # 0 is nobody
        self.saves.set_bookmark(slot, npc_id, fields.get("marked") == "yes")
        return self._send(303, location=f"/w/{slot}/p/{person}{past}")


class _Server(ThreadingHTTPServer):
    daemon_threads = False
    # Windows otherwise lets a second server, perhaps a player-only one, share the port
    # and leave the first, perhaps a developer one, answering.
    allow_reuse_address = not hasattr(socket, "SO_EXCLUSIVEADDRUSE")

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def make_server(folder: pathlib.Path, *, port: int,
                developer: bool = False) -> ThreadingHTTPServer:
    """Loopback only. A run in progress finishes before the server closes."""
    handler = functools.partial(Handler, saves=Saves(folder), token=secrets.token_urlsafe(32),
                                developer_mode=developer)
    return _Server(("127.0.0.1", port), handler)
