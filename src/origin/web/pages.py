"""HTML from view data. Every value is escaped here; nothing reads the world."""
import base64
import datetime
import json
import re
from html import escape, unescape
from urllib.parse import urlencode

from origin.engine import versions
from origin.engine.occupations import studied
from origin.knowledge.looks import Look
from origin.store.asked import FOREIGN
from origin.web import portrait
from origin.web.viewer import CHOICES
from origin.world import lines as words


NOT_BUILT = "Not built yet"
OLD_WORLD = ("This world was made before working lives existed, so nobody in it goes to school or "
             "works, and none of that can be added now.")
FIRST_STEP = ("This world was made before school, training, leaving work and retiring were built. "
              "Nobody in it has a date for any of them, so it cannot be continued.")
PART_ONE = ("This world was made before workplaces could grow, shrink, close and open. Nothing in it "
            "says whom each workplace served at the start, so it cannot be continued.")
PART_TWO = ("This world was made before others took over the work of a closed workplace quickly. "
            "It would go on differently now, so it cannot be continued.")
PART_THREE = ("This world was made before high school and promotions were built. Nobody in it has a "
              "date for either, so it cannot be continued.")
COLLEGE = ("This world was made when people who had dropped out of high school could go to college. "
           "They no longer can, so it cannot be continued.")
NO_SOCIAL_LIFE = ("This world was made before social life. It goes on as it always has, and no small "
                  "moments between people will appear in it.")
EXAMPLE = ("EXAMPLE. These small moments were written by hand to show this page. Nobody in this world "
           "chose them.")
NEW_WORLD = "To see working lives, make a new test world: choose New World in the menu."
_MADE_BEFORE = {"work": "Made before working lives existed",
                "school": "Made before school and retiring were built",
                "demand": "Made before jobs were lost and created",
                "closures": "Made by an earlier rule for closed workplaces",
                "high school": "Made before high school and promotions were built",
                "college": "Made when college was open to people who dropped out of high school"}
# (from this age, name). CONFIRMED, and only for reading: the names are those of N-014, which
# sets no ages, and nothing in the world depends on these.
STAGES = ((65, "Elderhood"), (45, "Later adulthood"), (30, "Adulthood"), (18, "Early adulthood"),
          (13, "Adolescence"), (3, "Childhood"), (0, "Infancy"))
_WORDS = {
    "birth": "Born", "death": "Died", "partnership": "Became partners",
    "partnership_end": "Partnership ended", "restoration": "Restored to life",
    "school_start": "Started school", "high_school_start": "Started high school",
    "school_finish": "Graduated high school", "school_leave": "Dropped out of high school",
    "hiring": "Hired", "new_post": "Moved to", "step_down": "Stepped down to",
    "grade": "Promoted", "left_job": "Left job",
    "job_loss": "Lost a job", "retirement": "Retired", "move": "Moved", "migration": "Moved away",
    "illness": "Illness", "injury": "Injury", "adoption": "Adopted",
    "carer_change": "Change of carer", "closure": "Workplace announced that it will close",
    "workplace_opened": "New workplace"}
_CHANGES_SHOWN = 5
_NOTHING_PUBLIC = "Nothing public is recorded"
_SMALL_SHOWN = 3
# Town -> its scenes by day and by night. Millbrook's night scene shows rain, and the game has no
# weather, so its day scene is darkened instead.
OLDER_SCENES = {"Millbrook": ("millbrook-day",), "Fairmont": ("fairmont-day", "fairmont-night"),
                "Oakridge": ("oakridge-day", "oakridge-night")}
# From preset 16 on, the farm town is Fairmont and the one with the railway station Oakridge. A picture
# keeps the name of its file, and a world the pictures it was made with (CONFIRMED, 2026-12-31).
SCENES = OLDER_SCENES | {"Fairmont": OLDER_SCENES["Oakridge"], "Oakridge": OLDER_SCENES["Fairmont"]}


def scenes(preset: int | None) -> dict[str, tuple]:
    """The pictures for a world made by this version of the recipe."""
    return SCENES if preset is not None and preset >= 16 else OLDER_SCENES


def e(value) -> str:
    return escape(str(value), quote=True)


def _page(title: str, inside: str, kind: str = "", *, conversation: bool = False) -> str:
    """The server adds the player's settings to the html element."""
    style = '<link rel="stylesheet" href="/conversation.css">' if conversation else ""
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>{e(title)}</title>"
            f'<link rel="stylesheet" href="/style.css">{style}</head><body{kind}>{inside}</body></html>')


def layout(title: str, body: str, *, developer: bool = False, top: str = "",
           conversation: bool = False) -> str:
    """`top` goes above the heading."""
    banner = ('<p class="developer">DEVELOPER VIEW: engine truth, not player knowledge</p>'
              if developer else "")
    return _page(f"{title} — First Century",
                 '<header><a href="/menu">Menu</a> <a href="/worlds">Saved worlds</a> '
                 '<span class="label">PROTOTYPE</span></header>'
                 f"{banner}<main>{top}<h1>{e(title)}</h1>{body}</main>"
                 f"<footer>{e(versions.describe())}</footer>", conversation=conversation)


def _front(title: str, inside: str) -> str:
    """A page of the title screen and menu, over the night street."""
    return _page(title, f'<main>{inside}</main><footer><span class="label">PROTOTYPE</span> '
                        f"{e(versions.describe())}</footer>", ' class="front"')


def _name(heading: str) -> str:
    return (f'<{heading} class="game"><span>First Century</span> <span>Before Origin</span>'
            f"</{heading}>")


def _panel(title: str, inside: str) -> str:
    return _front(f"{title} — First Century",
                  _name("p") + f'<div class="panel"><h1>{e(title)}</h1>{inside}'
                  '<p><a href="/menu">Back to the menu</a></p></div>')


def title() -> str:
    return _front("First Century: Before Origin", _name("h1")
                  + '<a class="start" href="/menu" autofocus>Press Enter or click to start</a>')


def menu(last: str | None, token: str, library: bool = False) -> str:
    """`last` is the world that Continue opens, and `library` whether its library can be visited."""
    first, second = ("", " autofocus") if last is None else (" autofocus", "")
    going_on = ('<span aria-disabled="true" title="No saved world yet">Continue</span>'
                if last is None else f'<a href="/w/{e(last)}"{first}>Continue</a>')
    return _front("Menu — First Century", _name("h1") + '<nav class="panel menu" aria-label="Menu">'
                  f'{going_on}{library_link(last) if library else ""}<a href="/new"{second}>New World</a><a href="/worlds">Load World</a>'
                  '<hr><a href="/settings">Settings</a>'
                  + form("/quit", {"token": token}, "<button>Quit</button>") + "</nav>")


def library_link(slot: str) -> str:
    return f'<a href="/w/{e(slot)}/library">Millbrook Library</a>'


def library(at: str, token: str, back: str = "", label: str = "PROTOTYPE") -> str:
    """The room itself is drawn by a script, the only one in the game. `at` is where its world is
    asked, and `back` the page of that world."""
    away = f'<a id="back" href="{e(back)}">Back to the world</a>' if back else ""
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            "<title>Millbrook Library — First Century</title>"
            '<link rel="stylesheet" href="/library/style.css">'
            '<link rel="stylesheet" href="/library/panel.css"></head>'
            f'<body data-at="{e(at)}" data-token="{e(token)}">'
            '<canvas id="room" tabindex="0" role="application" aria-label="The Millbrook Library, '
            "seen from above. Walk with W, A, S and D, or click a spot. Beside somebody, E talks to "
            f'them."></canvas>{away}'
            f"<p id=\"keys\">{e(label)} <i>·</i> <b>WASD</b> or click: walk <i>·</i> <b>Wheel</b>: "
            "closer, whole room <i>·</i> <b>E</b>: talk, or look at the photo table</p>"
            '<section id="photos" role="dialog" aria-labelledby="title" hidden>'
            '<h1 id="title">Millbrook in Pictures</h1>'
            "<p>Placeholder. The photos will be here later.</p><p><b>Esc</b>: close</p></section>"
            '<section id="talk" role="dialog" aria-label="Talking" tabindex="-1" hidden></section>'
            '<p id="sorry" hidden>This needs WebGL, which this browser does not offer. Try Edge or '
            "Chrome with hardware acceleration on.</p>"
            '<script src="/library/phaser.min.js"></script>'
            '<script type="module" src="/library/game.js"></script></body></html>')


def new_world(token: str) -> str:
    return _panel("New World", form("/new", {"token": token},
        '<p><label>Name <input name="name" required maxlength="40" pattern="[A-Za-z0-9_\\-]+" '
        'aria-describedby="name-help" autofocus></label><br><small id="name-help">Letters, digits, '
        "- and _, with no spaces.</small></p>"
        '<p><label>Seed <input name="seed" type="number" min="0" value="1" required '
        'aria-describedby="seed-help"></label><br><small id="seed-help">Another number makes '
        "another world. The same number makes the same one again.</small></p>"
        "<button>New test world</button> <small>This takes a few seconds.</small>"))


def settings(chosen: dict, token: str) -> str:
    def choice(name: str, legend: str) -> str:
        return f"<fieldset><legend>{legend}</legend>" + "".join(
            f'<label><input type="radio" name="{name}" value="{value}"'
            f'{" checked" if value == chosen[name] else ""}> {e(text)}</label>'
            for value, text in CHOICES[name].items()) + "</fieldset>"

    return _panel("Settings", form("/settings", {"token": token},
                                   choice("theme", "Colors") + choice("text", "Text size")
                                   + "<button>Save settings</button>"))


def goodbye() -> str:
    return _front("Goodbye — First Century", _name("p") + '<div class="panel"><h1>Goodbye</h1>'
                  "<p>Everything is saved and the game has stopped. You can close this window.</p>"
                  "</div>")


def face(look: dict, size: int = 64, name: str = "") -> str:
    """In a list the name stands beside the picture, so the picture adds nothing to hear."""
    data = base64.b64encode(portrait.draw(Look(**look))).decode()
    text = f"Portrait of {name}" if name else ""
    return (f'<img class="face" src="data:image/png;base64,{data}" alt="{e(text)}" '
            f'width="{size}" height="{size}">')


def _who(slot: str, person: dict, as_of: str = "") -> str:
    return f'<div class="who">{face(person["look"])}{person_link(slot, person, as_of)}</div>'


def conversation(person: dict, heading: str, words: str) -> str:
    """Use the same neutral face as the list, including when viewing a past date."""
    return ('<section class="conversation"><span class="cameo" aria-hidden="true">'
            f'<span class="cameo-window">{face(person["look"], 192)}</span></span>'
            f'<div class="speech"><h2>{heading}</h2>{words}</div></section>')


def scene(town: str, preset: int | None) -> str:
    """The town's picture by day and night; the style sheet shows the one for the colors in use."""
    pictures = scenes(preset).get(town, ())
    kinds = ("day", "night") if len(pictures) == 2 else ("both",)
    return "".join(f'<img class="{kind}" src="/art/{name}.webp" alt="" loading="lazy" '
                   'width="1672" height="690">' for kind, name in zip(kinds, pictures))


def _town(town: str, preset: int | None) -> str:
    found = scene(town, preset)
    return f'<div class="town">{found}<p>{e(town)}</p></div>' if found else ""


def table(caption: str, heads: list[str], rows: list[list[str]], empty: str = "None") -> str:
    """Cells are HTML already."""
    if not rows:
        return f"<h2>{e(caption)}</h2><p>{e(empty)}</p>"
    return (f'<div class="wide"><table><caption>{e(caption)}</caption><tr>'
            + "".join(f'<th scope="col">{e(h)}</th>' for h in heads) + "</tr>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
            + "</table></div>")


def form(action: str, hidden: dict, inside: str) -> str:
    fields = "".join(f'<input type="hidden" name="{e(k)}" value="{e(v)}">'
                     for k, v in hidden.items())
    return f'<form method="post" action="{e(action)}">{fields}{inside}</form>'


def link(path: str, text: str, as_of: str = "") -> str:
    """Within a world. A chosen past date stays chosen."""
    query = "?" + urlencode({"as_of": as_of}) if as_of else ""
    return f'<a href="{e(path + query)}">{e(text)}</a>'


def person_link(slot: str, person: dict, as_of: str = "") -> str:
    return link(f"/w/{slot}/p/{int(person['id'])}", person["name"], as_of)


def past_notice(path: str, as_of: str) -> str:
    return (f"<p><strong>Viewing as of {e(as_of)}.</strong> {link(path, 'Return to today')}</p>"
            if as_of else "")


def happened(slot: str, item: dict, as_of: str = "", viewer: int | None = None) -> str:
    """One public event in plain words. On someone's own page they are not named again."""
    own = next((p["role"] for p in item["people"] if p["id"] == viewer), None)
    words = _WORDS.get(item["kind"], item["kind"].replace("_", " ").capitalize())
    known = {"subject", "died", "partner"}  # the words already say what these are
    if own in ("parent", "carer") and item["kind"] in ("birth", "adoption"):
        words = "Child born" if item["kind"] == "birth" else "Adopted a child"
        known.add("child")
    if item["kind"].startswith("training_"):  # the detail is what was studied, and where
        what = item["detail"]
        return "<strong>" + e(f"Started {what}" if item["kind"] == "training_start" else
                              studied(what, item["kind"] == "training_finish")) + "</strong>" + (
            _others(slot, item, known, as_of, viewer))
    between = " " if item["kind"] in ("new_post", "step_down") else ": "
    text = f"{words}{between}{item['detail']}" if item["detail"] else words
    return f"<strong>{e(text)}</strong>" + _others(slot, item, known, as_of, viewer)


def _others(slot: str, item: dict, known: set, as_of: str, viewer: int | None) -> str:
    found = [("" if p["role"] in known else f"{e(p['role'])} ")
             + person_link(slot, p, as_of) for p in item["people"] if p["id"] != viewer]
    return f" ({', '.join(found)})" if found else ""


def small_moment(slot: str, item: dict, as_of: str = "", viewer: int | None = None) -> str:
    """What others saw two people do. The person whose page this is is named, but not linked."""
    def told(pieces: list) -> str:
        return "".join(e(piece) if isinstance(piece, str) else e(piece["name"])
                       if piece["id"] == viewer else person_link(slot, piece, as_of)
                       for piece in pieces)

    where = f' <span class="why">{told(item["where"])}</span>' if item["where"] else ""
    ask = item.get("ask")
    if ask and (ask["open"] or ask["answered"]):
        where += " " + link(_moment_path(slot, ask), "What they said" if ask["answered"]
                            else "Ask about this", as_of)
    return told(item["pieces"]) + where


def _moment_path(slot: str, where: dict) -> str:
    return f"/w/{slot}/p/{int(where['person'])}/moment/{where['key']}"


def moment(slot: str, data: dict, token: str, as_of: str = "") -> str:
    """One argument or apology, the people in it, what they can be asked and what they said."""
    path, year = _moment_path(slot, data), data["year"]
    number, total = data["same"]
    body = (f'<p class="links">{link(f"/w/{slot}", "Overview", as_of)} · '
            f'{link(f"/w/{slot}/people", "People", as_of)}</p>' + past_notice(path, as_of)
            + f'<p><time>{e(data["date"])}</time> {small_moment(slot, data, as_of)}</p>')
    if total > 1:
        body += f"<p>This happened {total} times that day in the same words. This is number {number}.</p>"
    if data["fault"]:
        what = ("The file of answers beside this world belongs to another world."
                if data["fault"] == FOREIGN else "Some answers you were given earlier could not be read.")
        body += (f'<p class="note">{what} That file is kept as it is, under another name once you '
                 "ask your next question.</p>")
    if not data["open"]:
        body += (f"<p>People can be asked about a moment for {e(data['months'])} months. This one is too "
                 "long ago for more questions.</p>")
    elif not data["today"]:
        body += "<p>Questions can only be asked today.</p>"
    else:
        left = data["left"] or "No"
        body += f"<p><strong>{e(left)} question{'' if left == 1 else 's'} left in {e(year)}</strong></p>"
    for person in data["people"]:
        said = "".join(f'<p><strong>{e(entry["question"])}</strong> <span class="why">asked on '
                       f'{e(entry["asked"])}</span><br>{e(person["name"])} said: “{e(entry["said"])}”</p>'
                       for entry in person["answers"])
        buttons = "".join(f'<button name="question" value="{e(question["id"])}">{e(question["text"])}'
                          "</button> " for question in person["questions"])
        if person["young"]:
            said += "<p>Too young to be asked.</p>"
        elif buttons and data["left"]:
            said += form(f"/w/{slot}/ask", {"token": token, "person": data["person"], "year": year,
                                            "moment": data["key"], "who": person["id"]}, buttons)
        elif person["nothing"]:
            said += "<p>There is nothing to ask them about this.</p>"
        body += conversation(person, person_link(slot, person, as_of), said)
    return layout("An argument" if data["kind"] == "argue" else "An apology", body,
                  conversation=True)


def _changes(slot: str, items: list[dict], small: list[dict], person: int) -> str:
    """The larger changes, and below them a few small moments. Those are never counted."""
    if not items and not small:
        return "Nothing public changed"
    lines = [f"<li><time>{e(i['date'])}</time> {happened(slot, i, viewer=person)}"
             + (f". {e(i['reason'])}" if i["reason"] else "") + "</li>"
             for i in items[::-1][:_CHANGES_SHOWN]]
    if len(items) > _CHANGES_SHOWN:
        lines.append(f"<li>{len(items) - _CHANGES_SHOWN} earlier, on their own page</li>")
    lines += [f'<li class="small"><time>{e(i["date"])}</time> '
              f"{small_moment(slot, i, viewer=person)}</li>"
              for i in small[::-1][:_SMALL_SHOWN]]
    if len(small) > _SMALL_SHOWN:
        lines.append('<li class="small">More on their own page</li>')
    return f'<ul class="plain">{"".join(lines)}</ul>'


def _run_controls(slot: str, status: dict, token: str, operation: str) -> str:
    hidden = {"token": token, "operation": operation, "revision": status["revision"]}
    unfinished = status["unfinished"]
    if status["running"]:
        return ("<p><strong>A run is in progress in another window or program.</strong> It had "
                f"reached {e(status['date'])} when this page loaded. Reload to see how far it is; "
                "controls return when it ends.</p>")
    if not unfinished:
        return form(f"/w/{slot}/advance", hidden,
                    '<button name="months" value="1">Advance one month</button> '
                    '<button name="months" value="12">Advance one year</button>')
    began = f", which began on {e(unfinished['from'])}," if unfinished["from"] else ""
    return (f"<p><strong>A run was interrupted.</strong> The advance to {e(unfinished['to'])}"
            f"{began} stopped at {e(unfinished['reached'])}. Everything up to then is saved. "
            "Choose what to do before moving on.</p>"
            + form(f"/w/{slot}/resume", hidden,
                   f"<button>Resume to {e(unfinished['to'])}</button>")
            + form(f"/w/{slot}/cancel", hidden,
                   f"<button>Cancel the rest and stay at {e(unfinished['reached'])}</button>"))


def worlds(saves: list[dict]) -> str:
    rows = [[f'<a href="/w/{e(s["name"])}">{e(s["name"])}</a>',
             _MADE_BEFORE.get(s.get("before"), "")]
            for s in saves]
    return _panel("Load World", table("Saved worlds", ["Name", "Note"], rows,
                                      "No saved worlds yet")
                  + ("<p>A world with a note is from an earlier version. To see working lives, "
                     "make a new one.</p>" if any(s.get("before") for s in saves) else "")
                  + '<p><a href="/new">New World</a></p>')


def old_world(before: str, text: str) -> str:
    """An older world that this version cannot open, with the reason."""
    note = {"work": OLD_WORLD, "school": FIRST_STEP, "demand": PART_ONE,
            "closures": PART_TWO, "high school": PART_THREE,
            "college": COLLEGE}[before]
    return layout(_MADE_BEFORE[before],
                  f'<p class="note">{e(note)}</p><p>{e(NEW_WORLD)} '
                  f'<a href="/worlds">Saved worlds</a></p><p>{e(text)}.</p>')


def world(slot: str, data: dict, marks: list[dict], recent: list[dict], run: dict | None,
          status: dict, token: str, operation: str, developer: bool, as_of: str = "",
          example: bool = False, fault: str = "", library: bool = False,
          preset: int | None = None) -> str:
    """`marks` are profiles, each with its public `changes` since `run`, the last advance, and the
    `small` moments since then. `fault` says what is wrong with the file of bookmarks."""
    def built(number) -> str:
        return e(NOT_BUILT if number is None else number)

    facts = (f'<p class="facts">Date <strong>{e(data["date"])}</strong> · '
             f"living {e(data['living'])} · births since the start: {built(data['births'])} · "
             f"deaths: {built(data['deaths'])}</p>")
    facts += (("<p>Children go to school, and some train for a job. People look for work, change "
               "jobs, stop working and retire. Workplaces add posts, cut them, close and open, and "
               "people can be promoted or lose a job. Not built yet, so they happen only in the "
               "past: births, deaths and moving home.</p>") if data["working_lives"] else
              f'<p class="note">{e(OLD_WORLD)} {e(NEW_WORLD)}</p>')
    if data["social_life"] and not example:
        facts += ("<p>People help each other, argue and apologize. When it happens where others can "
                  "see, it stands among the small moments on both their pages. After an argument or an apology, "
                  "choose Ask about this there to put a question to someone who was part of it.</p>")
    if not data["social_life"]:
        facts += f'<p class="note">{e(NO_SOCIAL_LIFE)}</p>'
    controls = _run_controls(slot, status, token, operation)
    save = form(f"/w/{slot}/copy", {"token": token},
                '<label>Save a copy as <input name="dest" required maxlength="40"></label> '
                '<label><input type="checkbox" name="overwrite" value="yes"> '
                "Overwrite if it exists</label> <button>Save</button>")
    settlements = table("Settlements", ["Name", "Living", "Households"],
                        [[e(s["name"]), e(s["living"]), e(s["households"])]
                         for s in data["settlements"]],
                        "Not recorded for past dates" if as_of else "None")
    heads = ["Person"] + ([f"Last advance, {run['from']} to {run['to']}"] if run else [])
    bookmarks = table("Bookmarks", heads, [
        [_who(slot, p, as_of)] + ([_changes(slot, p["changes"], p["small"], p["id"])] if run else [])
        for p in marks], "Nobody yet. Open a person and choose Bookmark to follow them here")
    if fault:
        bookmarks += '<p class="note">' + e(
            "There are bookmarks beside this save that belong to another world."
            if fault == FOREIGN else "Some of your bookmarks could not be read.") + (
            " They are kept: the file is put aside before a new bookmark is written.</p>")
    news = "<h2>Recent public events</h2>" + (
        '<ul class="events">' + "".join(
            f"<li><time>{e(i['date'])}</time> <span>{happened(slot, i, as_of)}</span></li>"
            for i in recent) + "</ul>" if recent else
        "<p>Nothing public has happened since the world began.</p>")
    links = ('<p class="links">' + link(f"/w/{slot}/people", "Find people", as_of) + " · "
             + link(f"/w/{slot}/notices", "Vacancy notices", as_of))
    if library and not as_of:  # it shows the present only
        links += " · " + library_link(slot)
    if developer:
        links += (f' · <a href="/w/{e(slot)}/dev">Developer diagnostics</a>'
                  ' · <a href="/lines">Lines for small moments</a>')
    if as_of:  # the clock and saves belong to the present
        controls, save = past_notice(f"/w/{slot}", as_of), ""
    towns = "".join(
        f'<li><a class="town" href="/w/{e(slot)}/people?{e(urlencode({"settlement": s["name"]}))}">'
        f'{scene(s["name"], preset)}<span>{e(s["name"])}</span></a></li>'
        for s in data["settlements"] if s["name"] in SCENES)
    towns = f'<ul class="towns">{towns}</ul>' if towns else ""
    return layout(f"World {slot}", towns + facts + f'<div class="controls">{controls}</div>' + links
                  + "</p>" + bookmarks + news + settlements + save, top=_example(example))


def people(slot: str, found: dict, names: list[str], query: str, settlement: str,
           ages: str = "", as_of: str = "", preset: int | None = None) -> str:
    options = "".join(
        f'<option value="{e(n)}"{" selected" if n == settlement else ""}>{e(n)}</option>'
        for n in names)
    search = (f'<form method="get" action="/w/{e(slot)}/people">'
              f'<label>Name <input name="q" value="{e(query)}"></label> '
              f'<label>Settlement <select name="settlement"><option value="">All</option>{options}'
              '</select></label> <label>Age <select name="ages"><option value="">All</option>'
              + "".join(f'<option value="{k}"{" selected" if k == ages else ""}>{v}</option>'
                        for k, v in (("child", "Under 18"), ("adult", "18 to 64"),
                                     ("older", "65 and over")))
              + "</select></label> <button>Search</button></form>")
    if as_of:
        search = search.replace(
            "<label>Name", f'<input type="hidden" name="as_of" value="{e(as_of)}"><label>Name', 1)
    rows = [[_who(slot, p, as_of), e(p["age"]), e(p["settlement"]),
             "Living" if p["alive"] else "Died"] for p in found["people"]]
    more = ""
    if found["next"]:
        after = urlencode({"q": query, "settlement": settlement, "ages": ages,
                           "after": found["next"]} | ({"as_of": as_of} if as_of else {}))
        more = f'<p><a href="/w/{e(slot)}/people?{e(after)}">More people</a></p>'
    return layout("People", f"<p>{link(f'/w/{slot}', 'Overview', as_of)}</p>"
                  + past_notice(f"/w/{slot}/people", as_of) + search
                  + table("Results", ["Name", "Age", "Settlement", "Status"], rows,
                          "Nobody matches") + more, top=_town(settlement, preset))


def notices(slot: str, found: dict, names: list[str], settlement: str, as_of: str = "",
            preset: int | None = None) -> str:
    options = "".join(
        f'<option value="{e(n)}"{" selected" if n == settlement else ""}>{e(n)}</option>'
        for n in names)
    kept = f'<input type="hidden" name="as_of" value="{e(as_of)}">' if as_of else ""
    search = (f'<form method="get" action="/w/{e(slot)}/notices">{kept}<label>Settlement '
              f'<select name="settlement"><option value="">All</option>{options}</select></label> '
              "<button>Show</button></form>")
    columns = ("number", "occupation", "grade", "workplace", "settlement", "requirements", "pay",
               "opened", "apply_by")
    if any("hours" in n for n in found["notices"]):  # a world made before J1 has none
        columns = (*columns[:3], "hours", *columns[3:])

    def listed(caption: str, past: bool, empty: str) -> str:
        return table(caption, [c.capitalize().replace("_", " ") for c in columns],
                     [[e(n[c]) + (f'<br><span class="why">{e(n["note"])}</span>'
                                  if c == "workplace" and n["note"] else "") for c in columns]
                      for n in found["notices"] if n["past"] == past], empty)

    more = ""
    if found["next"]:
        after = urlencode({"settlement": settlement, "after": found["next"]}
                          | ({"as_of": as_of} if as_of else {}))
        more = f'<p><a href="/w/{e(slot)}/notices?{e(after)}">More notices</a></p>'
    return layout("Vacancy notices", f"<p>{link(f'/w/{slot}', 'Overview', as_of)}</p>"
                  + past_notice(f"/w/{slot}/notices", as_of) + search
                  + listed("Notices", False, "None on this page")
                  + "<p>Past notices are those whose deadline was in the last 30 days.</p>"
                  + listed("Past notices", True, "None on this page") + more,
                  top=_town(settlement, preset))


def _work_or_school(person: dict) -> str:
    """Public facts only. A job that is not public is never said to be missing."""
    if not person["alive"]:
        return ""
    school = person["school"]
    if school == "Not started":
        return "Not yet at school"
    return school if school.startswith(("At school", "In ")) else person["job"]


def _example(shown: bool) -> str:
    return f'<p class="developer">{e(EXAMPLE)}</p>' if shown else ""


def _by_date(timeline: list[dict], small: list[dict]) -> list[dict]:
    return sorted(timeline + small, key=lambda item: item["date"])


def newest(timeline: list[dict], small: list[dict], person: int) -> dict:
    """The first line of "Life so far" as plain text, without the links that only lead on. Of a
    moment that can be asked about, also its address."""
    if not (timeline or small):
        return {"date": "", "text": _NOTHING_PUBLIC}
    item = _by_date(timeline, small)[-1]
    ask = item.get("ask")
    if "pieces" in item:
        words = small_moment("", item | {"ask": None}, viewer=person)
    else:
        words = happened("", item, viewer=person) + (
            f" {e(item['reason'])}" if item["reason"] and not item["cause"] else "")
    return {"date": item["date"], "text": " ".join(unescape(re.sub("<[^>]*>", "", words)).split())} | (
        {"person": ask["person"], "key": ask["key"]} if ask else {})


def _life(slot: str, timeline: list[dict], small: list[dict], person: int, as_of: str) -> str:
    """The newest stage first, and the newest event first within it. Small moments stand among the
    events by date, in plain type where those are bold."""
    timeline = _by_date(timeline, small)
    parts = []
    above = None
    for start, name in STAGES:
        items = [i for i in timeline if i["age"] >= start and (above is None or i["age"] < above)]
        ages = f"from {start}" if above is None else f"ages {start} to {above - 1}"
        above = start
        if not items:
            continue
        lines = []
        for item in reversed(items):
            if "pieces" in item:
                lines.append(f'<li class="small"><time>{e(item["date"])}</time> <span>'
                             f"{small_moment(slot, item, as_of, person)}</span></li>")
                continue
            why = e(item["reason"] or "")
            if item["cause"]:
                why = f'<a href="#event-{e(item["cause"])}">Related event</a>'
            lines.append(f'<li id="event-{e(item["key"])}"><time>{e(item["date"])}</time> <span>'
                         + happened(slot, item, as_of, person)
                         + (f' <span class="why">{why}</span>' if why else "") + "</span></li>")
        parts.append(f"<h3>{e(name)} <small>{e(ages)}</small></h3>"
                     f'<ul class="events">{"".join(lines)}</ul>')
    return "<h2>Life so far</h2>" + ("".join(parts) or f"<p>{_NOTHING_PUBLIC}</p>")


def _together(slot: str, data: dict, as_of: str) -> str:
    """Whom they are or were often seen with. Only the approved words, and no heading of its own."""
    rows = [f"<li>{person_link(slot, row['person'], as_of)} · {e(row['words'])}." + (
        f' <span class="why">{e(row["last"])}.</span>' if row["last"] else "") + "</li>" for row in data.get("together", ())]
    return f'<ul class="events together">{"".join(rows)}</ul>' if rows else ""


def profile(slot: str, data: dict, timeline: list[dict], small: list[dict], marked: bool,
            token: str, as_of: str, developer: bool, example: bool = False,
            preset: int | None = None) -> str:
    household = data["household"]
    household = (e(household) if isinstance(household, str) else
                 ", ".join(person_link(slot, p, as_of) for p in household) or "Lives alone")
    facts = [("Age", e(data["age"]) + ("" if data["alive"] else " (died)")),
             ("Gender", e(data["gender"])), ("Settlement", e(data["settlement"])), ("Job", e(data["job"])),
             ("School", e(data["school"])), ("Household", household)]
    if timeline:
        last = timeline[-1]
        facts.append(("Latest event", f"{happened(slot, last, as_of, data['id'])}, "
                                      f"{e(last['date'])}"))
    summary = ('<div class="person">' + face(data["look"], 128, data["name"])
               + '<dl class="summary">') + "".join(
        f"<div><dt>{e(name)}</dt><dd>{value}</dd></div>" for name, value in facts) + "</dl></div>"
    if data["school"] == data["job"] == "Not yet modelled":
        summary += f'<p class="note">{e(OLD_WORLD)} {e(NEW_WORLD)}</p>'
    relatives = table("Family", ["Relation", "Person", "Age", "Job or school"],
                      [[e(r["relation"]), _who(slot, r, as_of),
                        e(r["age"]) + ("" if r["alive"] else " (died)"), e(_work_or_school(r))]
                       for r in data["relatives"]], "No recorded family")
    bookmark = form(f"/w/{slot}/bookmark",
                    {"token": token, "person": data["id"], "marked": "no" if marked else "yes"}
                    | ({"as_of": as_of} if as_of else {}),
                    f"<button>{'Remove bookmark' if marked else 'Bookmark'}</button>")
    view = (f'<form method="get" action="/w/{e(slot)}/p/{int(data["id"])}"><label>View as of '
            f'<input type="date" name="as_of" value="{e(as_of)}"></label> '
            "<button>Show</button></form>")
    links = (f'<p class="links">{link(f"/w/{slot}", "Overview", as_of)} · '
             f"{link(f'/w/{slot}/people', 'People', as_of)}")
    if developer:
        links += f' · <a href="/w/{e(slot)}/dev/p/{int(data["id"])}">Developer record</a>'
    return layout(data["name"], links + "</p>" + past_notice(f"/w/{slot}/p/{data['id']}", as_of)
                  + summary + f'<div class="controls">{bookmark}{view}</div>' + relatives + _together(slot, data, as_of)
                  + _life(slot, timeline, small, data["id"], as_of),
                  top=_example(example) + _town(data["settlement"], preset))


def developer(slot: str, title: str, data: dict, *, days: bool = False) -> str:
    text = e(json.dumps(data, indent=2, default=str, ensure_ascii=False))
    more = (f' · <a href="/w/{e(slot)}/dev/days">Where people were</a>'
            f' · <a href="/w/{e(slot)}/dev/towns">Places by town</a>'
            f' · <a href="/w/{e(slot)}/dev/thefts">Thefts</a>') if days else ""
    return layout(title, f'<p><a href="/w/{e(slot)}">Overview</a>{more}</p><pre>{text}</pre>',
                  developer=True)


_DOING = {"home": "Home", "work": "Work", "school": "School", "study": "Studying", "shop": "Shopping",
          "meal": "Eating out", "library": "Library", "moment": "Small moment"}


def developer_days(slot: str, data: dict) -> str:
    """Where people were through one week. Draft, and never for a player."""
    def date(day: str) -> str:
        return e(f"{datetime.date.fromisoformat(day):%A}, {day}")

    def who(person: dict) -> str:
        return f'<a href="/w/{e(slot)}/dev/p/{int(person["id"])}">{e(person["name"])}</a>, {int(person["age"])}'

    def doing(stay: dict) -> str:
        what = f"<strong>{_DOING[stay['doing']]}</strong>" if stay["doing"] != "home" else "Home"
        return f"{stay['from']}–{stay['to']} {what}" + (f" ({e(stay['place'])})" if stay["place"] else "")

    def hours(spans: list) -> str:
        return ", ".join(f"{a}–{b}" for a, b in spans)

    monday = datetime.date.fromisoformat(data["monday"])
    links = [(f"lot={data['lot'] + 1}&week={monday}", "Ten others"),
             (f"lot={data['lot']}&week={monday - datetime.timedelta(7)}", "The week before"),
             (f"lot={data['lot']}&week={monday + datetime.timedelta(7)}", "The week after")]
    body = (f'<p><a href="/w/{e(slot)}/dev">Diagnostics</a> · ' + " · ".join(
        f'<a href="/w/{e(slot)}/dev/days?{e(query)}">{text}</a>' for query, text in links) + "</p>"
        f"<p>{'DRAFT. ' if data['draft'] else ''}Version {int(data['version'])} of the rule. These days are worked "
        "out from the save and are not kept anywhere. The ways between places are left out.</p>"
        "<h2>Ten people drawn by lot</h2>")
    for person in data["people"]:
        body += f'<section class="week"><h3>{who(person)}</h3>' + table(
            "; ".join(person["jobs"]) or "No job that week", ["Day", "Where"],
            [[date(day["date"]), "<br>".join(map(doing, day["stays"]))] for day in person["week"]]) + "</section>"
    body += "<h2>A week in the library</h2>"
    for day in data["library"]:
        body += table(f"{date(day['date'])}: {len(day['visits'])} came, at most {day['most']} at once",
                      ["From", "Until", "Who"], [[v["from"], v["to"], who(v)] for v in day["visits"]], "Nobody")
    body += f"<h2>At work on {date(data['wednesday'])}</h2>"
    for place in data["workplaces"]:
        opened = f", open to customers {hours(place['open'])}" if place["open"] else ""
        body += '<section class="staff">' + table(f"{place['name']}{opened}", ["Who", "Hours"], [
            [who(person), hours(person["hours"]) or "Off"] for person in place["staff"]]) + "</section>"
    return layout("Where people were", body, developer=True)


def _open_hours(week: list) -> str:
    """"Mon–Sat 9:00–19:00", from the hours of each weekday, Monday first."""
    names, parts, first = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"), [], 0
    for day in range(1, 8):
        if day == 7 or week[day] != week[first]:
            if week[first]:
                parts.append(f"{names[first]}{f'–{names[day - 1]}' if day - 1 > first else ''} {'–'.join(week[first])}")
            first = day
    return ", ".join(parts).replace("0:00–24:00", "at all hours") or "Not open to the public"


def developer_towns(slot: str, data: dict | None) -> str:
    """What stands in each town, and who is missing there. Never for a player."""
    body = f'<p><a href="/w/{e(slot)}/dev">Diagnostics</a></p>'
    if data is None:
        return layout("Places by town", body + "<p>This world was made before places had a kind.</p>", developer=True)
    body += ("<p>Size counts everybody who works there now, on all shifts. Empty posts are not in it. Ownership is a label: "
             "nobody owns anything yet. " + (f"Hours not covered are those of the week from {e(data['week'])}." if data["week"]
             else "This world has not had a whole week yet, so nothing is said about hours not covered.") + "</p>")
    for town in data["towns"]:
        rows = []
        for place in town["places"]:
            services = [f"{e(one['name'])}: " + (
                "" if one["missing"] is None else "covered" if not one["missing"] else f"<strong>{one['missing']:g} h not covered</strong> ("
                + e("; ".join(f"{hours:g} h {why}" for why, hours in one["why"].items())) + ")") for one in place["services"]]
            rows.append([
                f'<span class="place">{e(place["name"])}</span>' + (f"<br>Closes on {e(place['closes'])}" if place["closes"] else ""),
                f"{e(place['kind'])}<br>property {int(place['property'])}, {e(place['owner'])}",
                f"{e(place['size'])}<br>{int(place['employees'])} of {int(place['posts'])} posts, {int(place['empty'])} empty",
                "<br>".join(f"{e(one['name'])} {int(one['held'])}" + (
                    f" + {int(one['posts'] - one['held'])} empty" if one["posts"] > one["held"] else "") for one in place["occupations"]),
                e(_open_hours(place["hours"])), "<br>".join(services) or "None of its own"])
        body += table(f"{town['name']}: {len(town['places'])} places", [
            "Place", "Kind, property, ownership", "Size", "Occupations", "Open to the public", "Services"], rows)
        for one in town["waiting"]:
            body += f"<p>Closed on {e(one['closed'])}, and nobody does its work yet: {e(one['name'])} ({e(one['kind'])}).</p>"
    return layout("Places by town", body, developer=True)


def developer_thefts(slot: str, data: dict | None) -> str:
    """The truth about thefts. Never for a player."""
    body = f'<p><a href="/w/{e(slot)}/dev">Diagnostics</a></p>'
    if data is None:
        return layout("Thefts", body + "<p>There are no thefts in this world.</p>", developer=True)

    def who(person: dict | None) -> str:
        return "" if person is None else f'<a href="/w/{e(slot)}/dev/p/{int(person["id"])}">{e(person["name"])}</a>'

    def inside(part: str) -> str:
        return "outside" if part == "outside" else f"at the {e(part)}" if part == "front" else f"in the {e(part)}"

    def reason(one: dict) -> str:
        about = f"{who(one['who'])} ({e(one['about'])})" if one["who"] else e(one["about"])
        return f"{e(one['what'].capitalize())}: {about}, {e(one['date'])}"

    def fate(one: dict) -> str:
        text = f"{e(one['date'])}: {e(one['what'])}" + (f" {inside(one['part'])}" if one["part"] else "")
        text += f" to {who(one['buyer'])}" if one["buyer"] else ""
        return text + (f", seen by {who(one['witness'])}" if one["witness"] else "")

    body += (f"<p>{int(data['number'])} so far. The newest {len(data['thefts'])} are here. No player page shows any of this, and "
             "nothing else in the world knows of it yet. Where people were within a place is worked out for that one hour only.</p>")
    for one in data["thefts"]:
        hours = [f"{one['from'].split(':')[0]}:{minutes:02}" for minutes in (0, 15, 30, 45)]
        rows = []
        for each in one["people"]:
            parts = [e(part) for part in each["path"]]
            if each["thief"]:
                parts[one["quarter"]] = f"<strong>{parts[one['quarter']]}</strong><br>says {e(one['claimed'])}"
            rows.append([f"{who(each)}, {int(each['age'])}" + (" <strong>(thief)</strong>" if each["thief"] else ""),
                         e(each["occupation"] or each["role"].capitalize()), *parts, "Lies" if each["thief"] else e(each["talks"].capitalize())])
        facts = [
            ("Reason", reason(one["reason"])),
            ("Thing", f"{e(one['thing'])} ({'money' if one['money'] else 'item'}), mark {int(one['mark'])}, kept {inside(one['kept'])}, " + (
                f"belongs to {who(one['owner'])}" if one["owner"] else "belongs to the place")),
            ("Last seen", f"{e(one['seen']['at'])} by {who(one['seen']['who'])}"), ("Taken", f"after {e(one['taken'])}"),
            ("First missed", f"{e(one['missed']['at'])} by {who(one['missed']['who'])}"),
            ("What became of it", "<br>".join(fate(each) for each in one["fate"])),
            ("Noticed", e(one["noticed"] or "never, or not yet")),
            ("Can be proven", f"Yes, with {int(one['questions'])} questions" if one["proven"] else "No: " + (
                "nobody contradicts the thief" if not one["breaks"] else "it could also be " + ", ".join(
                    who(each) for each in one["fits"] if each["id"] != one["thief"]["id"]))),
        ]
        if lie := one["harmless"]:
            facts.append(("Harmless lie", f"{who(lie['who'])} says {e(lie['claimed'])} for {e(lie['at'])}, and was outside: {e(lie['hides'])}"
                          + (f" with {who(lie['with'])}" if lie["with"] else "") + (", gives in" if lie["admits"] else ", stands by it")))
        if then := one["gives_in"]:
            facts.append(("The thief, if contradicted", f"says outside, {e(then['excuse'])}" + (f" with {who(then['with'])}" if then["with"] else "")
                          if then["admits"] else "stands by it"))
        if seen := one["stored"]:
            facts.append(("Also seen", f"{who(seen['who'])} put something of their own away {inside(seen['part'])} at {e(seen['at'])}, seen by {who(seen['witness'])}"))
        if back := one["returned"]:
            facts.append(("Came back", f"{e(back['day'])}, {e(back['from'])} to {e(back['to'])}, at {e(back['at'])}<br>" + "<br>".join(
                f"{who(each)}: {', '.join(e(part) for part in each['path'])}" + ("" if each["tells"] else " (doesn't say)") for each in back["people"])))
        body += (f'<section class="theft"><h2>{e(one["day"])}, {e(one["from"])} to {e(one["to"])}: {e(one["place"])}</h2>'
                 f"<p>{e(one['kind'].capitalize())} in {e(one['town'])}. The thief is {who(one['thief'])}.</p><dl>" + "".join(
                     f"<dt>{name}</dt><dd>{value}</dd>" for name, value in facts) + "</dl>"
                 + table("Where they were", ["Who", "Work", *hours, "Asked about it"], rows) + "</section>")
    return layout("Thefts", body, developer=True)


def _line_row(line, number: int) -> list[str]:
    """One line as a player would read it, between two invented people who change places."""
    people = (words.Person(1, "Maya", "Reed", "f"), words.Person(2, "Eli", "Hart", "m"))
    pieces, missing = words.fill(line.text, *(people if number % 2 else people[::-1]),
                                 "outside Millbrook School 1")
    read = "".join(piece if isinstance(piece, str) else piece[1] for piece in pieces)
    if missing:
        read += "".join(f" [With {p.given} {p.family}]" for p in missing)
    if line.plain:
        return [e(line.act), e(line.answer), e(read)]
    ages = " and ".join(f"{a}+" if b >= 200 else f"{a}-{b}" for a, b in line.ages)
    needs = [f"after {line.after}" + (", other way round" if line.swapped else "")] if line.after else []
    needs += ["a mishap"] if line.mishap else []
    needs += [f"about {line.subject}"] if line.subject else []
    return [e(line.code), e(read), e(line.place), e(ages), e(line.season or "Any"),
            e("anyone" if line.who == words.WHO else ", ".join(line.who)),
            e(line.answer if line.act in words.MORE else ""), e(", ".join(needs)),
            "Yes" if line.approved else "<strong>Waiting for Jay</strong>"]


def lines_page(kept, fault: str) -> str:
    """Every line in the file, for whoever edits it. `fault` says why the file cannot be used."""
    if kept is None:
        return layout("Lines for small moments", "<p>lines.toml cannot be used until this is put "
                      f"right:</p><pre>{e(fault)}</pre>", developer=True)
    details = [line for line in (*kept.lines, *kept.waiting) if not line.plain]
    body = (f"<p>{len(details) - len(kept.waiting)} approved, {len(kept.waiting)} waiting for Jay. "
            "The names are invented. This is the file as it is now: a world keeps the lines it was "
            "made with.</p>"
            + table("Plain wording", ["Act", "Answer others saw", "What the player reads"],
                    [_line_row(line, n) for n, line in enumerate(kept.lines, 1) if line.plain]))
    for letter, name in words.TABLES.items():
        for act in words.ACTS:
            own = [line for line in details if line.code[0] == letter and line.act == act]
            if own:
                body += table(f"{name}: {'ask to join' if act == 'join' else act}",
                              ["ID", "What the player reads", "Place", "Ages", "Season", "Who",
                               "Answer", "Needs", "Approved"],
                              [_line_row(line, n) for n, line in enumerate(own, 1)])
    return layout("Lines for small moments", body, developer=True)


def message(title: str, text: str) -> str:
    return layout(title, f"<p>{e(text)}</p>")
