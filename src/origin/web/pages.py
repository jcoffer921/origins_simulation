"""HTML from view data. Every value is escaped here; nothing reads the world."""
import base64
import json
from html import escape
from urllib.parse import urlencode

from origin.engine import versions
from origin.engine.occupations import studied
from origin.knowledge.looks import Look
from origin.web import portrait
from origin.web.viewer import CHOICES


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
    "hiring": "Hired", "new_post": "Moved to", "grade": "Promoted", "left_job": "Left job",
    "job_loss": "Lost a job", "retirement": "Retired", "move": "Moved", "migration": "Moved away",
    "illness": "Illness", "injury": "Injury", "adoption": "Adopted",
    "carer_change": "Change of carer", "closure": "Workplace announced that it will close",
    "workplace_opened": "New workplace"}
_CHANGES_SHOWN = 5
# Town -> its scenes by day and by night. Millbrook's night scene shows rain, and the game has no
# weather, so its day scene is darkened instead.
SCENES = {"Millbrook": ("millbrook-day",), "Fairmont": ("fairmont-day", "fairmont-night"),
          "Oakridge": ("oakridge-day", "oakridge-night")}


def e(value) -> str:
    return escape(str(value), quote=True)


def _page(title: str, inside: str, kind: str = "") -> str:
    """The server adds the player's settings to the html element."""
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>{e(title)}</title>"
            f'<link rel="stylesheet" href="/style.css"></head><body{kind}>{inside}</body></html>')


def layout(title: str, body: str, *, developer: bool = False, top: str = "") -> str:
    """`top` goes above the heading."""
    banner = ('<p class="developer">DEVELOPER VIEW: engine truth, not player knowledge</p>'
              if developer else "")
    return _page(f"{title} — First Century",
                 '<header><a href="/menu">Menu</a> <a href="/worlds">Saved worlds</a> '
                 '<span class="label">PROTOTYPE</span></header>'
                 f"{banner}<main>{top}<h1>{e(title)}</h1>{body}</main>"
                 f"<footer>{e(versions.describe())}</footer>")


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


def menu(last: str | None, token: str) -> str:
    """`last` is the world that Continue opens."""
    first, second = ("", " autofocus") if last is None else (" autofocus", "")
    going_on = ('<span aria-disabled="true" title="No saved world yet">Continue</span>'
                if last is None else f'<a href="/w/{e(last)}"{first}>Continue</a>')
    return _front("Menu — First Century", _name("h1") + '<nav class="panel menu" aria-label="Menu">'
                  f'{going_on}<a href="/new"{second}>New World</a><a href="/worlds">Load World</a>'
                  '<hr><a href="/settings">Settings</a>'
                  + form("/quit", {"token": token}, "<button>Quit</button>") + "</nav>")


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


def scene(town: str) -> str:
    """The town's picture by day and night; the style sheet shows the one for the colors in use."""
    pictures = SCENES.get(town, ())
    kinds = ("day", "night") if len(pictures) == 2 else ("both",)
    return "".join(f'<img class="{kind}" src="/art/{name}.webp" alt="" loading="lazy" '
                   'width="1672" height="690">' for kind, name in zip(kinds, pictures))


def _town(town: str) -> str:
    found = scene(town)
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
    between = " " if item["kind"] == "new_post" else ": "
    text = f"{words}{between}{item['detail']}" if item["detail"] else words
    return f"<strong>{e(text)}</strong>" + _others(slot, item, known, as_of, viewer)


def _others(slot: str, item: dict, known: set, as_of: str, viewer: int | None) -> str:
    found = [("" if p["role"] in known else f"{e(p['role'])} ")
             + person_link(slot, p, as_of) for p in item["people"] if p["id"] != viewer]
    return f" ({', '.join(found)})" if found else ""


def _changes(slot: str, items: list[dict], person: int) -> str:
    if not items:
        return "Nothing public changed"
    lines = [f"<li><time>{e(i['date'])}</time> {happened(slot, i, viewer=person)}"
             + (f". {e(i['reason'])}" if i["reason"] else "") + "</li>"
             for i in items[::-1][:_CHANGES_SHOWN]]
    if len(items) > _CHANGES_SHOWN:
        lines.append(f"<li>{len(items) - _CHANGES_SHOWN} earlier, on their own page</li>")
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
          status: dict, token: str, operation: str, developer: bool, as_of: str = "") -> str:
    """`marks` are profiles, each with its public `changes` since `run`, the last advance."""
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
        [_who(slot, p, as_of)] + ([_changes(slot, p["changes"], p["id"])] if run else [])
        for p in marks], "Nobody yet. Open a person and choose Bookmark to follow them here")
    news = "<h2>Recent public events</h2>" + (
        '<ul class="events">' + "".join(
            f"<li><time>{e(i['date'])}</time> <span>{happened(slot, i, as_of)}</span></li>"
            for i in recent) + "</ul>" if recent else
        "<p>Nothing public has happened since the world began.</p>")
    links = ('<p class="links">' + link(f"/w/{slot}/people", "Find people", as_of) + " · "
             + link(f"/w/{slot}/notices", "Vacancy notices", as_of))
    if developer:
        links += f' · <a href="/w/{e(slot)}/dev">Developer diagnostics</a>'
    if as_of:  # the clock and saves belong to the present
        controls, save = past_notice(f"/w/{slot}", as_of), ""
    towns = "".join(
        f'<li><a class="town" href="/w/{e(slot)}/people?{e(urlencode({"settlement": s["name"]}))}">'
        f'{scene(s["name"])}<span>{e(s["name"])}</span></a></li>'
        for s in data["settlements"] if s["name"] in SCENES)
    towns = f'<ul class="towns">{towns}</ul>' if towns else ""
    return layout(f"World {slot}", towns + facts + f'<div class="controls">{controls}</div>' + links
                  + "</p>" + bookmarks + news + settlements + save)


def people(slot: str, found: dict, names: list[str], query: str, settlement: str,
           ages: str = "", as_of: str = "") -> str:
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
                          "Nobody matches") + more, top=_town(settlement))


def notices(slot: str, found: dict, names: list[str], settlement: str, as_of: str = "") -> str:
    options = "".join(
        f'<option value="{e(n)}"{" selected" if n == settlement else ""}>{e(n)}</option>'
        for n in names)
    kept = f'<input type="hidden" name="as_of" value="{e(as_of)}">' if as_of else ""
    search = (f'<form method="get" action="/w/{e(slot)}/notices">{kept}<label>Settlement '
              f'<select name="settlement"><option value="">All</option>{options}</select></label> '
              "<button>Show</button></form>")
    columns = ("number", "occupation", "grade", "workplace", "settlement", "requirements", "pay",
               "opened", "apply_by")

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
                  top=_town(settlement))


def _work_or_school(person: dict) -> str:
    """Public facts only. A job that is not public is never said to be missing."""
    if not person["alive"]:
        return ""
    school = person["school"]
    if school == "Not started":
        return "Not yet at school"
    return school if school.startswith(("At school", "In ")) else person["job"]


def _life(slot: str, timeline: list[dict], person: int, as_of: str) -> str:
    """The newest stage first, and the newest event first within it."""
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
            why = e(item["reason"] or "")
            if item["cause"]:
                why = f'<a href="#event-{e(item["cause"])}">Related event</a>'
            lines.append(f'<li id="event-{e(item["key"])}"><time>{e(item["date"])}</time> <span>'
                         + happened(slot, item, as_of, person)
                         + (f' <span class="why">{why}</span>' if why else "") + "</span></li>")
        parts.append(f"<h3>{e(name)} <small>{e(ages)}</small></h3>"
                     f'<ul class="events">{"".join(lines)}</ul>')
    return "<h2>Life so far</h2>" + ("".join(parts) or "<p>Nothing public is recorded</p>")


def profile(slot: str, data: dict, timeline: list[dict], marked: bool, token: str,
            as_of: str, developer: bool) -> str:
    household = data["household"]
    household = (e(household) if isinstance(household, str) else
                 ", ".join(person_link(slot, p, as_of) for p in household) or "Lives alone")
    facts = [("Age", e(data["age"]) + ("" if data["alive"] else " (died)")),
             ("Settlement", e(data["settlement"])), ("Job", e(data["job"])),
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
                  + summary + f'<div class="controls">{bookmark}{view}</div>' + relatives
                  + _life(slot, timeline, data["id"], as_of), top=_town(data["settlement"]))


def developer(slot: str, title: str, data: dict) -> str:
    text = e(json.dumps(data, indent=2, default=str, ensure_ascii=False))
    return layout(title, f'<p><a href="/w/{e(slot)}">Overview</a></p><pre>{text}</pre>',
                  developer=True)


def message(title: str, text: str) -> str:
    return layout(title, f"<p>{e(text)}</p>")
