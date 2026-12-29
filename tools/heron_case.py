"""The third theft written by hand: the second one's gameplay, with real pictures.

Usage: py -3.14 tools/heron_case.py <folder> [PORT]

An empty folder starts a new game. With a folder used earlier it goes on where you stopped. To play
again, choose another empty folder. tools/heron_case/case.toml gives everything away.

This is one EXAMPLE and no part of the game. Nothing in src/ knows about it, and it makes and changes
no world: what the player did is in EXAMPLE.heron.json, in the folder. To throw it away, delete
tools/heron_case.py, tools/heron_case/ and tests/test_heron_case.py.

The rules, the clock, the file and the server are those of tools/kitchen_case.py. This file has only
what differs. To swap a picture, replace the file of that name in tools/heron_case/art.
"""
import importlib.util
import pathlib
import sys
from urllib.parse import urlsplit

HERE = pathlib.Path(__file__).with_suffix("")

# A copy of its own, so that what is set below never reaches the second case.
_spec = importlib.util.spec_from_file_location("heron_base", HERE.with_name("kitchen_case.py"))
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

NotPossible, clock, server, read = base.NotPossible, base.clock, base.server, base.read
_KINDS = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
          ".svg": "image/svg+xml", ".webp": "image/webp", ".png": "image/png", ".ttf": "font/ttf"}
FILES = {"/" if file.name == "page.html" else "/" + file.relative_to(HERE).as_posix(): (file, _KINDS[file.suffix])
         for file in sorted(HERE.rglob("*")) if file.suffix in _KINDS}


class Evening(base.Evening):
    """One game: the case, and what the player has done so far."""

    def _accuse(self, who: str, shown: list[str]) -> dict:
        super()._accuse(who, shown)
        if self.ending in ("home", "found"):
            self.ending = "home" if "crack" in self.notes else "found"
        return {}

    def proves(self, shown: set) -> bool:
        """Two of these three: she was not where she said, she had the vase out at 6:18, and she
        had a hand in hiding it."""
        carried = bool({"i4", "n7"} & shown)
        elsewhere = (bool({"e5", "e12"} & shown) or bool({"e2", "e4"} & shown) and carried
                     or "rug" in shown and ("e2" in shown or "step" in self.found))
        had_it = ("photo" in shown and ("e10" in shown or "sealed" in self.found) or "e11" in shown
                  or "news" in shown and (bool({"photo", "photo2", "e3"} & shown) or "camera" in self.found))
        hid_it = "glove" in shown or carried and bool({"crack", "pot", "n8", "slip", "card", "i7", "t9"} & shown)
        return elsewhere + had_it + hid_it >= 2

    # What the page may know

    def shows(self, question: dict) -> str | None:
        """The thing that was found and led to this question."""
        for need in question.get("needs", ()):
            if need[0] != "!":
                led = [need]
            elif need[1:] in self.found:
                pair = next(c for c in self.case["conflict"] if c["id"] == need[1:])
                led = pair["a"] + pair["b"]
            else:
                led = []
            if found := next((i for i in led if i in self.notes and i in self.things), None):
                return found
        return None

    def note(self, which: str) -> dict:
        thing = self.things.get(which)
        if not thing:
            return super().note(which)
        first = self.things.get(thing.get("after"), thing)
        title = first.get("title") or first["name"].capitalize()
        return {"id": which, "from": title + (", closer" if "after" in thing else ""), "text": thing["text"],
                "of": first["id"], "shot": thing.get("shot") or first["shot"], "draw": thing.get("draw"), "stamp": thing.get("stamp")}

    def view(self) -> dict:
        case, told = self.case, self.case["timetable"] in self.notes
        people = []
        for who, p in case["people"].items():
            asks = [{"id": i, "text": q["ask"], "shows": self.shows(q)}
                    for i, q in ((i, self.questions[i]) for i in self.asks(who))]
            people.append({key: p[key] for key in ("name", "role", "about", "box", "solid", "by", "mark",
                                             "foot", "shape")}
                          | {"id": who, "asks": asks,
                             "here": self.here(who) or self.minute >= case["ends"] <= p["leaves"]}
                          | ({"until": clock(p["leaves"])} if told else {}))
        things = [{"id": i, "name": t["name"], "at": t["at"], "by": t["by"], "reach": t.get("reach"),
                   "seen": i in self.notes, "more": bool(self.next_look(i))}
                  for i, t in self.things.items() if "at" in t]
        shown = {"title": case["title"], "place": case["place"], "intro": case["intro"], "floor": case["floor"],
                 "front": case["front"], "light": case["light"], "minutes": case["minutes"], "clock": clock(self.minute),
                 "left": case["ends"] - self.minute, "people": people, "things": things,
                 "notes": [self.note(i) for i in self.notes], "began": bool(self.done)}
        if self.ending:
            shown["ending"] = self._end()
        return shown

    def _end(self) -> dict:
        end = super()._end()
        fate = self.case["vase"]["found" if "crack" in self.notes else "lost"]
        end["text"] = [line.replace("{vase}", fate) for line in end["text"]]
        if end["text"][0].startswith("Walt calls"):  # the second case's own line
            end["text"][0] = f"{self._caller()} calls {self.case['people'][self.accused]['name'].split(' ')[0]}, " \
                             "who comes back through the rain."
        return end

    def _caller(self) -> str:
        last = max(self.case["people"].values(), key=lambda p: p["leaves"])
        return last["name"].split(" ")[0]


class Handler(base.Handler):
    def send_header(self, name: str, value: str) -> None:
        super().send_header(name, value + "; font-src 'self'" if name == "Content-Security-Policy" else value)

    def do_GET(self):
        if urlsplit(self.path).path.startswith("/face/"):  # the second case draws its faces; here they are files
            return self._json(404, {"error": "There is nothing here."})
        return super().do_GET()


base.HERE, base.FILE, base.FILES, base.Evening, base.Handler = HERE, "EXAMPLE.heron.json", FILES, Evening, Handler

if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    base.main(pathlib.Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) == 3 else 8029)
