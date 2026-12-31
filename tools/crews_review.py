"""Hours and crews (J1), for review. Nothing here changes a world that anybody plays.

Usage: py -3.14 tools/crews_review.py TASK OUT_DIR

example   One week in a clinic, a station and a shop, arranged by hand to show each rule once, marked
          EXAMPLE: who is there, who relieves whom, what is not covered and why. Writes week.html.
worlds    Three ordinary worlds over ten years, each made twice: with saved hours, and by the recipe
          from before. Work, job seekers, quiet lives, cuts, and what was not covered. Side by side;
          not for timing. Seeds 31, 32 and 33, those of the report on daily places.
stations  Seeds 101 to 120 over 20 years: police and fire posts by town, whether a station, school or
          clinic closed, and every service a town lost because its workplace closed. Each world is made
          a second time with schools and clinics that may close: lost jobs, job seekers and quiet lives
          beside each other. Side by side; not for timing. Ends with an error if one of the three kinds
          closed or a world began with too few police posts.
hours     Hours a week that 1 to 8 police officers and physicians leave open, all posts filled, by the rule
          before and the rule now.
timed     Seconds and megabytes a year at 2,000 people, one at a time.

All worlds here are made with the settings that J1 was accepted with (tests/work_of_j1.json). The real places
that came after it have a review of their own: tools/places_review.py.

The example shows what the rule does with such a week. It says nothing about how often one happens.
"""
import collections
import concurrent.futures
import contextlib
import dataclasses
import html
import json
import pathlib
import sqlite3
import statistics
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import step_a  # noqa: E402
from origin.config import default_config  # noqa: E402
from origin.engine import calendar, days, shifts, versions  # noqa: E402
from origin.engine.clock import DAY, HOUR, YEAR  # noqa: E402
from origin.engine.occupations import OCCUPATIONS  # noqa: E402
from origin.engine.population import check_invariants  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.knowledge import roster  # noqa: E402
from origin.knowledge.player import PlayerView  # noqa: E402
from origin.store.db import discard, open_save  # noqa: E402
from origin.world.region import BEFORE_HOURS, PRESET_VERSION, create_world  # noqa: E402

SEEDS, YEARS, EVERY = (31, 32, 33), 10, 10
STATIONS = range(101, 121)
STARTING = {"Millbrook": 4, "Oakridge": 3}  # police posts (CONFIRMED, 2026-12-31)
NEVER = ("Station", "School", "Clinic")  # these never close (CONFIRMED, 2026-12-31)
CLOSED = "its workplace has closed"
J1 = dataclasses.replace(default_config(), work=json.loads(  # the settings J1 was accepted with, not today's
    (ROOT / "tests" / "work_of_j1.json").read_text("utf-8")))
NUMBER = {o.name: o.id for o in OCCUPATIONS.values()}
MONDAY = 32  # February 2, 2026
LEVELS = {1: "at all hours", 2: "daily", 3: "on call"}
# The services of the example. The station has more to cover than any in a new world.
EXAMPLE = {
    "Reception": {"sector": "-", "level": 2, "days": 5, "hours": [36, 68], "crew": {"Office clerk": [1, 1]}},
    "Consultations": {"sector": "-", "level": 2, "days": 5, "hours": [36, 68], "crew": {"Physician": [1, 1]}},
    "Desk": {"sector": "-", "level": 1, "crew": {"Police officer": [1, 1]}},
    "Patrol": {"sector": "-", "level": 1, "crew": {"Police officer": [1, 1]}},
    "Fire call-out": {"sector": "-", "level": 3, "hours": [0, 96], "call_weeks": 2,
                      "crew": {"Firefighter": [1, 1]}},
    "Sales": {"sector": "-", "level": 2, "hours": [36, 68], "crew": {"Retail worker": [1, 2]}}}


def clock(quarter: int) -> str:
    return f"{quarter // 4:02}:{quarter % 4 * 15:02}"


# ---------------------------------------------------------------- the example

class Example:
    """A copy of a new world in which three workplaces are staffed by hand."""

    def __init__(self, folder: pathlib.Path):
        path = folder / "EXAMPLE.save"
        discard(path)
        create_world(path, seed=5, social=False, config=J1)
        store = open_save(path)
        advance(store, default_config(), 45 * DAY)
        store.close()
        self.conn = sqlite3.connect(path)
        run = self.conn.execute
        for trigger, in run("SELECT name FROM sqlite_master WHERE type = 'trigger' AND tbl_name = 'post_shift'").fetchall():
            run(f"DROP TRIGGER {trigger}")
        settings = json.loads(run("SELECT settings FROM world_policy").fetchone()[0])
        schedules = settings["work"]["schedules"]
        schedules["services"] = {kind: {"rank": 0} | one for kind, one in EXAMPLE.items()} | {f"{kind} ": one for kind, one in schedules["services"].items()}
        run("UPDATE service SET kind = kind || ' '")  # those of the other workplaces stay as they are
        run("UPDATE world_policy SET settings = ?", (json.dumps(settings),))
        self.free = [row[0] for row in run(
            "SELECT n.id FROM npc n JOIN worker w ON w.npc_id = n.id WHERE w.state = 3 AND n.birth_time"
            " BETWEEN ? AND ? AND NOT EXISTS (SELECT 1 FROM job j WHERE j.npc_id = n.id AND j.ended > 0)"
            " ORDER BY n.id", (-60 * YEAR, -25 * YEAR))]
        self.last_post = run("SELECT MAX(id) FROM post").fetchone()[0]
        self.notes = []

    def place(self, town: str, sector: str, services: list[str]) -> int:
        """The first of its kind there, with its staff gone and these services."""
        run = self.conn.execute
        place, = run("SELECT w.id FROM workplace w JOIN region r ON r.id = w.region_id WHERE r.name = ?"
                     " AND w.sector = ? ORDER BY w.id LIMIT 1", (town, sector)).fetchone()
        run("DELETE FROM job WHERE workplace_id = ? AND (ended IS NULL OR ended > 0)", (place,))
        run("UPDATE post SET cut_at = -1, cut_why = 1, holder_id = NULL WHERE workplace_id = ?", (place,))
        run("DELETE FROM service WHERE workplace_id = ?", (place,))
        for rank, kind in enumerate(services):
            run("INSERT INTO service VALUES (?, ?, ?, 0)", (place, rank, kind))
        return place

    def post(self, place: int, occupation: str, pattern: str, turn: int = 0, *, call=None) -> int:
        self.last_post += 1
        self.conn.execute("INSERT INTO post (id, workplace_id, occupation, grade, openings, since)"
                          " VALUES (?, ?, ?, 0, 0, 0)", (self.last_post, place, NUMBER[occupation]))
        self.conn.execute("INSERT INTO post_shift VALUES (?, 0, ?, ?, ?)", (self.last_post, pattern, turn, call))
        return self.last_post

    def hold(self, post: int, *, since: float = 0, until: float | None = None, qualified=True) -> int:
        """Times are days since Monday, or 0 for the start of the world."""
        def at(when):
            return None if when is None else int((MONDAY + when) * DAY)

        who = self.free.pop(0)
        place, occupation = self.conn.execute("SELECT workplace_id, occupation FROM post WHERE id = ?", (post,)).fetchone()
        self.conn.execute("DELETE FROM proficiency WHERE npc_id = ? AND occupation = ?", (who, occupation))
        self.conn.execute("INSERT INTO proficiency VALUES (?, ?, 0, 0, ?)", (who, occupation, int(qualified)))
        self.conn.execute("INSERT INTO job VALUES (?, ?, ?, ?, ?, 0, NULL, NULL, ?, ?)", (
            who, at(since) if since else 0, place, post, occupation, at(until), None if until is None else 3))
        if until is None:
            self.conn.execute("UPDATE post SET holder_id = ? WHERE id = ?", (who, post))
        return who

    def build(self) -> dict[str, int]:
        clinic = self.place("Millbrook", "Healthcare", ["Reception", "Consultations"])
        self.hold(self.post(clinic, "Office clerk", "standard"))
        self.hold(self.post(clinic, "Physician", "standard, long"), until=2.5)
        self.hold(self.post(clinic, "Project manager", "flexible"))
        station = self.place("Oakridge", "Public safety", ["Desk", "Patrol", "Fire call-out"])
        for pattern, turn, how in (
                ("three on, days", 0, {}), ("three on, days", 3, {}), ("three on, nights", 0, {}),
                ("three on, nights", 3, {"until": 5 + 2 / 24}),  # in the middle of a night
                ("every other day", 0, {}), ("every other day", 1, {"qualified": False}),
                ("every other night", 0, {"until": 3 + 9 / 24}), ("every other night", 1, None)):
            post = self.post(station, "Police officer", pattern, turn)
            if how is not None:
                self.hold(post, **how)
            if pattern == "every other night" and turn == 0:
                self.hold(post, since=3 + 18 / 24)  # the same day
        for week in range(2):
            self.hold(self.post(station, "Firefighter", "early day, any days", week, call=week),
                      until=4.5 if week == (MONDAY + 3) // 7 % 2 else None)
        shop = self.place("Fairmont", "Business", ["Sales"])
        self.hold(self.post(shop, "Retail worker", "standard, any days", 0))
        self.hold(self.post(shop, "Retail worker", "standard, any days", 1))
        self.hold(self.post(shop, "Cleaner", "standard, any days", 3))
        self.conn.commit()
        return {"Millbrook clinic": clinic, "Oakridge station": station, "Fairmont shop": shop}


NOTES = {
    "Millbrook clinic": [
        "The physician leaves on Wednesday at noon. Reception goes on, consultations stop.",
        "On Saturday and Sunday the clinic is closed as planned. That is not a shortage.",
        "The project manager has flexible hours. They are known after the day and never count as cover."],
    "Oakridge station": [
        "The desk comes first. With one officer there, the patrol is what is missing.",
        "One post for nights is empty all week, and one officer is not qualified and never counts.",
        "On Thursday at 9 AM an officer leaves. The next holder has the post from 6 PM, so that night is covered.",
        "Another job ends on Saturday at 2 AM, in the middle of a night shift. Nobody works after that.",
        "The firefighter on call this week leaves on Friday at noon. Being on call says nothing about an arrival."],
    "Fairmont shop": [
        "One can sell and two are better. On Monday and Saturday there is one.",
        "On Sunday only the cleaner is there, who cannot sell."]}
CSS = """body{font:16px/1.5 system-ui,sans-serif;margin:0 auto;max-width:1180px;padding:24px;background:#fbfaf7;color:#23211d}
h1,h2{line-height:1.2}h2{margin-top:44px}.tag{background:#7a2e0e;color:#fff;padding:2px 10px;border-radius:4px;font-size:14px}
.wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:900px;font-size:14px}th,td{border-bottom:1px solid #d9d4c8;padding:8px;text-align:left;vertical-align:top}
.bar{position:relative;height:26px;background:#e7e2d6;border-radius:3px;min-width:480px;overflow:hidden}.bar i{position:absolute;top:0;bottom:0;border-right:2px solid #fbfaf7;font-style:normal;font-size:12px;line-height:26px;padding-left:4px;box-sizing:border-box;overflow:hidden;white-space:nowrap;color:#fff}
.ok{background:#2f6b4f}.few{background:#5f7f3a}.gap{background:#b3361b}.off{color:#6b665b}.why{color:#8c2a14}.side{background:#f1ede2}.scale{display:flex;justify-content:space-between;font-size:12px;color:#6b665b}
@media(prefers-color-scheme:dark){body{background:#1b1a18;color:#ece8df}th,td{border-color:#3b3832}.bar{background:#34322d}.bar i{border-color:#1b1a18}.off,.scale{color:#a8a294}.why{color:#ff9d85}.side{background:#25231f}}"""


def example(folder: pathlib.Path) -> None:
    made = Example(folder)
    places = made.build()
    conn, e = made.conn, html.escape
    rule, view = days.Days(conn), PlayerView(conn)
    parts, facts = [], {}
    for title, place in places.items():
        staff = collections.OrderedDict()
        for job in sorted(rule.staff[place], key=lambda one: (one.post, one.started)):
            shift = rule.shift_of(job.post, MONDAY)
            staff[job.npc] = (len(staff) + 1, view._name(job.npc), OCCUPATIONS[job.occupation].name,
                              shifts.words(rule.schedules, job.occupation, *shift))
        parts.append(f"<h2>{e(title)}</h2><ul>" + "".join(f"<li>{e(note)}</li>" for note in NOTES[title]) + "</ul>")
        parts.append('<div class="wrap"><table><tr><th>Day</th><th>Service</th><th><div class="scale">'
                     "<span>0:00</span><span>6:00</span><span>12:00</span><span>18:00</span><span>24:00</span></div>"
                     "</th><th>Not covered</th></tr>")
        for day in range(MONDAY - 1, MONDAY + 8):
            date = calendar.to_date(day * DAY)
            side = "" if MONDAY <= day < MONDAY + 7 else ' class="side"'
            for service in roster.day(rule, place, day):
                bars, gaps = [], []
                for one in service["intervals"]:
                    who = [number for those in one["crew"].values() for number in those]
                    few = not one["missing"] and any(
                        len(one["crew"][name]) < preferred for name, (_, preferred)
                        in rule.schedules["services"][service["service"]]["crew"].items())
                    label = " + ".join(str(staff[number][0]) for number in who) or "nobody"
                    kind = "gap" if one["missing"] else "few" if few else "ok"
                    bars.append(f'<i class="{kind}" style="left:{one["from"] / .96:.2f}%;width:'
                                f'{(one["to"] - one["from"]) / .96:.2f}%" title="{clock(one["from"])} to {clock(one["to"])}">{label}</i>')
                    if one["missing"]:
                        gaps.append(f'{clock(one["from"])} to {clock(one["to"])}: {one["reason"]}')
                        minutes = (one["to"] - one["from"]) * 15
                        if MONDAY <= day < MONDAY + 7:
                            facts[title, service["service"]] = facts.get((title, service["service"]), 0) + minutes
                cell = '<div class="bar">' + "".join(bars) + "</div>" if bars else '<span class="off">closed as planned</span>'
                parts.append(f"<tr{side}><td>{date:%A}, {date:%b} {date.day}</td><td>{e(service['service'])}</td>"
                             f'<td>{cell}</td><td class="why">{"<br>".join(map(e, gaps))}</td></tr>')
        parts.append("</table></div><p>" + "<br>".join(
            f"<b>{number}</b> {e(name)}, {e(work.lower())}: {e(hours)}" for number, name, work, hours in staff.values()) + "</p>")
    station, main_station = places["Oakridge station"], conn.execute(
        "SELECT w.id FROM workplace w JOIN region r ON r.id = w.region_id WHERE r.name = 'Millbrook'"
        " AND w.sector = 'Public safety'").fetchone()[0]
    rows = []
    for day in range(MONDAY, MONDAY + 7):
        for quarter in (48, 92):
            missing = [service["service"] for service in roster.day(rule, station, day) for one in service["intervals"]
                       if one["from"] <= quarter < one["to"] and "Police officer" in one["missing"]]
            there = {who for a, b, who, planned in roster._there(rule, main_station, day, roster._jobs(
                rule, main_station, day)).get(NUMBER["Police officer"], ()) if not planned and a <= quarter < b}
            spare = [who for who in roster.backup(rule, station, day, "Police officer", quarter) if who in there]
            rows.append(f"<tr><td>{calendar.to_date(day * DAY):%A}</td><td>{clock(quarter)}</td><td>{', '.join(missing) or 'none'}"
                        f"</td><td>{len(there)}</td><td>{len(spare)}</td></tr>")
    parts.append("<h2>Help from Millbrook</h2><p>Millbrook needs two of its own officers for its desk and patrol. Only those beyond "
                 "that could help, and nothing here says that they come. Fairmont has no station and depends on both.</p>"
                 '<div class="wrap"><table><tr><th>Day</th><th>Time</th><th>Missing in Oakridge</th><th>Officers on duty in Millbrook</th>'
                 f"<th>Not needed there</th></tr>{''.join(rows)}</table></div>")
    page = (f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            f"<title>One week: who is there</title><style>{CSS}</style><p class=tag>EXAMPLE, arranged by hand</p>"
            "<h1>One week: who is there, and what is not covered</h1><p>February 2 to 8, 2026, with the Sunday before and the Monday "
            "after. Green: covered. Olive: enough, but fewer than would be good. Red: not covered. The numbers are the people "
            "listed below each table. Where two shifts meet, the next one is there 15 minutes earlier.</p>" + "".join(parts))
    (folder / "week.html").write_text(page, "utf-8")
    for key, minutes in facts.items():
        print(*key, f"{minutes / 60:g} hours not covered")
    conn.close()
    print(folder / "week.html")


# ---------------------------------------------------------------- ordinary worlds

def nobody(conn) -> dict:
    """The share of all hours, every tenth day, in which a clinic or station has nobody at work."""
    rule, found = days.Days(conn), {}
    for day in range(3, rule.now // DAY - 1, EVERY):
        for place, (_, sector, closing) in rule.places.items():
            if sector not in ("Healthcare", "Public safety") or closing is not None and closing <= day * DAY or (
                    rule.opened.get(place, -1) >= day * DAY):
                continue
            stays = [one for npc_id in rule._employed(place, day) for one in rule._duties(npc_id, day)
                     if one.doing == days.WORK and one.place == place]
            here = found.setdefault(place, [0, 0])
            here[0] += sum(not any(one.start <= quarter < one.end for one in stays) for quarter in range(96))
            here[1] += 96
    names = dict(conn.execute("SELECT id, name FROM workplace"))
    return {names[place]: round(100 * a / b, 1) for place, (a, b) in found.items()}


class Kept:
    """Which services each town has had since the world began, and who provided them until when."""

    def __init__(self, conn, rule: days.Days):
        self.services = rule.schedules["services"]
        self.provided: dict[tuple[str, str], list[tuple[int, int | None]]] = {}
        for town, kind, begun, closing in conn.execute(
                "SELECT r.name, s.kind, s.from_at, w.closing_at FROM service s JOIN workplace w ON w.id ="
                " s.workplace_id JOIN region r ON r.id = w.region_id ORDER BY 1, 2, 3"):
            self.provided.setdefault((town, kind), []).append((begun, closing))

    def lost(self, day: int) -> list[tuple[str, str]]:
        """What a town had before and nobody there provides on this day, because the workplace closed."""
        return [key for key, those in self.provided.items() if those[0][0] < (day + 1) * DAY and not any(
            begun < (day + 1) * DAY and (closing is None or closing > day * DAY) for begun, closing in those)]

    def gaps(self) -> list[tuple[str, str, int, int | None]]:
        """(town, service, from, to or None) for every time a town went without."""
        found = []
        for (town, kind), those in self.provided.items():
            until = those[0][0]
            for begun, closing in those:  # in the order in which they began
                if until is not None and begun > until:
                    found.append((town, kind, until, begun))
                until = None if until is None or closing is None else max(until, closing)
            if until is not None:
                found.append((town, kind, until, None))
        return found


def uncovered(conn) -> dict:
    """(town, service) -> hours needed and missing, by day and by night, and why. A service whose
    workplace has closed is missing until another workplace in the same town provides it."""
    rule, found = days.Days(conn), {}
    kept_up = Kept(conn, rule)
    towns = dict(conn.execute("SELECT w.id, r.name FROM workplace w JOIN region r ON r.id = w.region_id"))
    served = [place for place, in conn.execute("SELECT DISTINCT workplace_id FROM service ORDER BY 1")]
    for day in range(3, rule.now // DAY - 1, EVERY):
        for town, kind in () if rule.kinds else kept_up.lost(day):  # since J2a the roster says it
            here = found.setdefault(f"{town}: {kind}", collections.Counter())
            for quarter in range(*(shifts.window(rule.schedules["services"][kind])[(day + 3) % 7] or (0, 0))):
                when = "day" if 28 <= quarter < 76 else "night"
                here.update((f"needed, {when}", f"missing, {when}", f"why: {CLOSED}"))
        for place in served:
            for service in roster.day(rule, place, day):
                here = found.setdefault(f"{towns[place]}: {service['service']}", collections.Counter())
                for one in service["intervals"]:
                    for quarter in range(one["from"], one["to"]):
                        when = "day" if 28 <= quarter < 76 else "night"
                        here[f"needed, {when}"] += 1
                        if one["missing"]:
                            here[f"missing, {when}"] += 1
                            here[f"why: {one['reason']}"] += 1
        for kept in (rule._settled, rule._theirs, rule._open):
            kept.clear()
    return {name: dict(row) for name, row in sorted(found.items())}


def choices(conn) -> dict:
    rows = conn.execute("SELECT c.what, c.hours, c.post_id, c.at, p.workplace_id, p.occupation, p.cut_event"
                        " FROM staffing_choice c JOIN post p ON p.id = c.post_id").fetchall()
    found = collections.Counter()
    for what, hours, post, at, place, occupation, event in rows:
        name = "opened" if what == shifts.OPENED else "cut"
        found[name] += 1
        found[f"{name}, and it changed what is covered"] += hours > 0
        if what == shifts.CUT and event is not None:
            found["cut although held"] += 1
            found["cut although held, with an empty post beside it"] += conn.execute(
                "SELECT 1 FROM vacancy v JOIN post p ON p.id = v.post_id WHERE p.workplace_id = ? AND p.occupation = ?"
                " AND p.id != ? AND v.opened_at <= ? AND (v.ended_at IS NULL OR v.ended_at > ?)",
                (place, occupation, post, at, at)).fetchone() is not None
    return dict(found)


def one(job: tuple) -> dict:
    out, seed, preset, years = job
    path = pathlib.Path(out) / f"crews-{preset}-{seed}.save"
    discard(path)
    create_world(path, seed=seed, preset=preset, config=J1)
    store = open_save(path)
    first = store.conn.execute("SELECT MAX(id) + 1 FROM post").fetchone()[0]
    found = {"seed": seed, "preset": preset, "years": [step_a.standing(store)]}
    worked = collections.Counter()
    store.tally = collections.Counter()
    for year in range(1, years + 1):
        before = step_a.in_work(store)
        advance(store, default_config(), year * YEAR)
        after = step_a.in_work(store)
        for name in before | after:
            worked[name] += (before[name] + after[name]) / 2
        found["years"].append(step_a.standing(store))
    found |= {"flow": dict(store.tally), "quiet": step_a.by_age(store, 0, years),
              "generated": step_a.by_age(store, -10 * YEAR, 10), "lost": step_a.losses(store, worked),
              "empty": step_a.empty(store, first), "failed": check_invariants(store), "nobody": nobody(store.conn)}
    with contextlib.closing(sqlite3.connect(path)) as conn:
        found["evenings and nights %"] = evenings(conn)
        if preset == PRESET_VERSION:
            found |= {"uncovered": uncovered(conn), "choices": choices(conn)}
    store.close()
    return found


def evenings(conn) -> float:
    """Percent of the people in work whose hours end after 8 PM or go through the night, as a survey asks."""
    rule, late, everyone = days.Days(conn), 0, 0
    week = rule.now // DAY - 15
    for npc_id, those in rule.jobs.items():
        if any(job.ended is None and job.started < week * DAY for job in those):
            everyone += 1
            late += any(one.end > 80 or one.start < 16 for day in range(week, week + 7)
                        for one in rule._duties(npc_id, day) if one.doing == days.WORK)
    return round(100 * late / everyone, 1)


def worlds(folder: pathlib.Path) -> None:
    jobs = [(str(folder), seed, preset, YEARS) for seed in SEEDS for preset in (BEFORE_HOURS, PRESET_VERSION)]
    with concurrent.futures.ProcessPoolExecutor(6) as pool:
        rows = list(pool.map(one, jobs))
    (folder / "worlds.json").write_text(json.dumps(rows, indent=1), "utf-8")
    for row in rows:
        last = row["years"][-1]
        print(f"\nseed {row['seed']}", "BEFORE" if row["preset"] == BEFORE_HOURS else "SAVED HOURS", row["failed"] or "SOUND")
        print("  start", row["years"][0], "\n  year 10", last)
        print("  seekers % each year", [year["seekers %"] for year in row["years"]])
        print("  quiet, working age", row["quiet"]["working age 18-64"], "| generated", row["generated"]["working age 18-64"])
        print("  lost for each 100", row["lost"]["all"], "| empty posts", row["empty"])
        print("  evenings and nights %", row["evenings and nights %"], "| nobody there %", row["nobody"])
        if "choices" in row:
            print("  choices", row["choices"])
    print("\nNOT COVERED, all three worlds")
    total: dict = {}
    for row in rows:
        for name, counts in row.get("uncovered", {}).items():
            total.setdefault(name, collections.Counter()).update(counts)
    for name, counts in total.items():
        shares = [f"{when} {100 * counts[f'missing, {when}'] / counts[f'needed, {when}']:.1f}%" for when in ("day", "night")
                  if counts[f"needed, {when}"]]
        why = {key[5:]: number for key, number in counts.items() if key.startswith("why")}
        print(f"  {name:32}", *shares, {key: f"{100 * number / sum(why.values()):.0f}%" for key, number in why.items()})


def may_close():
    """Today's settings, but schools and clinics may close, as before 2026-12-31's last decision."""
    work = json.loads(json.dumps(J1.work))
    work["demand"]["never_close"] = ["Public safety"]
    return dataclasses.replace(default_config(), work=work)


def desk(conn) -> list[dict]:
    """Every change of Millbrook's police posts: how many are to stay, and the hours a week that the
    desk and the patrol would be open were all of them held. No holder is read."""
    rules = shifts.read_rules(conn)
    place, = conn.execute("SELECT w.id FROM workplace w JOIN region r ON r.id = w.region_id WHERE w.sector ="
                          " 'Public safety' AND r.name = 'Millbrook' ORDER BY w.id LIMIT 1").fetchone()
    posts = conn.execute(
        "SELECT s.from_at, COALESCE(c.at, p.cut_at), p.cut_why, s.pattern, s.turn, s.call_week FROM post p JOIN"
        " post_shift s ON s.post_id = p.id LEFT JOIN staffing_choice c ON c.post_id = p.id AND c.what = ? WHERE"
        " p.workplace_id = ? AND p.occupation = ? ORDER BY p.id", (shifts.CUT, place, NUMBER["Police officer"])).fetchall()
    found = []
    for at in sorted({*(row[0] for row in posts), *(row[1] for row in posts if row[1] is not None)}):
        crew = [shifts.Shift(*row[3:6]) for row in posts
                if row[0] <= at and (row[1] is None or row[1] > at)]
        gone = [row[2] for row in posts if row[1] == at]
        found.append({"at": at, "posts": len(crew), "cut": gone,
                      "open": shifts.missing_each(rules, NUMBER["Police officer"], ["Police desk", "Police patrol"], crew)})
    return found


def station(job: tuple) -> dict:
    out, seed, closing = job
    path = pathlib.Path(out) / f"stations-{seed}{'-may-close' if closing else ''}.save"
    discard(path)
    create_world(path, seed=seed, config=may_close() if closing else J1)
    store = open_save(path)
    found = {"seed": seed, "posts": {}, "years": [step_a.standing(store)]}
    worked, before = collections.Counter(), step_a.in_work(store)
    for year in range(21):
        advance(store, default_config(), year * YEAR)
        if year:
            after = step_a.in_work(store)
            for name in before | after:
                worked[name] += (before[name] + after[name]) / 2
            before = after
            found["years"].append(step_a.standing(store))
        if year % 10:
            continue
        found["posts"][year] = {f"{town}, {work}": store.conn.execute(
            "SELECT COUNT(*), COUNT(p.holder_id) FROM post p JOIN workplace w ON w.id = p.workplace_id JOIN region r"
            " ON r.id = w.region_id WHERE r.name = ? AND p.occupation = ? AND p.cut_at IS NULL",
            (town, NUMBER[name])).fetchone() for town in STARTING
            for work, name in (("police", "Police officer"), ("fire", "Firefighter"))}
    names = store.conn.execute("SELECT name, closing_at FROM workplace WHERE closing_at IS NOT NULL").fetchall()
    found |= {"never": [name for name, _ in names if any(f" {kind} " in name for kind in NEVER)], "closed": len(names),
              "lost": Kept(store.conn, days.Days(store.conn)).gaps(), "failed": check_invariants(store),
              "jobs lost": step_a.losses(store, worked), "quiet": step_a.by_age(store, 0, 20), "desk": desk(store.conn),
              "smallest": store.conn.execute(
                  "SELECT w.name, COUNT(p.id), COUNT(p.holder_id) FROM workplace w LEFT JOIN post p ON p.workplace_id ="
                  " w.id AND p.cut_at IS NULL WHERE w.sector IN ('Public safety', 'Education', 'Healthcare') AND"
                  " w.closing_at IS NULL GROUP BY w.id ORDER BY 2 LIMIT 3").fetchall()}
    store.close()
    return found


def stations(folder: pathlib.Path) -> None:
    with concurrent.futures.ProcessPoolExecutor(12) as pool:
        every = list(pool.map(station, [(str(folder), seed, closing) for closing in (False, True) for seed in STATIONS]))
    rows, others = every[:len(STATIONS)], every[len(STATIONS):]
    (folder / "stations.json").write_text(json.dumps({"now": rows, "may close": others}, indent=1), "utf-8")
    print("All seeds, mean; schools and clinics may close, then never:")
    for name, read in (
            ("jobs lost a year for each 100 in work", lambda row: row["jobs lost"]["all"][0]),
            ("  by a cut", lambda row: row["jobs lost"]["all"][1]),
            ("  by a closure", lambda row: row["jobs lost"]["all"][2]),
            ("looking for work %, all years", lambda row: statistics.mean(one["seekers %"] for one in row["years"][1:])),
            ("looking for work %, year 20", lambda row: row["years"][-1]["seekers %"]),
            ("in work, year 20", lambda row: row["years"][-1]["in work"]),
            ("no public change in 20 years %, 18 to 64", lambda row: row["quiet"]["working age 18-64"][1]),
            ("workplaces closed", lambda row: row["closed"])):
        then, now = [read(row) for row in others], [read(row) for row in rows]
        apart = [b - a for a, b in zip(then, now)]
        print(f"  {name:44} {statistics.mean(then):8.2f} {statistics.mean(now):8.2f}   difference {statistics.mean(apart):+.2f}"
              f" +- {statistics.stdev(apart) / len(apart) ** .5:.2f}; lower in {sum(one < 0 for one in apart)}, higher in"
              f" {sum(one > 0 for one in apart)}")
    print("Smallest schools, clinics and stations after 20 years (posts, held)")
    for row in rows:
        print(f"  seed {row['seed']}:", *(f"{name} {posts} ({held})" for name, posts, held in row["smallest"]))
    print("Millbrook's desk open although there are four police posts or more")
    for row in rows:
        for one, after in zip(row["desk"], [*row["desk"][1:], {"at": 20 * YEAR}]):
            if one["posts"] >= 4 and one["open"][0]:
                print(f"  seed {row['seed']}: years {one['at'] / YEAR:.1f} to {after['at'] / YEAR:.1f}, {one['posts']} posts,"
                      f" {one['open'][0]:g} hours; cut then (why): {one['cut']}")
    print("Posts, and in brackets those held, at the start and after 10 and 20 years")
    for name in rows[0]["posts"][0]:
        print(f"  {name}")
        for row in rows:
            print(f"    seed {row['seed']}:", *(f"{all_} ({held})".rjust(8) for all_, held in (
                row["posts"][year][name] for year in (0, 10, 20))))
    print("Services a town lost because the workplace closed, in years since the start")
    for row in rows:
        for town, kind, begun, ended in row["lost"]:
            print(f"  seed {row['seed']}: {town}, {kind}, from {begun / YEAR:.1f} to "
                  + ("the end" if ended is None else f"{ended / YEAR:.1f}"))
    faults = [f"seed {row['seed']}: {what}" for row in rows for what in (
        [f"{name} closed" for name in row["never"]] + row["failed"]
        + [f"{town} began with too few police posts" for town, least in STARTING.items()
           if row["posts"][0][f"{town}, police"][0] < least])]
    print(sum(row["closed"] for row in rows), "workplaces closed in all;", faults or
          "no station, school or clinic closed, every world began with enough police posts, all SOUND")
    if faults:
        raise SystemExit(1)


def hours(folder: pathlib.Path) -> None:
    now = J1.work["schedules"]
    before = {name: value for name, value in now.items() if name != "in_rank"}
    for name, kinds in (("Police officer", ["Police desk", "Police patrol"]),
                        ("Physician", ["Emergency doctor", "Consultations"])):
        print(f"{name}: hours open a week, {' / '.join(kinds)} (together)")
        crews: dict[str, list] = {"before": [], "now": []}
        for number in range(1, 9):
            cells = []
            for when, rules in (("before", before), ("now", now)):
                crews[when].append(shifts.choose(rules, NUMBER[name], "main", kinds, crews[when])[0])
                each = shifts.missing_each(rules, NUMBER[name], kinds, crews[when])
                cells.append(f"{when} {each[0]:g} / {each[1]:g} ({sum(each):g})")
            print(f"  {number}: ", "   ".join(cells))
        print("  now, in order:", [(one.pattern, one.turn) for one in crews["now"]])


def timed(folder: pathlib.Path) -> None:
    print(versions.start())
    for preset in (BEFORE_HOURS, PRESET_VERSION):
        taken = []
        for seed in SEEDS:
            path = folder / f"timed-{preset}-{seed}.save"
            discard(path)
            create_world(path, seed=seed, preset=preset, config=J1)
            store, size = open_save(path), path.stat().st_size
            start = time.perf_counter()
            advance(store, default_config(), YEARS * YEAR)
            taken.append((time.perf_counter() - start) / YEARS)
            store.close()
            print(f"preset {preset} seed {seed}: {taken[-1]:.3f} s and {(path.stat().st_size - size) / 1e6 / YEARS:.3f} MB a year,"
                  f" {size / 1e6:.2f} MB at the start", flush=True)
            if preset == PRESET_VERSION:
                with contextlib.closing(sqlite3.connect(path)) as conn:
                    rule, first = days.Days(conn), 500
                    start = time.perf_counter()
                    places = [place for place, in conn.execute("SELECT DISTINCT workplace_id FROM service")]
                    for day in range(first, first + 7):
                        for place in places:
                            roster.day(rule, place, day)
                    print(f"  one week of {len(places)} workplaces asked for: {time.perf_counter() - start:.2f} s")
            discard(path)
        print(f"preset {preset}: median {statistics.median(taken):.3f} s a year", flush=True)


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    {"example": example, "worlds": worlds, "stations": stations, "hours": hours, "timed": timed}[sys.argv[1]](out)
