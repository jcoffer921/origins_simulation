"""The second theft written by hand: a case to walk through, to test how a case should be played.

Usage: py -3.14 tools/kitchen_case.py <folder> [PORT]

An empty folder starts a new game. With a folder used earlier it goes on where you stopped. To play
again, choose another empty folder. tools/kitchen_case/case.toml gives everything away.

This is one EXAMPLE and no part of the game. Nothing in src/ knows about it, and it makes and changes
no world: what the player did is in EXAMPLE.kitchen.json, in the folder. To throw it away, delete
tools/kitchen_case.py, tools/kitchen_case/ and tests/test_kitchen_case.py.

The rules are in Evening, which knows nothing about pages. A game is the list of what the player
did, and is worked out from it each time. The browser is sent only what has been found so far.
"""
import functools
import json
import pathlib
import secrets
import sys
import tomllib
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlsplit

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from origin.knowledge.looks import Look  # noqa: E402
from origin.store import beside  # noqa: E402
from origin.web import portrait  # noqa: E402
from origin.web import server as web  # noqa: E402

HERE = pathlib.Path(__file__).with_suffix("")
FILE = "EXAMPLE.kitchen.json"
MOST = 3  # pieces of evidence
_TOWNS = ROOT / "src" / "origin" / "web" / "assets" / "towns"
FILES = {"/": (HERE / "page.html", "text/html; charset=utf-8"),
         "/play.js": (HERE / "play.js", "text/javascript; charset=utf-8"),
         "/draw.js": (HERE / "draw.js", "text/javascript; charset=utf-8"),
         "/style.css": (HERE / "style.css", "text/css; charset=utf-8"),
         "/conversation.css": (web.CONVERSATION_CSS, "text/css; charset=utf-8"),
         "/maya.png": (ROOT / "docs/design/animations/maya-walk-v1.0/Maya-Atlas.png", "image/png"),
         "/town.webp": (_TOWNS / "oakridge-night.webp", "image/webp")}


class NotPossible(Exception):
    """What was asked for cannot be done now. Safe to show."""


def read() -> dict:
    return tomllib.loads((HERE / "case.toml").read_text("utf-8"))


def clock(minute: int) -> str:
    return f"{(minute // 60 - 1) % 12 + 1}:{minute % 60:02d} {'AM' if minute < 720 else 'PM'}"


class Evening:
    """One game: the case, and what the player has done so far."""

    def __init__(self, case: dict, done=()):
        self.case, self.done = case, []
        self.minute = case["starts"]
        self.notes: list[str] = []  # everything seen and heard, in that order
        self.found: list[str] = []  # the conflicts
        self.accused: str | None = None
        self.evidence: list[str] = []
        self.ending: str | None = None
        self.things = {thing["id"]: thing for thing in case["thing"]}
        self.questions = {question["id"]: question for question in case["question"]}
        for what in done:
            self.do(*what)

    # What can be done now

    def here(self, who: str) -> bool:
        return self.minute < self.case["people"][who]["leaves"]

    def knows(self, needs: list[str]) -> bool:
        return not needs or any(need[1:] in self.found if need[0] == "!" else need in self.notes
                                for need in needs)

    def asks(self, who: str) -> list[str]:
        return [i for i, q in self.questions.items()
                if q["who"] == who and i not in self.notes and self.knows(q.get("needs"))]

    def next_look(self, place: str) -> str | None:
        """What a look at this thing would show that has not been seen yet."""
        return next((i for i, thing in self.things.items()
                     if i not in self.notes and (i == place or thing.get("after") == place)), None)

    def moves(self) -> list[tuple]:
        """Every look and question that is possible now. Comparing is not listed: it always is."""
        looks = [("look", i) for i, thing in self.things.items() if "at" in thing and self.next_look(i)]
        return looks + [("ask", i) for who in self.case["people"] if self.here(who) for i in self.asks(who)]

    # Doing it

    def do(self, what: str, *which) -> dict:
        """Do one thing. What came of it, for the page."""
        action = {"look": self._look, "ask": self._ask, "compare": self._compare,
                  "accuse": self._accuse, "let go": self._let_go}.get(what)
        if self.ending:
            raise NotPossible("The evening is over.")
        if not action:
            raise NotPossible("That cannot be done.")
        if self.minute >= self.case["ends"] and what in ("look", "ask", "compare"):
            raise NotPossible("It is eight o'clock. There is no time left.")
        before = self.minute
        result = action(*which)
        self.done.append([what, *which])
        gone = [person["gone"] for person in self.case["people"].values()
                if before < person["leaves"] <= self.minute and person["leaves"] < self.case["ends"]]
        return result | {"gone": gone}

    def _spend(self, what: str) -> None:
        self.minute = min(self.case["ends"], self.minute + self.case["minutes"][what])

    def _look(self, place: str) -> dict:
        found = self.next_look(place) if "at" in self.things.get(place, ()) else None
        if not found:
            raise NotPossible("There is nothing more to see there.")
        self._spend("look")
        self.notes.append(found)
        return {"note": found}

    def _ask(self, question: str) -> dict:
        if question not in self.questions:
            raise NotPossible("Nobody can be asked that.")
        who = self.questions[question]["who"]
        if not self.here(who) or question not in self.asks(who):
            raise NotPossible("They cannot be asked that now.")
        self._spend("ask")
        self.notes.append(question)
        return {"note": question}

    def _compare(self, one: str, other: str) -> dict:
        if one == other or not {one, other} <= set(self.notes):
            raise NotPossible("Choose two different things from the notebook.")
        found = next((c["id"] for c in self.case["conflict"]
                      if (one in c["a"] and other in c["b"]) or (other in c["a"] and one in c["b"])), None)
        if found in self.found:  # never sold twice
            return {"known": True}
        before = {who: self.asks(who) for who in self.case["people"]}
        self._spend("compare")
        if found:
            self.found.append(found)
        return {"found": bool(found), "new": [who for who in before if set(self.asks(who)) - set(before[who])]}

    def _accuse(self, who: str, shown: list[str]) -> dict:
        if who not in self.case["people"]:
            raise NotPossible("There is nobody by that name here.")
        if len(shown) > MOST or len(set(shown)) != len(shown) or not set(shown) <= set(self.notes):
            raise NotPossible("Show up to three different things from the notebook.")
        self.accused, self.evidence = who, list(shown)
        if who != self.case["thief"]:
            self.ending = "wrong"
        elif not self.proves(set(shown)):
            self.ending = "weak"
        else:
            self.ending = "home" if {"w8", "j6", "photo2"} & set(self.notes) else "found"
        return {}

    def _let_go(self) -> dict:
        self.ending = "nobody"
        return {}

    def proves(self, shown: set) -> bool:
        """She was secretly there that morning, and either she touched the false jar or it was
        already false by one o'clock, before anybody else could have done it."""
        said_eleven = "j2" in shown
        there = (bool({"j4", "j11"} & shown)
                 or "under" in shown and (bool({"j2", "p4", "prep"} & shown) or "soup" in self.found)
                 or "p6" in shown and (said_eleven or "station" in shown or "mug" in self.found))
        touched = bool({"lid", "j7", "j10"} & shown) or ("jar" in shown and bool({"board", "station", "under"} & shown))
        early = bool({"rolls", "p3", "d4", "j9"} & shown)
        return there and (touched or early)

    # What the page may know

    def note(self, which: str) -> dict:
        thing = self.things.get(which)
        if thing:
            first = self.things.get(thing.get("after"), thing)
            return {"id": which, "from": first["name"].capitalize() + (", closer" if "after" in thing else ""),
                    "text": thing["text"], "seen": True}
        said = self.questions[which]
        return {"id": which, "from": self.case["people"][said["who"]]["name"], "asked": said["ask"],
                "text": said["answer"], "who": said["who"]}

    def view(self) -> dict:
        case = self.case
        people = [{"id": who, "name": p["name"], "about": p["about"], "x": p["x"], "y": p["y"],
                   "here": self.here(who) or (self.minute >= case["ends"] <= p["leaves"]), "colors": colors(p["look"]),
                   "asks": [{"id": i, "text": self.questions[i]["ask"]} for i in self.asks(who)]}
                  for who, p in case["people"].items()]
        things = [{"id": i, "name": t["name"], "kind": t["kind"], **t["at"],
                   "seen": i in self.notes, "more": bool(self.next_look(i))}
                  for i, t in self.things.items() if "at" in t]
        shown = {"title": case["title"], "intro": case["intro"], "floor": case["floor"],
                 "minutes": case["minutes"], "clock": clock(self.minute),
                 "left": case["ends"] - self.minute, "people": people, "things": things,
                 "notes": [self.note(i) for i in self.notes], "began": bool(self.done)}
        if self.ending:
            shown["ending"] = self._end()
        return shown

    def _end(self) -> dict:
        end, named = self.case["end"][self.ending], self.case["people"].get(self.accused, {}).get("name", "")
        hurt = self.case["hurt"].get(self.accused, "")
        text = [line.replace("{hurt}", hurt).replace("{named}", named.split(" ")[0]) for line in end["text"]]
        if self.accused and not self.here(self.accused) and self.minute < self.case["ends"]:
            text.insert(0, f"Walt calls {named.split(' ')[0]}, who comes back in.")
        return {"title": end["title"], "won": end["won"], "text": text, "happened": self.case["happened"],
                "clues": [{"what": clue["what"], "found": bool(set(clue["notes"]) & set(self.notes))}
                          for clue in self.case["clue"]],
                "shown": [self.note(i) for i in self.evidence]}


def colors(look: dict) -> dict:
    """The same skin, hair and top as in the portrait, for the small figure."""
    hair = portrait._HAIR[look["color"]] if look["grey"] < 2 else portrait._WHITE
    skin, cloth = portrait.SKIN[look["skin"]], portrait._CLOTH[look["cloth"]]
    named = {"skin": skin, "shade": tuple(v * 11 // 20 for v in skin), "hair": hair[1], "light": hair[2],
             "top": cloth[0], "fold": cloth[1]}
    return {key: "#%02x%02x%02x" % value for key, value in named.items()} | {
        "style": look["hair"], "beard": bool(look["beard"])}


def face(case: dict, who: str) -> bytes:
    look = case["people"][who]["look"]
    return portrait.draw(Look(**look | {"beard": look["beard"] or None}))


# The file, and the pages

def load(folder: pathlib.Path) -> tuple[Evening, list | None]:
    """The game as it was left, and where the player stood."""
    file = folder / FILE
    if not file.exists():
        return Evening(read()), None
    try:
        kept = json.loads(file.read_text("utf-8"))
        at = kept["at"]
        if kept.keys() != {"done", "at"} or not (at is None or _place(at)):
            raise ValueError
        return Evening(read(), kept["done"]), at
    except (OSError, ValueError, KeyError, TypeError, AttributeError, NotPossible):
        raise NotPossible(f"{FILE} cannot be read. It is left as it is. To play from the start, "
                          "choose another empty folder.") from None


def _place(at) -> bool:
    return (isinstance(at, list) and len(at) == 2
            and all(type(value) in (int, float) and 0 <= value < 2000 for value in at))


class Handler(BaseHTTPRequestHandler):
    timeout = 30

    def __init__(self, *args, folder: pathlib.Path, token: str):
        self.folder, self.token = folder, token
        super().__init__(*args)

    def log_message(self, *_):
        pass

    def _send(self, status: int, data: bytes, kind: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; "
                         "style-src 'self'; img-src 'self'; connect-src 'self'")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        self.end_headers()
        self.wfile.write(data)

    def _json(self, status: int, what: dict) -> None:
        self._send(status, json.dumps(what).encode(), "application/json")

    def _ours(self) -> bool:
        port = self.server.server_address[1]
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def do_GET(self):
        path = urlsplit(self.path).path
        if not self._ours():
            return self._json(403, {"error": "This request is not allowed."})
        if path in FILES:
            file, kind = FILES[path]
            return self._send(200, file.read_bytes(), kind)
        case = read()
        who = path.removeprefix("/face/").removesuffix(".png")
        if path == f"/face/{who}.png" and who in case["people"]:
            return self._send(200, face(case, who), "image/png")
        if path == "/state":
            try:
                with web._TURN:
                    game, at = load(self.folder)
            except NotPossible as error:
                return self._json(400, {"error": str(error)})
            return self._json(200, game.view() | {"at": at, "token": self.token})
        return self._json(404, {"error": "There is nothing here."})

    def do_POST(self):
        length = self.headers.get("Content-Length") or "0"
        length = int(length) if length.isascii() and length.isdigit() else 10_001
        body = self.rfile.read(length) if length <= 10_000 else b""
        if not self._ours() or not secrets.compare_digest(
                self.headers.get("X-Token", "").encode(), self.token.encode()):
            return self._json(403, {"error": "This request is not allowed."})
        try:
            asked = json.loads(body)
            what, at = asked.get("do"), asked["at"]
            if not _place(at) or not (what is None or isinstance(what, list) and what):
                raise ValueError
            with web._TURN:
                game, _ = load(self.folder)
                result = game.do(*what) if what else {}
                self.folder.mkdir(parents=True, exist_ok=True)
                beside.write(self.folder / FILE, json.dumps({"done": game.done, "at": at}), aside=False)
        except NotPossible as error:
            return self._json(400, {"error": str(error)})
        except (ValueError, KeyError, TypeError, AttributeError):
            return self._json(400, {"error": "That was not understood."})
        return self._json(200, {"result": result, "state": game.view()})


def server(folder: pathlib.Path, *, port: int):
    handler = functools.partial(Handler, folder=folder, token=secrets.token_urlsafe(32))
    return web._Server(("127.0.0.1", port), handler)


def main(folder: pathlib.Path, port: int) -> None:
    if folder.exists() and not (folder / FILE).exists() and any(folder.iterdir()):
        raise SystemExit(f"{folder} holds something else. Choose an empty folder.")
    try:
        load(folder)
        serving = server(folder, port=port)
    except NotPossible as error:
        raise SystemExit(str(error))
    except OSError:
        raise SystemExit(f"Port {port} is not available. Add another number after the folder.")
    print(f"Open http://127.0.0.1:{serving.server_address[1]}/  (Ctrl+C to stop)", flush=True)
    try:
        serving.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        serving.server_close()


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    main(pathlib.Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) == 3 else 8028)
