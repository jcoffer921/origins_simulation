"""What the rule for daily places (origin.engine.days) comes to in ordinary worlds. Only reads them.

Usage: py -3.14 tools/days_report.py TASK OUT_DIR

library   How full the library gets: three worlds of 2,000 people over 20 years, at 4 and at 6 visits a
          year for each adult. Then every small moment others could see for which somebody had to step
          out of work or school, and how the others fell. About a minute, side by side; not for timing.
timed     How long one person's day and everybody's take, one at a time.
same      A digest of 40 whole days of one world made with Python alone and one with the Rust part.

No seed was changed after its result was seen: 31, 32 and 33, chosen before the first run.
"""
import collections
import concurrent.futures
import csv
import hashlib
import json
import os
import pathlib
import secrets
import sqlite3
import statistics
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from origin.engine import calendar, days, versions  # noqa: E402
from origin.engine.clock import DAY  # noqa: E402
from origin.engine.commands import Saves  # noqa: E402

SEEDS, YEARS, RATES = (31, 32, 33), 20, (4, 6)


def make(folder, seed: int, years: int) -> pathlib.Path:
    saves, name = Saves(pathlib.Path(folder)), f"days{seed}"
    saves.new_world(name, seed=seed)
    for _ in range(years):
        saves.advance(name, secrets.token_hex(16), saves.status(name)["revision"], months=12)
    return saves.path(name)


def clock(quarter: int) -> str:
    return f"{quarter // 4}:{quarter % 4 * 15:02}"


def opened(path) -> sqlite3.Connection:
    return sqlite3.connect(pathlib.Path(path).resolve().as_uri() + "?mode=ro", uri=True)


def last_day(conn) -> int:
    return conn.execute("SELECT sim_time FROM world").fetchone()[0] // DAY


def library(path, rate: int) -> dict:
    conn = opened(path)
    rules = json.loads(json.dumps(days.values()))
    rules["library"]["visits_a_year"] = rate
    rule, there, by_hour, came, busiest = days.Days(conn, rules), collections.Counter(), {}, 0, (0, "")
    adults = 0
    for day in range(last_day(conn)):
        date = calendar.to_date(day * DAY)
        if day % 365 == 0:
            adults += sum(p[2] == rule.library_town and rule.age(i, day) >= 18 for i, p in rule.people.items())
        if date.weekday() == 6:
            continue
        visits = [(one.start, one.end) for _, one in rule.library(day)]
        came += len(visits)
        for quarter in range(36, 76):
            number = sum(start <= quarter < end for start, end in visits)
            there[number] += 1
            total = by_hour.setdefault((date.weekday() == 5, quarter // 4), [0, 0, 0])
            total[0] += number
            total[1] += 1
            total[2] = max(total[2], number)
            if number > busiest[0]:
                busiest = number, f"{date:%A} {date} {clock(quarter)}"
        for kept in (rule._settled, rule._theirs, rule._open, rule._library):
            kept.clear()
    return {"seed": path.stem, "rate": rate, "visits a year": came / adults, "busiest": busiest, "there": there,
            "by_hour": by_hour}


def moments(path) -> dict:
    conn = opened(path)
    rule, count, rows = days.Days(conn), collections.Counter(), []
    places = dict(conn.execute("SELECT id, name FROM workplace"))
    for day in range(last_day(conn)):
        for one in rule.moments(day):
            at, inside, follows = conn.execute("SELECT at, inside, follows FROM encounter WHERE id = ?", (one.number,)).fetchone()
            count["all"] += 1
            count["somebody works there but was off, so came in"] += bool(one.off)
            count["inside a place that was closed all day"] += one.closed
            count["inside a shop whose staff had all stepped out"] += inside and not one.closed and not (
                set(one.people) & set(rule._employed(one.place, day))) and not any(
                a <= one.start and one.end <= b for a, b in rule.hours(one.place, day))
            count["after 22:00"] += one.end > 88
            count["at a school on a day without school"] += (
                rule.places[one.place][1] == "Education" and not days.is_school_day(day))
            if one.out:
                count["somebody stepped out"] += 1
                for who in one.out:
                    for duty in rule._duties(who, day):
                        if duty.doing == days.WORK and not rule._beside(who, duty, one.start, one.place):
                            count["  and left their workplace with nobody"] += not any(
                                npc != who and any(s.start < one.end and s.end > one.start for s in stays)
                                for npc, stays in rule.at_work(duty.place, day).items())
                duties = [(who, duty) for who in one.people for duty in rule._duties(who, day)]
                row = (0, 0, one.place, inside, None, one.people)
                alone = any(all(rule._beside(who, duty, start, one.place) for who, duty in duties)
                            and rule._is_open(row, day, start) for start in range(days.EARLIEST, days.LATEST + 1))
                why = ("other moments of the day came first" if alone else "one was a student or pupil, the other at work"
                       if {duty.doing for _, duty in duties} & {days.SCHOOL, days.STUDY} else
                       "their shifts, or the shop's hours, leave no common time")
                count[f"  because {why}"] += 1
                rows.append({"why": why, "date": calendar.to_date(day * DAY).isoformat(), "at": f"{clock(one.start)} to {clock(one.end)}",
                             "where": places[one.place], "that day": len(rule.moments(day)),
                             "stepped out": [", ".join(f"{s.doing} {clock(s.start)}-{clock(s.end)}" for s in
                                                       rule._duties(who, day)) for who in one.out],
                             "of": len(one.people)})
    return {"seed": path.stem, "count": count, "rows": rows}


def empty(path) -> dict:
    """How often a clinic or station that never closes has nobody at work, every tenth day."""
    conn = opened(path)
    rule, found = days.Days(conn), {}
    for day in range(3, last_day(conn), 10):
        for place in rule.workplaces(day):
            if rule.places[place][1] in ("Healthcare", "Public safety"):
                stays = [one for own in rule.at_work(place, day).values() for one in own]
                here = found.setdefault(place, [0, 0, len(stays)])
                here[0] += sum(not any(one.start <= quarter < one.end for one in stays) for quarter in range(96))
                here[1] += 96
        for kept in (rule._settled, rule._theirs, rule._open):
            kept.clear()
    names = dict(conn.execute("SELECT id, name FROM workplace"))
    return {"seed": path.stem, "found": {names[place]: row[0] / row[1] for place, row in found.items()}}


def library_task(folder) -> None:
    with concurrent.futures.ProcessPoolExecutor(12) as pool:
        paths = list(pool.map(make, [folder] * 3, SEEDS, [YEARS] * 3))
        full = [pool.submit(library, path, rate) for rate in RATES for path in paths]
        settled = [pool.submit(moments, path) for path in paths]
        alone = [pool.submit(empty, path) for path in paths]
        full, settled = [one.result() for one in full], [one.result() for one in settled]
        alone = [one.result() for one in alone]
    for one in full:
        times = sum(one["there"].values())
        print(f"{one['seed']}, {one['rate']} visits: really {one['visits a year']:.2f} a year for each adult; "
              f"busiest {one['busiest'][0]} people, {one['busiest'][1]}; "
              f"more than 12 for {sum(v for n, v in one['there'].items() if n > 12) / times:.3%} of opening time, "
              f"more than 4 for {sum(v for n, v in one['there'].items() if n > 4) / times:.1%}, nobody for {one['there'][0] / times:.1%}")
    for rate in RATES:
        print(f"\nBy hour at {rate} visits, average and most of the three worlds")
        for saturday in (False, True):
            print("  Saturday:      " if saturday else "  Monday-Friday: ", "  ".join(
                f"{hour}h {sum(o['by_hour'][saturday, hour][0] for o in full if o['rate'] == rate) / sum(o['by_hour'][saturday, hour][1] for o in full if o['rate'] == rate):.1f}/"
                f"{max(o['by_hour'][saturday, hour][2] for o in full if o['rate'] == rate)}" for hour in range(9, 19)))
    total = sum((one["count"] for one in settled), collections.Counter())
    print("\nSmall moments others could see, three worlds over", YEARS, "years")
    for what, number in sorted(total.items(), key=lambda pair: -pair[1]):
        print(f"  {number:6} {what}")
    print("\nClinics and stations with nobody at work, share of all hours")
    for one in alone:
        print(" ", one["seed"], ", ".join(f"{name} {share:.1%}" for name, share in one["found"].items()))
    listed = [{"world": one["seed"]} | row for one in settled for row in one["rows"]]
    with open(folder / "stepped-out.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, list(listed[0]) if listed else ["world"])
        writer.writeheader()
        writer.writerows(row | {"stepped out": "; ".join(row["stepped out"])} for row in listed)
    print("Every one that needed somebody to step out:", folder / "stepped-out.csv")


def timed(folder) -> None:
    path = make(folder, SEEDS[0], 8)
    conn = opened(path)
    begin = time.perf_counter()
    days.Days(conn)
    print(f"Opening a world of 2,000 people after eight years: {(time.perf_counter() - begin) * 1000:.1f} ms")
    one, everybody, room = [], [], []
    for day in range(last_day(conn) - 60, last_day(conn)):
        rule = days.Days(conn)
        begin = time.perf_counter()
        whole = rule.everybody(day)
        everybody.append((time.perf_counter() - begin) * 1000)
        begin = time.perf_counter()
        for npc_id in whole:
            rule.day(npc_id, day)
        one.append((time.perf_counter() - begin) * 1000 / len(whole))
        rule = days.Days(conn)
        begin = time.perf_counter()
        rule.library(day)
        room.append((time.perf_counter() - begin) * 1000)
    for what, found in (("one person's day, once the date is settled", one), ("everybody's day", everybody),
                        ("everybody in the library", room)):
        print(f"{what}: median {statistics.median(found):.3f} ms, slowest of {len(found)} dates {max(found):.3f} ms")
    rule = days.Days(conn)
    begin = time.perf_counter()
    rule.day(1, last_day(conn) - 5)
    print(f"the first person asked about on a date: {(time.perf_counter() - begin) * 1000:.3f} ms")


def digest(folder) -> str:
    conn = opened(make(folder, SEEDS[0], 6))
    rule = days.Days(conn)
    told = [sorted(rule.everybody(day).items()) for day in range(3, last_day(conn), last_day(conn) // 40)]
    return hashlib.sha256(repr(told).encode()).hexdigest()


def same(folder) -> None:
    runs = []
    for name, choice in (("python", "python"), ("rust", "rust")):
        (folder / name).mkdir()
        runs.append(subprocess.Popen([sys.executable, __file__, "digest", str(folder / name)], text=True,
                                     stdout=subprocess.PIPE, env=os.environ | {"ORIGIN_ENGINE": choice}))
    found = [run.communicate()[0].strip() for run in runs]
    print(*found, sep="\n")
    print("the same" if found[0].split()[-1] == found[1].split()[-1] else "DIFFERENT")


if __name__ == "__main__":
    task, folder = sys.argv[1], pathlib.Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    if any(folder.iterdir()):
        sys.exit("OUT_DIR must be empty")
    if task == "digest":
        print(versions.describe(), digest(folder))
    else:
        {"library": library_task, "timed": timed, "same": same}[task](folder)
