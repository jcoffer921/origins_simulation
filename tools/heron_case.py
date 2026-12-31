"""The third theft written by hand: the second one's gameplay, with real pictures.

Usage: py -3.14 tools/heron_case.py <folder> [PORT] [--moving]

An empty folder starts a new game. With a folder used earlier it goes on where you stopped. After the
end it offers to play again, and the finished evening is kept beside the new one. tools/heron_case/case.toml gives everything away.

With --moving the people move a little in place (tools/heron_case/motion.js), and P switches that off and
on. It is a test, it is never evidence, and it is not kept in the file.

This is one EXAMPLE and no part of the game. Nothing in src/ knows about it, and it makes and changes
no world: what the player did is in EXAMPLE.heron.json, in the folder. To throw it away, delete
tools/heron_case.py, tools/heron_case/ and tests/test_heron_case.py.

The rules, the clock, the file and the server are those of tools/kitchen_case.py. This file has only
what differs, above all how somebody is accused. The music is made in tools/heron_case/music.js. To swap a picture, replace the file of that name in tools/heron_case/art.
"""
import importlib.util
import json
import pathlib
import secrets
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
FILES["/conversation.css"] = base.FILES["/conversation.css"]


MOST = 4  # notes in a theory
LINES = (2, 2, 1)  # an older evening has the lines WHO, HOW and WHY instead, with so many
NOTICE = 30  # minutes before the end
WHY = {"crack", "dent", "letter", "i8", "e8", "e9", "e13"}  # and what was a good reason on the last of them


class Evening(base.Evening):
    """One game: the case, and what the player has done so far.

    Accusing takes three steps. The player fills in a theory, which can be changed at any time. They
    say it to that person, who answers once. Then they hold to it, or step back."""

    moving = False  # small movements in place, for everybody alike

    def __init__(self, case: dict, done=()):
        self.theory: list = [None, []]  # the person, and the notes that show it was them
        self.why: list | None = None  # the line WHY of an older evening, until it goes on under these rules
        self.facing: dict | None = None  # who has just answered, and waits to hear what comes next
        self.cool: dict[str, int] = {}  # who has been stepped back from, and how often they answered since
        self.tones: dict[str, str] = {}
        self.spent = {what: [0, 0] for what in case["minutes"]}  # how often, and how many minutes
        self.replies = {reply["id"]: reply for reply in case["reply"]}
        self.replaying = True
        super().__init__(case, done)
        self.replaying = False
        self._renew()

    def do(self, what: str, *which) -> dict:
        """Do one thing. What came of it, for the page."""
        action = {"look": self._look, "ask": self._ask, "compare": self._compare, "theory": self._theory, "say": self._say,
                  "accuse": self._accuse, "step back": self._step_back, "let go": self._let_go}.get(what)
        late = self.minute >= self.case["ends"]
        if self.ending:
            raise NotPossible("The evening is over.")
        if not action:
            raise NotPossible("That cannot be done.")
        if self.facing and what not in ("accuse", "step back") and not (late and what == "let go"):
            raise NotPossible("They have answered you. Decide that first.")
        if late and what in ("look", "ask", "compare", "step back"):
            raise NotPossible("It is eight o'clock. There is no time left.")
        before = self.minute
        result = action(*which)
        if what == "theory" and self.done and self.done[-1][0] == "theory":  # only the last one counts
            self.done.pop()
        self.done.append([what, *which])
        if not self.replaying:
            self._renew()
        gone = [person["gone"] for person in self.case["people"].values()
                if before < person["leaves"] <= self.minute and person["leaves"] < self.case["ends"]]
        if before < self.case["ends"] - NOTICE <= self.minute:
            result = result | {"notice": self._notice()}
        return result | {"gone": gone}

    def _spend(self, what: str) -> None:
        before = self.minute
        super()._spend(what)
        self.spent[what][0] += 1
        self.spent[what][1] += self.minute - before

    def _notice(self) -> str:
        """Once, with half an hour left. Whether a person and any notes are chosen, and not whether they are any good."""
        who, notes = self.theory
        has = (("a person and notes" if notes else "a person, but no notes yet") if who else
               "notes, but no person yet" if notes else "no person and no notes yet")
        return (f"It is {clock(self.minute)}, and {self.case['ends'] - self.minute} minutes are left. "
                f"Your theory has {has}.")

    def _ask(self, question: str) -> dict:
        result = super()._ask(question)
        who = self.questions[question]["who"]
        if who in self.cool:
            tones = self.case["people"][who]["cool"]
            self.tones[question] = tones[self.cool[who] % len(tones)]
            self.cool[who] += 1
        return result

    def _theory(self, who: str | None, *lines: list[str]) -> dict:
        """One list of notes. An older evening that is read again has three, and is judged as it was then."""
        if who is not None and who not in self.case["people"]:
            raise NotPossible("There is nobody by that name here.")
        old = self.replaying and len(lines) == len(LINES)
        most = LINES if old else (MOST,)
        if len(lines) != len(most) or any(type(line) is not list or len(line) > n for line, n in zip(lines, most)):
            raise NotPossible(f"A theory is a person and up to {MOST} notes.")
        notes = [note for line in lines for note in line]
        if len(set(notes)) != len(notes) or not set(notes) <= set(self.notes):
            raise NotPossible("Fill in different things from the notebook.")
        self.theory, self.why = [who, notes], list(lines[-1]) if old else None
        return {}

    def _renew(self) -> None:
        """An older evening goes on with as many of its notes as fit. One that is over stays as it was,
        and so does an accusation until it is decided."""
        if self.why is None or self.facing or self.ending:
            return
        self.theory, self.why = [self.theory[0], self.theory[1][:MOST]], None
        if self.done[-1][0] == "theory":
            self.done.pop()
        self.done.append(["theory", self.theory[0], list(self.theory[1])])

    def _shown(self) -> set:
        return set(self.theory[1])

    def _say(self) -> dict:
        who = self.theory[0]
        if not who:
            raise NotPossible("Choose a person first.")
        reply = next((i for i, r in self.replies.items() if r["who"] == who and i not in self.notes
                      and ("when" not in r or self._shown() & set(r["when"]))
                      and not set(r.get("unless", ())) & set(self.notes)), None)
        self.facing = {"who": who, "text": self.replies[reply]["answer"] if reply else self.case["again"][who],
                       "called": None if self.here(who) or self.case["people"][who]["leaves"] >= self.case["ends"] else
                       f"{self._caller()} calls {self._first(who)}, who comes back through the rain."}
        if reply:
            self.notes.append(reply)
        return {"note": reply}

    def _step_back(self) -> dict:
        if not self.facing:
            raise NotPossible("There is nobody to step back from.")
        self._spend("step")
        self.cool.setdefault(self.facing["who"], 0)
        self.facing = None
        return {}

    def _accuse(self) -> dict:
        if not self.facing:
            raise NotPossible("They have to hear it first.")
        self.facing = None
        if self.theory[0] != self.case["thief"]:
            self.ending = "wrong"
        elif len(self._holds()) < 2:
            self.ending = "weak"
        else:
            astray = self.why and not set(self.why) & WHY  # only in an older evening
            self.ending = "home" if "crack" in self.notes and not astray else "found"
        return {}

    def _let_go(self) -> dict:
        self.facing = None
        return super()._let_go()

    def proves(self, shown: set) -> bool:
        return len(self.kinds(shown)) >= 2

    def _holds(self) -> list[str]:
        return self.kinds(self._shown())

    def kinds(self, shown: set) -> list[str]:
        """What it shows of these three, and two are enough: she was not where she said, she had the
        vase out at 6:18, and she had a hand in hiding it."""
        carried = bool({"i4", "n7", "i13"} & shown)
        outside = bool({"e2", "re4"} & shown)
        elsewhere = (bool({"e5", "e12", "e19"} & shown) or (outside or bool({"e4", "re3"} & shown)) and carried
                     or "rug" in shown and (outside or "step" in self.found))
        had_it = ("photo" in shown and ("e10" in shown or "sealed" in self.found) or bool({"e11", "e18"} & shown)
                  or {"re2", "t12"} <= shown
                  or "news" in shown and (bool({"photo", "photo2", "e3"} & shown) or "camera" in self.found))
        hid_it = ("glove" in shown or "t14" in shown and bool({"crack", "plant", "pot", "n8", "t10"} & shown)
                  or carried and bool({"crack", "pot", "n8", "slip", "card", "i7", "t9", "t14"} & shown))
        return [name for name, held in (("elsewhere", elsewhere), ("had_it", had_it), ("hid_it", hid_it)) if held]

    def _point(self) -> str:
        """The exact point where the theory broke or held."""
        who, held = self.theory[0], self.case["held"]
        if not who:
            return held["nobody"]
        if who != self.case["thief"]:
            return next(b["text"] for b in self.case["break"]
                        if b["who"] == who and ("when" not in b or self._shown() & set(b["when"])))
        holds = self._holds()
        if len(holds) < 2:
            return held[holds[0]] if holds else held["nothing"]
        because = [held["because_" + name] for name in holds]
        text = (", ".join(because[:-1]) + " and " + because[-1]).removeprefix("she")
        reason = held["seen"] if self.ending == "home" else "" if "crack" in self.notes else held["unseen"]
        return f"{held['won']}{self._first(who)}{text}. {reason}".strip()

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
        if which in self.replies:
            said = self.replies[which]
            return {"id": which, "from": self.case["people"][said["who"]]["name"], "asked": "You took the heron vase.",
                    "text": said["answer"], "who": said["who"]}
        if not thing:
            return super().note(which) | {"tone": self.tones.get(which)}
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
            people.append({key: p[key] for key in ("name", "role", "box", "solid", "by", "mark",
                                             "foot", "shape")}
                          | {"id": who, "asks": asks, "about": p["cooled" if who in self.cool else "about"],
                             "here": self.here(who) or self.minute >= case["ends"] <= p["leaves"]}
                          | ({"until": clock(p["leaves"])} if told else {}))
        things = [{"id": i, "name": t["name"], "at": t["at"], "by": t["by"], "reach": t.get("reach"),
                   "seen": i in self.notes, "more": bool(self.next_look(i))}
                  for i, t in self.things.items() if "at" in t]
        shown = {"title": case["title"], "place": case["place"], "intro": case["intro"], "floor": case["floor"],
                 "front": case["front"], "light": case["light"], "minutes": case["minutes"], "clock": clock(self.minute),
                 "left": case["ends"] - self.minute, "people": people, "things": things,
                 "notes": [self.note(i) for i in self.notes],
                 "timeline": [one for i in self.notes for one in case["when"] if one["note"] == i], "began": bool(self.done),
                 "theory": {"who": self.theory[0], "notes": self.theory[1]}, "facing": self.facing}
        if self.moving:
            shown["moving"] = True
        if self.ending:
            shown["ending"] = self._end()
        return shown

    def _end(self) -> dict:
        accused, end = self.theory[0], self.case["end"][self.ending]
        fate = self.case["vase"]["found" if "crack" in self.notes else "lost"]
        words = {"{vase}": fate, "{hurt}": self.case["hurt"].get(accused, ""),
                 "{named}": self._first(accused) if accused else ""}
        text = end["text"]
        for word, value in words.items():
            text = [line.replace(word, value) for line in text]
        return {"title": end["title"], "won": end["won"], "said": self.ending != "nobody", "point": self._point(),
                "text": text, "spent": self.spent, "happened": self.case["happened"],
                "clues": [{"what": clue["what"], "found": bool(set(clue["notes"]) & set(self.notes))}
                          for clue in self.case["clue"]]}

    def _first(self, who: str) -> str:
        return self.case["people"][who]["name"].split(" ")[0]

    def _caller(self) -> str:
        return self._first(max(self.case["people"], key=lambda who: self.case["people"][who]["leaves"]))


class Handler(base.Handler):
    def send_header(self, name: str, value: str) -> None:
        super().send_header(name, value + "; font-src 'self'" if name == "Content-Security-Policy" else value)

    def do_POST(self):
        if urlsplit(self.path).path != "/again":
            return super().do_POST()
        length = self.headers.get("Content-Length") or "0"
        self.rfile.read(min(int(length), 100) if length.isascii() and length.isdigit() else 0)
        if not self._ours() or not secrets.compare_digest(self.headers.get("X-Token", "").encode(), self.token.encode()):
            return self._json(403, {"error": "This request is not allowed."})
        try:
            with base.web._TURN:
                again(self.folder)
        except NotPossible as error:
            return self._json(400, {"error": str(error)})
        return self._json(200, {})


def again(folder: pathlib.Path) -> None:
    """A new game in the same folder. The finished one is kept under another name."""
    if not base.load(folder)[0].ending:
        raise NotPossible("This evening is not over.")
    number, file = 1, folder / base.FILE
    while (kept := file.with_suffix(f".played-{number}.json")).exists():
        number += 1
    base.beside.write(kept, file.read_text("utf-8"), aside=False)
    base.beside.write(file, json.dumps({"done": [], "at": None}), aside=False)


base.HERE, base.FILE, base.FILES, base.Evening, base.Handler = HERE, "EXAMPLE.heron.json", FILES, Evening, Handler


def arguments(given: list[str]) -> tuple[str, int, bool]:
    """The folder, the port and whether people move."""
    rest = [one for one in given if one != "--moving"]
    if len(rest) not in (1, 2) or any(one.startswith("--") for one in rest):
        raise SystemExit(__doc__)
    return rest[0], int(rest[1]) if len(rest) == 2 else 8029, len(rest) < len(given)


if __name__ == "__main__":
    folder, port, Evening.moving = arguments(sys.argv[1:])
    base.main(pathlib.Path(folder), port)
