"""Step A of M2B, checked in ordinary worlds: nobody is made to lose, leave or find anything.

Usage: py -3.14 tools/step_a.py TASK OUT_DIR

quiet     Who has no public change, by age, beside the last ten generated years; what became of
          the children; seekers, posts and people in work, year by year; who lost a job, and
          how; and what became of empty posts and of the need a closed workplace served. Worlds
          of 2,000 and 10,000 people, three seeds, 10 years. Side by side; not for timing.
forty     The same over 40 years.
large     The same over 10 years in one world of 100,000 people.
drift     Jobs lost for each 100 people in work a year at several drifts, on worlds no other task
          uses. The setting was chosen from this and nothing else, once, and is not to be chosen
          again.
dropped   What it does that people drop older applications for a lower grade when they start a job:
          hirings, empty posts and time out of work with and without it. Six worlds of 2,000.
usual     What the average person's points are for leaving and for retiring (leave_usual and
          retire_usual in the settings). Run it if a rule about people changes.

A public change is one the player's page would show after the start: school and the start of high
school, training, being hired, rising in grade, losing a job, leaving and retiring. A move between jobs counts once. News of a
workplace is not counted: it is about the workplace.
"""
import collections
import concurrent.futures
import dataclasses
import json
import pathlib
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

from origin.bench import jobs  # noqa: E402
from origin.config import default_config  # noqa: E402
from origin.engine import calendar, job_rules  # noqa: E402
from origin.engine.clock import DAY, YEAR  # noqa: E402
from origin.engine.desk import PlainDesk  # noqa: E402
from origin.engine.education import high_school_day  # noqa: E402
from origin.engine.population import check_invariants  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.store.db import create_save, discard, open_save  # noqa: E402
from origin.store.work import GIVEN_UP, LOOKING, MOVED, SHUT, WORKING  # noqa: E402
from origin.world.region import create_world  # noqa: E402
from origin.world.synthetic import generate  # noqa: E402

SEEDS, SIZES = (1, 2, 3), (2_000, 10_000)
GROUPS = {"0-5": (0, 6), "6-17": (6, 18), "18-29": (18, 30), "30-44": (30, 45), "45-64": (45, 65),
          "65+": (65, 200), "working age 18-64": (18, 65)}
# The worlds the drift was chosen on. None of them is used for anything else.
DRIFTS = (0.05, 0.10, 0.15, 0.16, 0.17, 0.19)
CHOOSING = [(2_000, seed) for seed in range(101, 117)] + [(10_000, seed) for seed in range(101, 105)]


def world(out: pathlib.Path, size: int, seed: int, name: str, config=None):
    """2,000 people live in the region that Jay plays; more only in the benchmark's towns."""
    path = out / f"{name}-{size}-{seed}.save"
    discard(path)
    if size == 2_000:
        create_world(path, seed=seed, config=config or default_config())
        return open_save(path)
    store = create_save(path, seed=seed, cap=2 * size, scheduling="event",
                        config=config or default_config())
    generate(store, living=size, dead=size // 2, work=True)
    return store


def changes(store, start: int, end: int) -> collections.Counter:
    """How many public changes each person had after `start`, up to `end`."""
    found: collections.Counter = collections.Counter()

    def add(sql: str) -> None:
        for npc_id, *dates in store.conn.execute(sql):
            found[npc_id] += sum(at is not None and start < at <= end for at in dates)

    add("SELECT npc_id, started, ended FROM education")
    for npc_id, began, ended in store.conn.execute(  # the start of high school
            "SELECT npc_id, started, ended FROM education WHERE occupation = 0"):
        ninth = high_school_day(calendar.to_date(began).year) * DAY
        found[npc_id] += start < ninth <= end and (ended is None or ended > ninth)
    add("SELECT npc_id, started, experienced_at, senior_at,"
        f" CASE WHEN why != {MOVED} THEN ended END FROM job")
    add("SELECT npc_id, retired_at FROM retirement r WHERE NOT EXISTS (SELECT 1 FROM job j"
        " WHERE j.npc_id = r.npc_id AND j.ended = r.retired_at)")
    return found


def by_age(store, start: int, years: int) -> dict:
    """{ages at the start: [people, percent with no public change, changes each]}"""
    counted, found = changes(store, start, start + years * YEAR), {}
    people = store.conn.execute("SELECT id, birth_time FROM npc WHERE death_time IS NULL").fetchall()
    for name, (low, high) in GROUPS.items():
        own = [counted[i] for i, born in people if low * YEAR <= start - born < high * YEAR]
        found[name] = [len(own), round(100 * sum(not n for n in own) / max(1, len(own)), 1),
                       round(sum(own) / max(1, len(own)), 2)]
    return found


def grown(store, now: int, low: int, high: int) -> dict:
    """Percent of the people now `low` to `high` who have ever done each thing."""
    people = {row[0] for row in store.conn.execute(
        "SELECT id FROM npc WHERE death_time IS NULL AND birth_time > ? AND birth_time <= ?",
        (now - high * YEAR, now - low * YEAR))}
    found = {"people": len(people)}
    for name, sql in (("graduated", "education WHERE occupation = 0 AND completed = 1"),
                      ("dropped out", "education WHERE occupation = 0 AND completed = 0"),
                      ("began training", "education WHERE occupation > 0"),
                      ("completed training", "education WHERE occupation > 0 AND completed = 1"),
                      ("looked for work", "search"), ("hired", "job")):
        done = {row[0] for row in store.conn.execute(f"SELECT npc_id FROM {sql}")}
        found[name] = round(100 * len(people & done) / max(1, len(people)))
    return found


def standing(store) -> dict:
    row = jobs.standing(store)
    return {"in work": row["working_any_age"], "looking": row["looking_any_age"],
            "seekers %": round(100 * row["looking_any_age"] / max(1, row["looking_any_age"]
                                                                  + row["working_any_age"]), 1),
            "posts": store.conn.execute("SELECT COUNT(*) FROM post WHERE cut_at IS NULL OR cut_at"
                                        " > ?", (store.sim_time,)).fetchone()[0],
            "open posts": row["empty_posts"]}


def in_work(store) -> collections.Counter:
    """People in work, by age."""
    ages = [(store.sim_time - born) // YEAR for born, in store.conn.execute(
        "SELECT n.birth_time FROM job j JOIN npc n ON n.id = j.npc_id WHERE j.ended IS NULL")]
    return collections.Counter({name: sum(low <= age < high for age in ages)
                                for name, (low, high) in GROUPS.items()}) + collections.Counter(
                                    all=len(ages))


def losses(store, worked: collections.Counter) -> dict:
    """{ages: jobs lost a year for each 100 in work: [all, by a cut, by a closure]}. `worked` is
    how many years people of each age worked."""
    lost = {"post_cut": collections.Counter(), "closure": collections.Counter()}
    for how, at, born in store.conn.execute(
            "SELECT c.kind, e.sim_time, n.birth_time FROM event e JOIN event c"
            " ON c.id = e.cause_event_id JOIN event_participant p ON p.event_id = e.id"
            " JOIN npc n ON n.id = p.npc_id WHERE e.kind = 'job_loss' AND e.sim_time > 0"):
        lost[how]["all"] += 1
        for name, (low, high) in GROUPS.items():
            lost[how][name] += low * YEAR <= at - born < high * YEAR
    return {name: [round(100 * number / worked[name], 2) for number in (
        lost["post_cut"][name] + lost["closure"][name], lost["post_cut"][name],
        lost["closure"][name])] for name in ("all", *GROUPS) if worked[name] >= 100}


def empty(store, first: int) -> dict:
    """What becomes of empty posts. `first` is the first post that was not there at the start."""
    find, now = store.conn.execute, store.sim_time
    waiting = sorted((now - since) / YEAR for since, in find(
        "SELECT since FROM post WHERE cut_at IS NULL AND holder_id IS NULL"))
    given_up = find("SELECT workplace_id, occupation, cut_at FROM post WHERE cut_why = ?",
                    (GIVEN_UP,)).fetchall()
    opened = collections.defaultdict(list)
    for *kind, at in find("SELECT p.workplace_id, p.occupation, MIN(v.opened_at) FROM post p"
                          " JOIN vacancy v ON v.post_id = p.id WHERE p.id >= ? GROUP BY p.id",
                          (first,)):
        opened[tuple(kind)].append(at)
    again = [min((at - cut for at in opened[place, occupation] if at > cut), default=None)
             for place, occupation, cut in given_up]
    return {"empty now": len(waiting), "for over a year": sum(age > 1 for age in waiting),
            "for over two": sum(age > 2 for age in waiting), "given up": len(given_up),
            "given up over two years ago": sum(now - cut > 2 * YEAR for *_, cut in given_up),
            "opened again": sum(age is not None for age in again),
            "opened again within two years": sum(age is not None and age < 2 * YEAR
                                                 for age in again)}


def taken_up(store, first: int) -> dict:
    """A year after a workplace closed, how many posts the others of its kind within reach had
    gained since it told its staff, beside how many it had. Their own ups and downs are in it."""
    find = store.conn.execute
    kind = {row[0]: row[1:] for row in find(
        "SELECT w.id, CASE WHEN k.kind IS NULL THEN COALESCE(r.parent_id, r.id) ELSE r.id END,"
        " COALESCE(k.kind, w.sector), w.closing_at FROM workplace w JOIN region r ON r.id = w.region_id"
        " LEFT JOIN workplace_kind k ON k.workplace_id = w.id")}
    posts = find("SELECT p.id, p.workplace_id, p.cut_at, p.cut_why, (SELECT MIN(v.opened_at)"
                 " FROM vacancy v WHERE v.post_id = p.id) FROM post p").fetchall()
    shut, gained, closed = 0, 0, 0
    notice = default_config().work["demand"]["notice_days"] * 86_400
    for place, (reach, sector, closing) in kind.items():
        if closing is None or closing + YEAR > store.sim_time:
            continue
        told, later, closed = closing - notice, closing + YEAR, closed + 1
        for post, own, cut, why, opened in posts:
            if own == place:
                shut += why == SHUT
            elif kind[own][:2] == (reach, sector):
                gained += post >= first and told < opened <= later
                gained -= cut is not None and told < cut <= later
    return {"workplaces closed for a year": closed, "posts they had": shut,
            "gained by others within reach": gained}


def one(job: tuple) -> dict:
    out, size, seed, years = job
    store = world(pathlib.Path(out), size, seed, f"quiet{years}")
    found = {"size": size, "seed": seed, "generated": by_age(store, -10 * YEAR, 10),
             "generated at 25": grown(store, 0, 25, 26), "years": [standing(store)]}
    first = store.conn.execute("SELECT MAX(id) + 1 FROM post").fetchone()[0]
    worked, employed = collections.Counter(), in_work(store)
    store.tally = collections.Counter()
    for year in range(1, years + 1):
        before = collections.Counter(store.tally)
        advance(store, default_config(), year * YEAR)
        flow, already, employed = store.tally - before, employed, in_work(store)
        for name in employed | already:
            worked[name] += (already[name] + employed[name]) / 2
        found["years"].append(standing(store) | {
            "hired from no job": flow["hired_seeker"], "moved": flow["hired_employed"],
            "lost": flow["departed_lost"], "left": flow["departed_left"], "retired": flow["departed_retired"]
            + flow["retired_out_of_work"], "finished education": flow["entered"],
            "unfilled": flow["unfilled"], "promoted": flow["promoted"],
            "declined": flow["promotions_declined"]})
    found["simulated"] = by_age(store, 0, 10)
    if years > 10:
        found["whole run"] = by_age(store, 0, years)
    # Children at the start who are 25 to 28 now, or were in the run's first ten years.
    found["children now 25 to 27"] = grown(store, store.sim_time, 25, 28)
    found |= {"lost for each 100": losses(store, worked), "empty posts": empty(store, first),
              "taken up": taken_up(store, first), "failed_checks": check_invariants(store)}
    path = store.path
    store.close()
    discard(path)
    return found


def quiet(out: pathlib.Path, years: int = 10, sizes=SIZES, seeds=SEEDS) -> None:
    with concurrent.futures.ProcessPoolExecutor(6) as pool:
        rows = list(pool.map(one, [(str(out), size, seed, years) for size in sizes
                                   for seed in seeds]))
    (out / f"quiet{years}-{sizes[-1]}.json").write_text(json.dumps(rows, indent=1), "utf-8")
    for size in sizes:
        own = [row for row in rows if row["size"] == size]
        print(f"\n{size} people, {years} years, seeds {seeds}. Percent with no public change:")
        for name in GROUPS:
            for which in ("generated", "simulated"):
                print(f"  {name:18} {which:10}", [row[which][name][1] for row in own], "middle",
                      statistics.median(row[which][name][1] for row in own), "| changes each",
                      [row[which][name][2] for row in own])
        for row in own:
            print(" seed", row["seed"], "generated at 25", row["generated at 25"])
            print("        now 25 to 27", row["children now 25 to 27"],
                  row["failed_checks"] or "SOUND")
            for name in ("lost for each 100", "empty posts", "taken up"):
                print(f"        {name}", row[name])
            if "whole run" in row:
                print("        whole run", row["whole run"])
        for row in own:
            for year, now in enumerate(row["years"]):
                if year <= 10 or year % 10 == 0:
                    print("  seed", row["seed"], "year", year, now)


def forty(out: pathlib.Path) -> None:
    quiet(out, 40)


def large(out: pathlib.Path) -> None:
    quiet(out, 10, (100_000,), (2026,))


def _lost(job: tuple) -> tuple[float, float]:
    """(by a cut, by a closure) for each 100 in work a year. Nothing else is read or kept."""
    out, size, seed, drift = job
    config = default_config()
    config = dataclasses.replace(config, work=config.work | {
        "demand": config.work["demand"] | {"drift": drift}})
    store = world(pathlib.Path(out), size, seed, f"drift{drift}", config)
    working = "SELECT COUNT(*) FROM job WHERE ended IS NULL"
    years, held = [], store.conn.execute(working).fetchone()[0]
    for year in range(1, 11):
        advance(store, config, year * YEAR)
        before, held = held, store.conn.execute(working).fetchone()[0]
        years.append([200 * store.conn.execute(
            "SELECT COUNT(*) FROM event e JOIN event c ON c.id = e.cause_event_id WHERE"
            " e.kind = 'job_loss' AND e.sim_time > ? AND c.kind = ?",
            (year * YEAR - YEAR, kind)).fetchone()[0] / (before + held)
            for kind in ("post_cut", "closure")])
    path = store.path
    store.close()
    discard(path)
    return tuple(statistics.mean(column) for column in zip(*years))


def drift(out: pathlib.Path) -> None:
    jobs_ = [(str(out), size, seed, drift) for drift in DRIFTS for size, seed in CHOOSING]
    with concurrent.futures.ProcessPoolExecutor(6) as pool:
        rows = dict(zip(jobs_, pool.map(_lost, jobs_)))
    for value in DRIFTS:
        for size in SIZES:
            cut, shut = (statistics.mean(column) for column in zip(*(
                row for job, row in rows.items() if job[1] == size and job[3] == value)))
            print(f"drift {value:.2f}, {size:6} people: {cut + shut:.2f} jobs lost for each 100 in"
                  f" work a year, {cut:.2f} cut and {shut:.2f} closed")


def _hired(job: tuple) -> dict:
    out, seed, rule = job
    config = default_config()
    config = dataclasses.replace(config, work=config.work | {"drop_lower_applications": rule})
    store = world(pathlib.Path(out), 2_000, seed, f"dropped-{int(rule)}", config)
    store.tally = collections.Counter()
    find, years, empty_posts, looking = store.conn.execute, 10, [], []
    for year in range(1, 4 * years + 1):  # four times a year
        advance(store, config, year * YEAR // 4)
        open_now, = find("SELECT COUNT(*) FROM post WHERE cut_at IS NULL"
                         " AND holder_id IS NULL").fetchone()
        posts, = find("SELECT COUNT(*) FROM post WHERE cut_at IS NULL").fetchone()
        empty_posts.append(100 * open_now / posts)
        looking.append(find("SELECT COUNT(*) FROM worker WHERE state = ?", (LOOKING,)).fetchone()[0])
    jobs_of = collections.defaultdict(list)
    for npc_id, *row in find("SELECT npc_id, started, ended, why, occupation, grade, experienced_at,"
                             " senior_at FROM job ORDER BY npc_id, started"):
        jobs_of[npc_id].append(row)
    gaps, moves, down = [], 0, 0
    for held in jobs_of.values():
        for (_, ended, why, work, grade, risen, senior), (started, *_, new, lower, _, _) in zip(
                held, held[1:]):
            if started < 0 or ended < 0:
                continue
            if why == MOVED:
                moves += 1
                reached = max(grade, 0 if risen is None else 1, 0 if senior is None else 2)
                down += work == new and lower < reached
            else:
                gaps.append((started - ended) / DAY)
    found = {"hirings a year": store.tally["hired_seeker"] / years + store.tally["hired_employed"] / years,
             "of them, from a job": store.tally["hired_employed"] / years,
             "moves to a lower grade, all ten years": down, "moves, all ten years": moves,
             "applications dropped, all ten years": store.tally["dropped"],
             "posts empty, %": statistics.mean(empty_posts),
             "looking for work": statistics.mean(looking),
             "days out of work, middle": statistics.median(gaps),
             "days out of work, average": statistics.mean(gaps),
             "failed checks": len(check_invariants(store))}
    path = store.path
    store.close()
    discard(path)
    return found


def dropped(out: pathlib.Path) -> None:
    seeds = range(21, 27)
    with concurrent.futures.ProcessPoolExecutor(6) as pool:
        rows = list(pool.map(_hired, [(str(out), seed, rule) for rule in (False, True)
                                      for seed in seeds]))
    before, after = rows[:len(seeds)], rows[len(seeds):]
    (out / "dropped.json").write_text(json.dumps([before, after], indent=1), "utf-8")
    for name in before[0]:
        one, two = ([row[name] for row in side] for side in (before, after))
        print(f"{name:40} {statistics.mean(one):8.2f} -> {statistics.mean(two):8.2f}   by world",
              " ".join(f"{b - a:+.1f}" for a, b in zip(one, two)))


def usual(out: pathlib.Path) -> None:
    store = world(out, 10_000, 2026, "usual")
    desk, leave, retire = PlainDesk(store, default_config().work), [], []
    for npc_id, born in store.conn.execute(
            "SELECT w.npc_id, n.birth_time FROM worker w JOIN npc n ON n.id = w.npc_id"
            " WHERE w.state = ?", (WORKING,)).fetchall():
        person = desk.person(npc_id)
        leave.append(job_rules.leaving(person, 0))
        if -born >= 60 * YEAR:
            retire.append(job_rules.retiring(person, 0))
    for name, found in (("leave_usual", leave), ("retire_usual", retire)):
        best = min(range(-50, 150), key=lambda level: abs(statistics.mean(
            job_rules.tilt(row, level) for row in found) - 1))
        print(name, best, "people", len(found), "mean",
              round(statistics.mean(job_rules.tilt(row, best) for row in found), 3), "spread",
              round(statistics.pstdev(job_rules.tilt(row, best) for row in found), 3))


TASKS = {task.__name__: task for task in (quiet, forty, large, drift, dropped, usual)}

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in TASKS:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[2]).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    TASKS[sys.argv[1]](folder)
