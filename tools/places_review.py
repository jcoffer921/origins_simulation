"""Real places (J2a), for review. Nothing here changes a world that anybody plays.

Usage: py -3.14 tools/places_review.py TASK OUT_DIR

table     The starting posts of seeds 31 to 33 and 101 to 120 beside Jay's table (src/origin/world/towns.toml), and
          the shortages. About a quarter of a minute.
worlds    Seeds 31 to 33 over ten years, each made twice: by the recipe of J1 and with real places. Work, job seekers,
          quiet lives, evenings and nights, small moments and what was not covered. Side by side; not for timing.
long      Seeds 101 to 120 over 20 years, twice as well: what closed and reopened, lost jobs, job seekers, and the
          smallest schools after 15 years. Ends with an error if a public place closed or a world is not sound.
week      One ordinary week in the library, a grocery, an office and Freight Sorting, and the towns as the developer
          page shows them. Everything on it was generated. Writes week.html.
timed     Seconds and megabytes a year at 2,000 people, by both recipes, one at a time.
"""
import collections
import concurrent.futures
import contextlib
import html
import json
import pathlib
import sqlite3
import statistics
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import crews_review as crews  # noqa: E402
import step_a  # noqa: E402
from origin.config import default_config  # noqa: E402
from origin.engine import calendar, days, places, shifts, versions  # noqa: E402
from origin.engine.clock import DAY, YEAR  # noqa: E402
from origin.engine.occupations import OCCUPATIONS  # noqa: E402
from origin.engine.population import check_invariants  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.knowledge import developer  # noqa: E402
from origin.knowledge.player import PlayerView  # noqa: E402
from origin.store import encounters  # noqa: E402
from origin.store.db import discard, open_save  # noqa: E402
from origin.web import pages  # noqa: E402
from origin.world import places as towns  # noqa: E402
from origin.world.region import create_world  # noqa: E402

SEEDS = (31, 32, 33, *range(101, 121))
NUMBER = {o.name: o.id for o in OCCUPATIONS.values()}
AT_ONCE = 10
COWORKERS = encounters.TIES.index("coworkers")


def starting(job: tuple) -> dict:
    """workplace -> occupation -> posts, in a new world."""
    out, seed = job
    path = pathlib.Path(out) / f"table-{seed}.save"
    discard(path)
    create_world(path, seed=seed, social=False)
    found = collections.defaultdict(collections.Counter)
    with contextlib.closing(sqlite3.connect(path)) as conn:
        for place, occupation, posts in conn.execute(
                "SELECT workplace_id, occupation, COUNT(*) FROM post GROUP BY 1, 2"):
            found[place][occupation] = posts
    discard(path)
    return {place: dict(row) for place, row in found.items()}


def table(folder: pathlib.Path) -> None:
    with concurrent.futures.ProcessPoolExecutor(AT_ONCE) as pool:
        worlds = list(pool.map(starting, [(str(folder), seed) for seed in SEEDS]))
    spots = [(town, spot) for town, those in towns.read().towns.items() for spot in those]
    apart, whole = [], collections.Counter()
    for place, (town, spot) in enumerate(spots, 1):
        have = [world.get(place, {}) for world in worlds]
        totals = [sum(row.values()) for row in have]
        whole[town] += statistics.mean(totals)
        cells = []
        for occupation, wanted in spot.staff.items():
            mean = statistics.mean(row.get(occupation, 0) for row in have)
            apart.append((abs(mean - wanted), spot.name or spot.kind, OCCUPATIONS[occupation].name, wanted, round(mean, 2)))
            cells.append(f"{OCCUPATIONS[occupation].name} {mean:.1f}")
        print(f"{town:10} {spot.name or spot.kind:34} {statistics.mean(totals):5.1f} ({min(totals)}-{max(totals)})  {', '.join(cells)}")
    print({town: round(mean, 1) for town, mean in whole.items()})
    print("furthest from the table:", *sorted(apart, reverse=True)[:5], sep="\n  ")
    kind = [spot.kind for _, spot in spots]

    def short(kinds: tuple, name: str, least: int) -> str:
        count = sum(any(world.get(place, {}).get(NUMBER[name], 0) < least for place, own in enumerate(kind, 1) if own in kinds)
                    for world in worlds)
        return f"  fewer than {least} {name.lower()} posts at any of {', '.join(kinds)}: {count} of {len(worlds)} worlds"

    print("Shortages at the start:")
    for args in ((("library",), "Librarian", 2), (("elementary school", "middle and high school"), "School administrator", 1),
                 (("elementary school", "middle and high school"), "Teacher", 1), (("fire station",), "Firefighter", 4),
                 (("small fire station",), "Firefighter", 2), (("hospital",), "Physician", 5), (("clinic",), "Physician", 1),
                 (("clinic",), "Nurse", 1), (("pharmacy",), "Pharmacist", 1), (("police headquarters",), "Police officer", 4),
                 (("police station",), "Police officer", 3)):
        print(short(*args))


def moments(conn) -> dict:
    """Small moments: how many others could see, where, and how many got a line of their own."""
    kinds, found = places.read(conn), collections.Counter()
    sectors = dict(conn.execute("SELECT id, sector FROM workplace"))
    plain = {number for number, code in conn.execute("SELECT number, code FROM moment_line") if code.startswith("plain.")}
    for place, tie, line in conn.execute("SELECT place, tie, line FROM encounter"):
        found["all"] += 1
        if place is None:
            continue
        found["seen"] += 1
        found["seen, coworkers"] += tie == COWORKERS
        found["seen, with a line of its own"] += line not in plain
        found[f"at: {kinds.scene(place) or 'elsewhere' if kinds else sectors[place]}"] += 1
    return dict(found)


def out_of_hours(conn) -> list[tuple]:
    """(kind, occupation, held posts, hours a week each works while the place is shut to the public). Those who serve the public
    or lead them only."""
    kinds, rules, found = places.read(conn), shifts.read_rules(conn), {}
    if not kinds:
        return []
    for place, occupation, *shift in conn.execute(
            "SELECT p.workplace_id, p.occupation, s.pattern, s.turn, s.call_week FROM post p JOIN post_shift s ON s.post_id = p.id"
            " WHERE p.holder_id IS NOT NULL"):
        name, week = OCCUPATIONS[occupation].name, kinds.week(place)
        if name not in SERVING or not any(week):
            continue
        shut = 0
        for day in range(28):
            if slot := shifts.slot(rules, *shift[:2], day):  # any four weeks do
                shut += slot[1] - slot[0]
                for later in (0, 1):  # a night goes on into the next day
                    public = week[(day + later + 3) % 7] or (0, 0)
                    shut -= max(0, min(slot[1], public[1] + 96 * later) - max(slot[0], public[0] + 96 * later))
        row = found.setdefault((kinds.kinds[place], name), [0, 0.0])
        row[0] += 1
        row[1] += shut / 16
    return sorted(((kind, name, n, round(hours / n, 1)) for (kind, name), (n, hours) in found.items() if hours / n >= 4),
                  key=lambda row: -row[3])


def same_place(conn) -> list[int]:
    """[moves from one job straight to another in the same work, those of them to the same workplace] since the start."""
    found, last = [0, 0], {}
    for npc_id, started, ended, place, occupation, grade in conn.execute(
            "SELECT npc_id, started, ended, workplace_id, occupation, grade FROM job ORDER BY npc_id, started"):
        before = last.get(npc_id)
        if started > 0 and before and before[0] == started and before[2] == occupation and before[3] == grade:
            found[0] += 1
            found[1] += before[1] == place
        last[npc_id] = ended, place, occupation, grade
    return found


def lived(job: tuple) -> dict:
    out, seed, old, years, whole = job
    path = pathlib.Path(out) / f"{'j1' if old else 'places'}-{seed}.save"
    discard(path)
    create_world(path, seed=seed, config=crews.J1 if old else None)
    store, size = open_save(path), path.stat().st_size
    first = store.conn.execute("SELECT MAX(id) + 1 FROM post").fetchone()[0]
    found = {"seed": seed, "old": old, "years": [step_a.standing(store)], "schools": {}}
    worked, before = collections.Counter(), step_a.in_work(store)
    store.tally = collections.Counter()
    for year in range(1, years + 1):
        advance(store, default_config(), year * YEAR)
        after = step_a.in_work(store)
        for name in before | after:
            worked[name] += (before[name] + after[name]) / 2
        before = after
        found["years"].append(step_a.standing(store))
        if year in (10, 15, 20) and not old:
            found["schools"][year] = store.conn.execute(
                "SELECT w.name, COUNT(p.id), COUNT(p.holder_id) FROM workplace w JOIN workplace_kind k ON k.workplace_id = w.id"
                " LEFT JOIN post p ON p.workplace_id = w.id AND p.cut_at IS NULL WHERE k.kind LIKE '%school' GROUP BY w.id"
                " ORDER BY 2, 1").fetchall()
    conn = store.conn
    found |= {"lost": step_a.losses(store, worked), "quiet": step_a.by_age(store, 0, years)["working age 18-64"],
              "empty": step_a.empty(store, first), "failed": check_invariants(store),
              "closed": conn.execute("SELECT COUNT(closing_at) FROM workplace").fetchone()[0],
              "opened": conn.execute("SELECT COUNT(*) FROM event WHERE kind = 'workplace_opened'").fetchone()[0],
              "taken up": step_a.taken_up(store, first), "moves": same_place(conn)}
    if not old:
        never = default_config().work["demand"]["never_close"]
        found["public closed"] = [name for name, kind in conn.execute(
            "SELECT w.name, k.kind FROM workplace w JOIN workplace_kind k ON k.workplace_id = w.id WHERE closing_at IS NOT NULL")
            if kind in never]
        found["waits"] = waits(conn, years * YEAR)
    if whole:
        conn.commit()
        with contextlib.closing(sqlite3.connect(path)) as conn:
            found |= {"moments": moments(conn), "evenings and nights %": crews.evenings(conn), "uncovered": crews.uncovered(conn),
                      "shut": out_of_hours(conn), "MB": round((path.stat().st_size - size) / 1e6 / years, 3)}
    store.close()
    return found


def waits(conn, end: int) -> list[tuple]:
    """(town, kind, days until its town had one again, or None if it still waits), for each place that closed and left none."""
    kinds, found = places.read(conn), []
    opened = dict(conn.execute("SELECT json_extract(payload, '$.workplace'), sim_time FROM event WHERE kind = 'workplace_opened'"))
    rows = {row[0]: row[1:] for row in conn.execute("SELECT w.id, r.name, w.closing_at FROM workplace w JOIN region r ON r.id = w.region_id")}
    for place, (town, closing) in rows.items():
        if closing is None or closing > end:
            continue
        others = [other for other, row in rows.items() if other != place and row[0] == town and kinds.kinds[other] == kinds.kinds[place]]
        if any(opened.get(one, -1) <= closing and (rows[one][1] is None or rows[one][1] > closing) for one in others):
            continue
        later = [opened[one] for one in others if opened.get(one, -1) > closing]
        found.append((town, kinds.kinds[place], round((min(later) - closing) / DAY) if later else None))
    return found


def both(folder: pathlib.Path, seeds, years: int, whole: bool) -> tuple[list, list]:
    jobs = [(str(folder), seed, old, years, whole) for old in (True, False) for seed in seeds]
    with concurrent.futures.ProcessPoolExecutor(AT_ONCE) as pool:
        rows = list(pool.map(lived, jobs))
    (folder / f"{'worlds' if whole else 'long'}.json").write_text(json.dumps(rows, indent=1), "utf-8")
    return rows[:len(seeds)], rows[len(seeds):]


def beside(then: list, now: list, what: tuple) -> None:
    print(f"  {'':52}      J1  places")
    for name, read in what:
        a, b = [read(row) for row in then], [read(row) for row in now]
        apart = [y - x for x, y in zip(a, b)]
        error = statistics.stdev(apart) / len(apart) ** .5 if len(apart) > 1 else 0
        print(f"  {name:52} {statistics.mean(a):7.2f} {statistics.mean(b):7.2f}   difference {statistics.mean(apart):+.2f} +- {error:.2f}"
              + (f"   {[round(x, 2) for x in a]} {[round(x, 2) for x in b]}" if len(a) < 5 else ""))


ALWAYS = (("in work, last year", lambda row: row["years"][-1]["in work"]),
          ("looking for work %, last year", lambda row: row["years"][-1]["seekers %"]),
          ("looking for work %, all years", lambda row: statistics.mean(one["seekers %"] for one in row["years"][1:])),
          ("empty posts, last year", lambda row: row["empty"]["empty now"]),
          ("jobs lost a year for each 100 in work", lambda row: row["lost"]["all"][0]),
          ("  by a cut", lambda row: row["lost"]["all"][1]),
          ("  by a closure", lambda row: row["lost"]["all"][2]),
          ("no public change, 18 to 64, %", lambda row: row["quiet"][1]),
          ("workplaces closed", lambda row: row["closed"]),
          ("workplaces opened", lambda row: row["opened"]),
          ("moves within the same work", lambda row: row["moves"][0]),
          ("  of them to the same workplace", lambda row: row["moves"][1]))


def worlds(folder: pathlib.Path) -> None:
    then, now = both(folder, (31, 32, 33), 10, True)
    names = sorted({name for row in then + now for name in row["moments"] if not name.startswith("at:")})
    beside(then, now, (*ALWAYS, ("evenings and nights %", lambda row: row["evenings and nights %"]), ("MB a year", lambda row: row["MB"]),
                       *((f"small moments: {name}", lambda row, name=name: row["moments"].get(name, 0)) for name in names)))
    for title, rows in (("J1", then), ("PLACES", now)):
        print(f"{title}: small moments others could see, by place", dict(sum((collections.Counter({k: n for k, n in row["moments"].items(
            ) if k.startswith("at:")}) for row in rows), collections.Counter())))
        total: dict = {}
        for row in rows:
            print(f"  seed {row['seed']}:", row["failed"] or "SOUND")
            for name, counts in row["uncovered"].items():
                total.setdefault(name, collections.Counter()).update(counts)
        print("  not covered, all three worlds")
        for name, counts in sorted(total.items()):
            shares = [f"{when} {100 * counts[f'missing, {when}'] / counts[f'needed, {when}']:.1f}%" for when in ("day", "night")
                      if counts[f"needed, {when}"]]
            why = {key[5:]: number for key, number in counts.items() if key.startswith("why")}
            print(f"    {name:42}", *shares, {key: f"{100 * number / sum(why.values()):.0f}%" for key, number in why.items()})
    print("At work while the place is shut to the public (kind, occupation, held posts, hours a week each), year 10")
    for row in now:
        print(f"  seed {row['seed']}:", *row["shut"], sep="\n    ")


def long(folder: pathlib.Path) -> None:
    then, now = both(folder, range(101, 121), 20, False)
    beside(then, now, ALWAYS)
    for when in (10, 15, 20):
        smallest = [min(row["schools"][when], key=lambda one: one[1]) for row in now]
        none = [(row["seed"], name) for row in now for name, posts, _ in row["schools"][when] if not posts]
        print(f"year {when}: the smallest school has {min(posts for _, posts, _ in smallest)} to {max(posts for _, posts, _ in smallest)}"
              f" posts; without any: {none or 'none'}")
    every = [one for row in now for one in row["waits"]]
    again = [wait for *_, wait in every if wait is not None]
    print(f"{sum(row['closed'] for row in now)} places closed; {len(every)} left their town without one of the kind; {len(again)} of these"
          f" reopened, after {statistics.median(again) if again else 0:.0f} days in the middle and {max(again, default=0)} at most;"
          f" still waiting: {collections.Counter(f'{town}, {kind}' for town, kind, wait in every if wait is None)}")
    faults = [f"seed {row['seed']}: {what}" for row in then + now for what in row["failed"] + [
        f"{name} closed" for name in row.get("public closed", ())]]
    print(faults or "no public place closed, all SOUND")
    if faults:
        raise SystemExit(1)


SERVING = ("Food service worker", "Chef", "Baker", "Bartender", "Restaurant manager", "Retail worker", "Pharmacist", "Physician",
           "Nurse", "Librarian", "Teacher")
WEEK_OF = (("library", "Millbrook"), ("grocery", "Millbrook"), ("business office", "Millbrook"), ("freight sorting", None))


def week(folder: pathlib.Path) -> None:
    path, e = folder / "week.save", html.escape
    discard(path)
    create_world(path, seed=31)
    store = open_save(path)
    advance(store, default_config(), 2 * YEAR + 130 * DAY)
    store.close()
    conn = sqlite3.connect(path)
    rule, view = days.Days(conn), PlayerView(conn)
    monday = rule.now // DAY - 14
    monday -= (monday + 3) % 7
    parts = []
    names = {row[0]: row[1:] for row in conn.execute("SELECT w.id, w.name, r.name FROM workplace w JOIN region r ON r.id = w.region_id")}
    for kind, town in WEEK_OF:
        place = next(p for p, name in rule.kinds.kinds.items() if name == kind and town in (None, names[p][1]) and rule.places[p][2] is None)
        width = "".join(f"<th>{calendar.to_date((monday + n) * DAY):%a}<br>{calendar.to_date((monday + n) * DAY):%b} "
                        f"{calendar.to_date((monday + n) * DAY).day}</th>" for n in range(7))
        rows, seen = [], {}
        for n in range(7):
            for npc_id, stays in rule.at_work(place, monday + n).items():
                seen.setdefault(npc_id, [""] * 7)[n] = "<br>".join(f"{crews.clock(one.start)}–{crews.clock(one.end)}" for one in stays)
        work = {job.npc: OCCUPATIONS[job.occupation].name for job in rule.staff[place]}
        for npc_id in sorted(seen, key=lambda i: (work[i], i)):
            rows.append(f"<tr><td>{e(work[npc_id])}</td>" + "".join(f"<td>{cell or '–'}</td>" for cell in seen[npc_id]) + "</tr>")
        public = rule.kinds.week(place)
        cells = []
        for n in range(7):
            there = rule.hours(place, monday + n)
            planned = f"{crews.clock(public[n][0])}–{crews.clock(public[n][1])}" if public[n] else "shut"
            cells.append(planned + "<br>" + (", ".join(f"{crews.clock(a)}–{crews.clock(b)}" for a, b in there) or "<b>nobody</b>" if public[n] else ""))
        came = ""
        if kind in ("library", "grocery"):
            count = []
            for n in range(7):
                day = monday + n
                count.append(len(rule.library(day)) if kind == "library" else sum(
                    one.place == place and one.doing == days.SHOP for stays in rule.everybody(day).values() for one in stays))
            came = "<tr><th>Visitors</th>" + "".join(f"<td>{n}</td>" for n in count) + "</tr>"
        parts.append(f"<h2>{e(names[place][0])}, {names[place][1]} ({e(kind)})</h2><div class=wrap><table><tr><th></th>{width}</tr>"
                     f"<tr><th>Public hours, and<br>when it really was open</th>{''.join(f'<td>{cell}</td>' for cell in cells)}</tr>{came}"
                     f"{''.join(rows)}</table></div>")
    notices = view.notices()["notices"][:6]
    parts.append("<h2>What a player sees of a place</h2><p>Its name, in somebody's life and in a notice. Never its staff, its size, its kind or "
                 "who is there.</p><ul>" + "".join(f"<li>{e(one['occupation'])}, {e(one['workplace'])}, {e(one['settlement'])}: "
                                                   f"{e(one['hours'])}</li>" for one in notices) + "</ul>")
    shown = pages.developer_towns("week", developer.towns(view))
    parts.append(shown[shown.index("<main>") + 6:shown.index("</main>")].replace('<p><a href="/w/week/dev">Diagnostics</a></p>', ""))
    (folder / "week.html").write_text(
        f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Real places</title>'
        f"<style>{crews.CSS} caption{{text-align:left;font-weight:bold;padding:8px 0}} .wide{{overflow-x:auto}}</style>"
        f"<p class=tag>GENERATED: an ordinary world, seed 31, nothing arranged by hand</p><h1>Real places: one week from "
        f"{calendar.to_date(monday * DAY):%B} {calendar.to_date(monday * DAY).day}, {calendar.to_date(monday * DAY).year}</h1>" + "".join(parts), "utf-8")
    conn.close()
    print(folder / "week.html")


def timed(folder: pathlib.Path) -> None:
    print(versions.start())
    for name, config in (("J1", crews.J1), ("places", None)) * 2:
        taken = []
        for seed in (31, 32, 33):
            path = folder / f"timed-{name}-{seed}.save"
            discard(path)
            create_world(path, seed=seed, config=config)
            store, size = open_save(path), path.stat().st_size
            start = time.perf_counter()
            advance(store, default_config(), 10 * YEAR)
            taken.append((time.perf_counter() - start) / 10)
            store.close()
            mb = (path.stat().st_size - size) / 1e7
        print(f"{name}: {statistics.median(taken):.3f} s a year in the middle, {mb:.2f} MB a year", [round(one, 3) for one in taken], flush=True)


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    {"table": table, "worlds": worlds, "long": long, "week": week, "timed": timed}[sys.argv[1]](out)
