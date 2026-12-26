"""Step A of M2B, checked in ordinary worlds: nobody is made to lose, leave or find anything.

Usage: py -3.14 tools/step_a.py TASK OUT_DIR

quiet     Who has no public change, by age, beside the last ten generated years; what became of
          the children; and seekers, open posts and people in work, year by year. Worlds of 2,000
          and 10,000 people, three seeds, 10 years. Side by side; not for timing.
forty     The same over 40 years.
usual     What the average person's points are for leaving and for retiring (leave_usual and
          retire_usual in the settings). Run it if a rule about people changes.

A public change is one the player's page would show after the start: school, training, being hired,
rising in grade, leaving and retiring. A move between jobs counts once.
"""
import collections
import concurrent.futures
import json
import pathlib
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

from origin.bench import jobs  # noqa: E402
from origin.config import default_config  # noqa: E402
from origin.engine import job_rules  # noqa: E402
from origin.engine.clock import YEAR  # noqa: E402
from origin.engine.desk import PlainDesk  # noqa: E402
from origin.engine.population import check_invariants  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.store.db import create_save, discard, open_save  # noqa: E402
from origin.store.work import LOOKING, MOVED, WORKING  # noqa: E402
from origin.world.region import create_world  # noqa: E402
from origin.world.synthetic import generate  # noqa: E402

SEEDS, SIZES = (1, 2, 3), (2_000, 10_000)
GROUPS = {"0-5": (0, 6), "6-17": (6, 18), "18-29": (18, 30), "30-44": (30, 45), "45-64": (45, 65),
          "65+": (65, 200), "working age 18-64": (18, 65)}


def world(out: pathlib.Path, size: int, seed: int, name: str):
    """2,000 people live in the region that Jay plays; more only in the benchmark's towns."""
    path = out / f"{name}-{size}-{seed}.save"
    discard(path)
    if size == 2_000:
        create_world(path, seed=seed)
        return open_save(path)
    store = create_save(path, seed=seed, cap=2 * size, scheduling="event", config=default_config())
    generate(store, living=size, dead=size // 2, work=True)
    return store


def changes(store, start: int, end: int) -> collections.Counter:
    """How many public changes each person had after `start`, up to `end`."""
    found: collections.Counter = collections.Counter()

    def add(sql: str) -> None:
        for npc_id, *dates in store.conn.execute(sql):
            found[npc_id] += sum(at is not None and start < at <= end for at in dates)

    add("SELECT npc_id, started, ended FROM education")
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
    for name, sql in (("finished school", "education WHERE occupation = 0 AND ended IS NOT NULL"),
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
            "open posts": row["empty_posts"]}


def one(job: tuple) -> dict:
    out, size, seed, years = job
    store = world(pathlib.Path(out), size, seed, f"quiet{years}")
    found = {"size": size, "seed": seed, "generated": by_age(store, -10 * YEAR, 10),
             "generated at 25": grown(store, 0, 25, 26), "years": [standing(store)]}
    store.tally = collections.Counter()
    for year in range(1, years + 1):
        before = collections.Counter(store.tally)
        advance(store, default_config(), year * YEAR)
        flow = store.tally - before
        found["years"].append(standing(store) | {
            "hired from no job": flow["hired_seeker"], "moved": flow["hired_employed"],
            "left": flow["departed_left"], "retired": flow["departed_retired"]
            + flow["retired_out_of_work"], "finished education": flow["entered"],
            "unfilled": flow["unfilled"]})
    found["simulated"] = by_age(store, 0, 10)
    if years > 10:
        found["whole run"] = by_age(store, 0, years)
    # Children at the start who are 25 to 28 now, or were in the run's first ten years.
    found["children now 25 to 27"] = grown(store, store.sim_time, 25, 28)
    found["failed_checks"] = check_invariants(store)
    path = store.path
    store.close()
    discard(path)
    return found


def quiet(out: pathlib.Path, years: int = 10) -> None:
    with concurrent.futures.ProcessPoolExecutor(6) as pool:
        rows = list(pool.map(one, [(str(out), size, seed, years) for size in SIZES
                                   for seed in SEEDS]))
    (out / f"quiet{years}.json").write_text(json.dumps(rows, indent=1), "utf-8")
    for size in SIZES:
        own = [row for row in rows if row["size"] == size]
        print(f"\n{size} people, {years} years, seeds {SEEDS}. Percent with no public change:")
        for name in GROUPS:
            for which in ("generated", "simulated"):
                print(f"  {name:18} {which:10}", [row[which][name][1] for row in own], "middle",
                      statistics.median(row[which][name][1] for row in own), "| changes each",
                      [row[which][name][2] for row in own])
        for row in own:
            print(" seed", row["seed"], "generated at 25", row["generated at 25"])
            print("        now 25 to 27", row["children now 25 to 27"],
                  row["failed_checks"] or "SOUND")
            if "whole run" in row:
                print("        whole run", row["whole run"])
        for row in own:
            for year, now in enumerate(row["years"]):
                if year <= 10 or year % 10 == 0:
                    print("  seed", row["seed"], "year", year, now)


def forty(out: pathlib.Path) -> None:
    quiet(out, 40)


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


TASKS = {task.__name__: task for task in (quiet, forty, usual)}

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in TASKS:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[2]).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    TASKS[sys.argv[1]](folder)
