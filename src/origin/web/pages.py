"""HTML from view data. Every value is escaped here; nothing reads the world."""
import json
from html import escape
from urllib.parse import urlencode

from origin.engine import versions


def e(value) -> str:
    return escape(str(value), quote=True)


def layout(title: str, body: str, *, developer: bool = False) -> str:
    banner = ('<p class="developer">DEVELOPER VIEW: engine truth, not player knowledge</p>'
              if developer else "")
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>{e(title)} — Origin</title>"
            '<link rel="stylesheet" href="/style.css"></head><body><header>'
            '<a href="/">Saved worlds</a> <span class="label">PROTOTYPE</span></header>'
            f"{banner}<main><h1>{e(title)}</h1>{body}</main>"
            f"<footer>{e(versions.describe())}</footer></body></html>")


def table(caption: str, heads: list[str], rows: list[list[str]], empty: str = "None") -> str:
    """Cells are HTML already."""
    if not rows:
        return f"<h2>{e(caption)}</h2><p>{e(empty)}</p>"
    return (f"<table><caption>{e(caption)}</caption><tr>"
            + "".join(f'<th scope="col">{e(h)}</th>' for h in heads) + "</tr>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
            + "</table>")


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


def home(saves: list[dict], token: str) -> str:
    rows = [[f'<a href="/w/{e(s["name"])}">{e(s["name"])}</a>'] for s in saves]
    create = form("/new", {"token": token},
                  '<label>Name <input name="name" required maxlength="40"></label> '
                  '<label>Seed <input name="seed" type="number" value="1" required></label> '
                  "<button>New test world</button>")
    return layout("Saved worlds", table("Worlds", ["Name"], rows, "No saved worlds yet") + create)


def world(slot: str, data: dict, marks: list[dict], status: dict, token: str,
          operation: str, developer: bool, as_of: str = "") -> str:
    facts = (f"<p>Date <strong>{e(data['date'])}</strong> · living {e(data['living'])} · "
             f"births since the start {e(data['births'])} · deaths {e(data['deaths'])}</p>"
             "<p>People look for work and change jobs. Births, deaths, school, and losing or "
             "leaving a job with no other are not yet modelled, so in this version they happen "
             "only in the past.</p>")
    run = _run_controls(slot, status, token, operation)
    save = form(f"/w/{slot}/copy", {"token": token},
                '<label>Save a copy as <input name="dest" required maxlength="40"></label> '
                '<label><input type="checkbox" name="overwrite" value="yes"> '
                "Overwrite if it exists</label> <button>Save</button>")
    settlements = table("Settlements", ["Name", "Living", "Households"],
                        [[e(s["name"]), e(s["living"]), e(s["households"])]
                         for s in data["settlements"]],
                        "Not recorded for past dates" if as_of else "None")
    bookmarks = table("Bookmarks", ["Person"], [[person_link(slot, p, as_of)] for p in marks])
    links = ("<p>" + link(f"/w/{slot}/people", "Find people", as_of) + " · "
             + link(f"/w/{slot}/notices", "Vacancy notices", as_of))
    if developer:
        links += f' · <a href="/w/{e(slot)}/dev">Developer diagnostics</a>'
    if as_of:  # the clock and saves belong to the present
        run, save = past_notice(f"/w/{slot}", as_of), ""
    return layout(f"World {slot}", facts + run + save + links + "</p>" + settlements + bookmarks)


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
    rows = [[person_link(slot, p, as_of), e(p["age"]), e(p["settlement"]),
             "Living" if p["alive"] else "Died"] for p in found["people"]]
    more = ""
    if found["next"]:
        after = urlencode({"q": query, "settlement": settlement, "ages": ages,
                           "after": found["next"]} | ({"as_of": as_of} if as_of else {}))
        more = f'<p><a href="/w/{e(slot)}/people?{e(after)}">More people</a></p>'
    return layout("People", f"<p>{link(f'/w/{slot}', 'Overview', as_of)}</p>"
                  + past_notice(f"/w/{slot}/people", as_of) + search
                  + table("Results", ["Name", "Age", "Settlement", "Status"], rows,
                          "Nobody matches") + more)


def notices(slot: str, found: dict, names: list[str], settlement: str, as_of: str = "") -> str:
    options = "".join(
        f'<option value="{e(n)}"{" selected" if n == settlement else ""}>{e(n)}</option>'
        for n in names)
    kept = f'<input type="hidden" name="as_of" value="{e(as_of)}">' if as_of else ""
    search = (f'<form method="get" action="/w/{e(slot)}/notices">{kept}<label>Settlement '
              f'<select name="settlement"><option value="">All</option>{options}</select></label> '
              "<button>Show</button></form>")
    columns = ("number", "occupation", "grade", "workplace", "settlement", "requirements", "pay",
               "opened", "closes", "status")
    more = ""
    if found["next"]:
        after = urlencode({"settlement": settlement, "after": found["next"]}
                          | ({"as_of": as_of} if as_of else {}))
        more = f'<p><a href="/w/{e(slot)}/notices?{e(after)}">More notices</a></p>'
    return layout("Vacancy notices", f"<p>{link(f'/w/{slot}', 'Overview', as_of)}</p>"
                  + past_notice(f"/w/{slot}/notices", as_of) + search
                  + "<p>Open notices, and those closed in the last 30 days.</p>"
                  + table("Notices", [c.capitalize() for c in columns],
                          [[e(n[c]) for c in columns] for n in found["notices"]],
                          "No notices") + more)


def profile(slot: str, data: dict, timeline: list[dict], marked: bool, token: str,
            as_of: str, developer: bool) -> str:
    facts = [["Age", e(data["age"])], ["Status", "Living" if data["alive"] else "Died"],
             ["Settlement", e(data["settlement"])], ["School", e(data["school"])],
             ["Job", e(data["job"])]]
    household = data["household"]
    household = (e(household) if isinstance(household, str) else
                 ", ".join(person_link(slot, p, as_of) for p in household) or "Lives alone")
    relatives = table("Family", ["Relation", "Person"],
                      [[e(r["relation"]), person_link(slot, r, as_of)] for r in data["relatives"]],
                      "No recorded family")
    events = []
    for item in timeline:
        why = e(item["reason"] or "")
        if item["cause"]:
            why = f'<a href="#event-{e(item["cause"])}">Related event</a>'
        who = ", ".join(f"{e(p['role'])}: {person_link(slot, p, as_of)}" for p in item["people"])
        what = e(item["kind"].replace("_", " "))
        if item["detail"]:
            what += f" ({e(item['detail'])})"
        events.append([e(item["date"]), f'<span id="event-{e(item["key"])}">{what}</span>',
                       who, why])
    bookmark = form(f"/w/{slot}/bookmark",
                    {"token": token, "person": data["id"], "marked": "no" if marked else "yes"}
                    | ({"as_of": as_of} if as_of else {}),
                    f"<button>{'Remove bookmark' if marked else 'Bookmark'}</button>")
    view = (f'<form method="get" action="/w/{e(slot)}/p/{int(data["id"])}"><label>View as of '
            f'<input type="date" name="as_of" value="{e(as_of)}"></label> '
            "<button>Show</button></form>")
    links = (f"<p>{link(f'/w/{slot}', 'Overview', as_of)} · "
             f"{link(f'/w/{slot}/people', 'People', as_of)}")
    if developer:
        links += f' · <a href="/w/{e(slot)}/dev/p/{int(data["id"])}">Developer record</a>'
    return layout(data["name"], links + "</p>" + past_notice(f"/w/{slot}/p/{data['id']}", as_of)
                  + bookmark + view
                  + table("Profile", ["Field", "Value"], facts)
                  + f"<p><strong>Household:</strong> {household}</p>" + relatives
                  + table("Life events", ["Date", "Event", "People", "Reason"], events,
                          "Nothing public is recorded"))


def developer(slot: str, title: str, data: dict) -> str:
    text = e(json.dumps(data, indent=2, default=str))
    return layout(title, f'<p><a href="/w/{e(slot)}">Overview</a></p><pre>{text}</pre>',
                  developer=True)


def message(title: str, text: str) -> str:
    return layout(title, f"<p>{e(text)}</p>")
