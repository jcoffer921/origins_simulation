"""One theft, written by hand, to play in the browser.

Usage: py -3.14 tools/theft_case.py <folder> [PORT]

An empty folder gets a new world called EXAMPLE and the case. With a folder made earlier it goes on
where you stopped. To play again, choose another empty folder. The words are in
tools/theft_case.toml, which gives everything away.

This is one example and no part of the game: nothing in src/ knows about it, no theft happens in any
world, and asking and naming change only EXAMPLE.case.json, the file of this case beside the save.
To throw it away, delete tools/theft_case* and tests/test_theft_case.py.
"""
import datetime
import functools
import html
import json
import pathlib
import re
import secrets
import sys
import tomllib
from urllib.parse import parse_qs

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from origin.config import default_config  # noqa: E402
from origin.engine import calendar  # noqa: E402
from origin.engine.commands import CommandError, Saves  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.knowledge import player  # noqa: E402
from origin.store import beside, encounters  # noqa: E402
from origin.store.db import open_save  # noqa: E402
from origin.web import pages  # noqa: E402
from origin.web import server as web  # noqa: E402
from origin.world import lines  # noqa: E402
from origin.world.region import BEFORE_HOURS, create_world  # noqa: E402

NAME, SEED, TODAY = "EXAMPLE", 24, datetime.date(2026, 1, 9)
SHOP = "Fairmont Trading 3"
BANNER = "EXAMPLE. The theft in this world was written by hand. Nobody in this world chose it."
e = pages.e


# The case, and what is open in it

def read() -> dict:
    return tomllib.loads(pathlib.Path(__file__).with_suffix(".toml").read_text("utf-8"))


def fill(value, names: dict):
    """The same with everyone's name in place of {sam} and the like."""
    if isinstance(value, str):
        return value.format_map(names)
    if isinstance(value, list):
        return [fill(item, names) for item in value]
    return {key: fill(item, names) for key, item in value.items()} if isinstance(value, dict) else value


def _said(case: dict, heard: str) -> dict:
    """What was heard, as {who, short, answer, leads}. "thomas<s4" is s4 put to Thomas in vain."""
    for note in case["question"] + case["put"]:
        if note["id"] == heard:
            return note
    who, _, what = heard.partition("<")
    if who not in case["people"] or not what or "<" in what:
        raise KeyError(heard)
    return {"id": heard, "who": who, "short": "", "leads": [], "about": _said(case, what),
            "answer": case["people"][who]["shrug"]}


def met(case: dict, heard: list[str]) -> list[str]:
    """Who can be talked to, in the order of the file."""
    known = {*case["start"], *(who for i in heard for who in _said(case, i).get("opens", ()))}
    return [who for who in case["people"] if who in known]


def open_to(case: dict, heard: list[str]) -> list[str]:
    """Every question that can be asked by now, and everything that would get an answer if put."""
    known = met(case, heard)
    return [note["id"] for note in case["question"] + case["put"] if note["who"] in known and (
        not (wanted := note.get("needs", note.get("notes"))) or set(wanted) & set(heard))]


# What the player did

def _file(folder: pathlib.Path) -> pathlib.Path:
    return folder / f"{NAME}.case.json"


def load(folder: pathlib.Path, case: dict) -> dict:
    try:
        state = json.loads(_file(folder).read_text("utf-8"))
        sound = (state.keys() == {"heard", "named"} and isinstance(state["heard"], list)
                 and (state["named"] is None or state["named"] in case["people"]))
        [_said(case, heard) for heard in state["heard"]]
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        sound = False
    if not sound:
        raise CommandError(f"{NAME}.case.json cannot be read. It is left as it is. To play from the "
                           "start, choose another empty folder")
    return state


def _keep(folder: pathlib.Path, state: dict) -> None:
    beside.write(_file(folder), json.dumps(state), aside=False)


# The pages

def _names(view, case: dict) -> dict:
    return {who: view.stands(person["id"])["name"].split(" ")[0]
            for who, person in case["people"].items()}


def _path(rest: str = "") -> str:
    return f"/w/{NAME}/case{rest}"


def _page(title: str, body: str, *, back: bool = True, conversation: bool = False) -> str:
    links = f'<p class="links"><a href="{_path()}">Back to the case</a></p>' if back else ""
    return pages.layout(title, links + body, top=f'<p class="developer">{e(BANNER)}</p>',
                        conversation=conversation)


def _left(case: dict, state: dict) -> str:
    left = case["questions"] - len(state["heard"])
    return f"{left or 'No'} question{'' if left == 1 else 's'} left"


def _note(case: dict, heard: list[str], which: str, names: dict) -> str:
    said = _said(case, which)
    if "ask" in said:
        asked = said["ask"]
    else:
        about = said.get("about") or _said(case, next(i for i in said["notes"] if i in heard))
        asked = f"You passed on what {names[about['who']]} said: {about['short']}"
    leads = "".join(f"<li>{e(lead)}</li>" for lead in said["leads"])
    return (f'<p><span class="why">{e(asked)}</span><br>{e(names[said["who"]])} said: '
            f"“{e(said['answer'])}”</p>") + (
        f'<p class="small">Leads</p><ul>{leads}</ul>' if leads else
        '<p class="small">That led nowhere.</p>')


def _and(words: list[str]) -> str:
    return " and ".join(filter(None, [", ".join(words[:-1]), words[-1]]))


def _new(case: dict, heard: list[str], names: dict) -> str:
    """Whom the last answer gives something new to ask."""
    before, now = (open_to(case, some) for some in (heard[:-1], heard))
    who = {_said(case, i)["who"] for i in now if i not in before and not i.startswith("put")}
    return (f'<p class="note">This gives you something new to ask '
            f"{e(_and([names[one] for one in case['people'] if one in who]))}.</p>") if who else ""


def _asks(case: dict, heard: list[str], who: str) -> list[dict]:
    can = open_to(case, heard)
    return [q for q in case["question"] if q["who"] == who and q["id"] in can and q["id"] not in heard]


def case_page(view, case: dict, state: dict, names: dict) -> str:
    heard, playing = state["heard"], state["named"] is None
    body = "".join(f"<p>{e(text)}</p>" for text in case["intro"])
    if playing:
        rules = "".join(f"<li>{e(rule)}</li>" for rule in case["rules"])
        body += (f"<details{'' if heard else ' open'}><summary>How it works</summary><ul>{rules}</ul>"
                 f"</details><p><strong>{_left(case, state)}</strong></p>")
    else:
        body += f'<p class="note">This case is closed. <a href="{_path("/end")}">How it ended</a></p>'
    rows = []
    for who in met(case, heard):
        person, number = view.stands(case["people"][who]["id"]), len(_asks(case, heard, who))
        rows.append([f'<div class="who">{pages.face(person["look"])}<a href="{_path("/p/" + who)}">'
                     f'{e(person["name"])}</a></div>', e(case["people"][who]["about"]),
                     e(number or "Nothing new")])
    body += pages.table("Who you can talk to", ["Person", "Who they are", "Questions to ask"], rows)
    if playing:
        body += (f'<p>When you know who it was: <a href="{_path("/name")}">name someone</a>. '
                 "You can do that once.</p>")
    body += "<h2>What you have heard</h2>"
    for who in met(case, heard):
        said = [i for i in heard if _said(case, i)["who"] == who]
        if said:
            body += (f'<section class="asked"><h3>{e(view.stands(case["people"][who]["id"])["name"])}'
                     "</h3>" + "".join(_note(case, heard, i, names) for i in said) + "</section>")
    if not heard:
        body += "<p>Nothing yet. Everything people tell you is kept here, in their own words.</p>"
    return _page("The band money", body, back=False)


def person_page(view, case: dict, state: dict, names: dict, who: str, token: str) -> str:
    heard, person = state["heard"], view.stands(case["people"][who]["id"])
    shown = view.profile(case["people"][who]["id"])
    body = (f"<p>{e(case['people'][who]['about'])}</p>"
            f'<p>{pages.link(f"/w/{NAME}/p/{person["id"]}", "Their page in this world")}</p>'
            f"<p><strong>{_left(case, state)}</strong></p>")
    said = [i for i in heard if _said(case, i)["who"] == who]
    if said and said[-1] == heard[-1]:
        body += (f'<section class="asked"><h2>Just now</h2>{_note(case, heard, heard[-1], names)}'
                 f"{_new(case, heard, names)}</section>")
        said = said[:-1]
    if state["named"] is None and len(heard) < case["questions"]:
        hidden = {"token": token, "who": who}
        asks = _asks(case, heard, who)
        body += "<h2>Ask</h2>" + (pages.form(_path("/ask"), hidden, "".join(
            f'<p><button name="question" value="{e(q["id"])}">{e(q["ask"])}</button></p>'
            for q in asks)) if asks else "<p>Nothing new to ask them for now.</p>")
        others = [n for i in heard if "<" not in i and (n := _said(case, i))["who"] != who
                  and f"{who}<{i}" not in heard and not _answered(case, heard, who, i)]
        if others:
            choices = "".join(f'<option value="{e(n["id"])}">{e(names[n["who"]])}: {e(n["short"])}'
                              "</option>" for n in others)
            body += (f"<h2>Tell {e(names[who])} what someone else said</h2><p>This costs a question, "
                     "whether or not it leads anywhere.</p>" + pages.form(_path("/put"), hidden,
                     f'<label>What <select name="note">{choices}</select></label> '
                     "<button>Tell them</button>"))
    if said:
        body += "<h2>Earlier</h2>" + "".join(_note(case, heard, i, names) for i in reversed(said))
    heading = f"{e(shown['age'])}. {e(shown['job'])}."
    return _page(person["name"], pages.conversation(person, heading, body), conversation=True)


def _answered(case: dict, heard: list[str], who: str, what: str) -> bool:
    return any(p["id"] in heard for p in case["put"] if p["who"] == who and what in p["notes"])


def name_page(view, case: dict, token: str) -> str:
    choices = "".join(
        f'<p><label class="who"><input type="radio" name="who" value="{who}" required>'
        f'{pages.face(view.stands(person["id"])["look"])}{e(view.stands(person["id"])["name"])}'
        "</label></p>" for who, person in case["people"].items())
    return _page("Who took the money?", "<p>You can name one person, once. After that nobody answers "
                 "any more questions, and you will see what really happened.</p>"
                 + pages.form(_path("/name"), {"token": token}, choices
                              + "<button>This is who it was</button>"))


def end_page(view, case: dict, state: dict, names: dict) -> str:
    end, right = case["end"], state["named"] == case["thief"]
    body = "".join(f"<p>{e(text)}</p>" for text in end["right" if right else "wrong"])
    body += "<h2>What really happened</h2>" + pages.table(
        "Thursday, January 8", ["When", "What"], [[e(x["when"]), e(x["what"])] for x in end["happened"]])
    heard = set(state["heard"])
    body += pages.table("What pointed to it", ["Clue", ""], [
        [e(clue["what"]), "You heard this" if heard & set(clue["heard"]) else
         "You did not ask about this"] for clue in end["clue"]])
    body += f"<p>You used {len(state['heard'])} of {case['questions']} questions.</p>"
    return _page("You were right" if right else "It was someone else", body)


class Handler(web.Handler):
    """The ordinary pages, and those of the case."""

    def _case(self, conn) -> tuple:
        view, folder = player.PlayerView(conn), self.saves.folder
        case = read()
        state, names = load(folder, case), _names(view, case)
        named = names[state["named"]] if state["named"] else ""
        after = case["end"]["after"].get(state["named"], "").format_map(names)
        return view, fill(case, names | {"named": named, "after": after}), state, names

    def _send(self, status, body="", **options):
        if self.path == f"/w/{NAME}" and status == 200:
            body = body.replace("</h1>", f'</h1><p class="note"><a href="{_path()}">Open the theft case'
                                "</a></p>", 1)
        super()._send(status, body, **options)

    def _world_page(self, conn, slot, rest, query):
        match = re.fullmatch(r"/case(?:/(name|end)|/p/([a-z]+))?", rest)
        if slot != NAME or not match:
            return super()._world_page(conn, slot, rest, query)
        view, case, state, names = self._case(conn)
        what, who = match[1], match[2]
        if who and who in met(case, state["heard"]):
            return self._send(200, person_page(view, case, state, names, who, self.token))
        if what == "name" and state["named"] is None:
            return self._send(200, name_page(view, case, self.token))
        if what == "end" and state["named"]:
            return self._send(200, end_page(view, case, state, names))
        if what or who:
            raise web._NotFound
        return self._send(200, case_page(view, case, state, names))

    def _post(self, url):
        match = re.fullmatch(rf"/w/{NAME}/case/(ask|put|name)", url.path)
        if not match:
            return super()._post(url)
        port = self.server.server_address[1]
        if self.body is None:
            raise web._Forbidden
        fields = {key: values[0] for key, values in parse_qs(self.body.decode()).items()}
        if (self.headers.get("Origin") not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}")
                or not secrets.compare_digest(fields.get("token", "").encode(), self.token.encode())):
            raise web._Forbidden
        case, folder = read(), self.saves.folder
        state, who = load(folder, case), fields.get("who", "")
        heard = state["heard"]
        if state["named"]:
            raise CommandError("You have already named someone, so this case is closed")
        if match[1] == "name":
            if who not in case["people"]:
                raise web._NotFound
            _keep(folder, state | {"named": who})
            return self._send(303, location=_path("/end"))
        new = self._wanted(case, heard, match[1], who, fields)
        if new not in heard:
            if len(heard) >= case["questions"]:
                raise CommandError("You have no questions left. You can still name someone")
            _keep(folder, state | {"heard": [*heard, new]})
        return self._send(303, location=_path(f"/p/{who}"))

    @staticmethod
    def _wanted(case: dict, heard: list[str], how: str, who: str, fields: dict) -> str:
        """What this would add to what was heard."""
        if who not in met(case, heard):
            raise web._NotFound
        if how == "ask":
            question = fields.get("question", "")
            if question not in {q["id"] for q in case["question"] if q["who"] == who
                                } & set(open_to(case, heard)):
                raise web._NotFound
            return question
        what = fields.get("note", "")
        if what not in heard or "<" in what or _said(case, what)["who"] == who:
            raise web._NotFound
        return next((p["id"] for p in case["put"] if p["who"] == who and what in p["notes"]),
                    f"{who}<{what}")


# Making it, and playing it

def make(folder: pathlib.Path) -> None:
    if folder.exists() and any(folder.iterdir()):
        raise SystemExit(f"{folder} is not empty")
    case, saves = read(), Saves(folder)
    create_world(saves.path(NAME), seed=SEED, social=False, preset=BEFORE_HOURS)
    store = open_save(saves.path(NAME))
    encounters.begin(store, lines.read(), example=True)  # so that every page says it is an example
    advance(store, default_config(), calendar.to_time(TODAY))
    for who, person in case["people"].items():
        found = store.conn.execute(
            "SELECT n.sex, n.birth_time FROM npc n JOIN job j ON j.npc_id = n.id AND j.ended IS NULL"
            " JOIN workplace w ON w.id = j.workplace_id AND w.name = ? WHERE n.id = ?",
            (SHOP, person["id"])).fetchone()
        if not found or (found[0], calendar.age(found[1], store.sim_time)) != (person["sex"], person["age"]):
            store.close()
            raise SystemExit("New worlds are made differently now, so this case no longer fits its people.")
    store.close()
    _keep(folder, {"heard": [], "named": None})


def server(folder: pathlib.Path, *, port: int):
    pages.EXAMPLE = BANNER
    handler = functools.partial(Handler, saves=Saves(folder), token=secrets.token_urlsafe(32),
                                developer_mode=False)
    return web._Server(("127.0.0.1", port), handler)


def main(folder: pathlib.Path, port: int) -> None:
    if not _file(folder).exists():
        make(folder)
    try:
        serving = server(folder, port=port)
    except OSError:
        raise SystemExit(f"Port {port} is not available. Add another number after the folder.")
    print(f"Open http://127.0.0.1:{port}{_path()}  (Ctrl+C to stop)", flush=True)
    try:
        serving.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        serving.server_close()


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    main(pathlib.Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) == 3 else 8027)
