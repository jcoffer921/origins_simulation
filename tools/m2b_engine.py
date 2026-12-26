"""Pages, folding, scaling and record sizes, before hiring exists. Changes no engine setting.

Usage: py -3.14 tools/m2b_engine.py TASK OUT_DIR

bases    Generated populations with age rates B, for the other tasks. Side by side.
worlds   Do page limits and folding settings all give one world? 2,000 people for a century,
         100,000 and 200,000 for a year. Compares digests, side by side. Not for timing.
pages    A year by page limit: time, and the longest page, which is the longest wait to stop.
folding  A year by how often SQLite folds its log into the save, with the final fold: time,
         largest log, reopening after a kill, and looking at a world while it runs.
rise     Time for each person at 10,000, 50,000 and 100,000, and which part grows.
sizes    What each table and index takes in the 100,000-person save.
records  Alternative records, built from the same data. Run bases first.

pages, folding and rise are timings: they need mains power and a computer left alone, and count
only in a session whose M1 reference is valid (m2b_measure.py reference).
"""
import collections
import concurrent.futures
import dataclasses
import json
import pathlib
import shutil
import sqlite3
import statistics
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import m2b_measure  # noqa: E402
from origin.bench import __main__ as bench  # noqa: E402
from origin.bench import activity  # noqa: E402
from origin.config import load_config  # noqa: E402
from origin.engine import page, processes  # noqa: E402
from origin.engine.clock import DAY, YEAR  # noqa: E402
from origin.engine.population import check_invariants  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.store.db import check_current, discard, open_save  # noqa: E402
from origin.store.digest import world_digest  # noqa: E402
from origin.world.region import create_world  # noqa: E402

BASE = load_config()
SIZES = (10_000, 50_000, 100_000, 200_000)
LIMITS = (20_000, 50_000, 100_000)
RUNS = 3
MB = 1e6
# Pages of 4 KB in the log before it is folded in, and how carefully SQLite writes it.
FOLDING = ((1_000, "NORMAL"), (4_000, "NORMAL"), (16_000, "NORMAL"), (64_000, "NORMAL"),
           (16_000, "FULL"), (64_000, "FULL"))


def base(out: pathlib.Path, size: int) -> pathlib.Path:
    return out / (f"base-{size}-varied.save" if size > 2_000 else "region.save")


def make_base(job: tuple[str, int]) -> None:
    out, size = pathlib.Path(job[0]), job[1]
    if base(out, size).exists():
        return
    activity.VARIED_RATES = m2b_measure.RATES_B
    if size > 2_000:
        bench._generate(out, size, 0, "varied")
    else:
        create_world(base(out, size), seed=2026,
                     config=dataclasses.replace(BASE, age_rates=m2b_measure.RATES_B))


def bases(out: pathlib.Path) -> None:
    with concurrent.futures.ProcessPoolExecutor(5) as pool:
        list(pool.map(make_base, [(str(out), size) for size in (2_000, *SIZES)]))


class Spent:
    """Seconds in each part of a run. Timing the parts slows the run a little."""

    def __init__(self):
        self.seconds: collections.Counter = collections.Counter()

    def watch(self, owner, name: str, label: str):
        real = getattr(owner, name)

        def timed(*args, **options):
            start = time.perf_counter()
            try:
                return real(*args, **options)
            finally:
                self.seconds[label] += time.perf_counter() - start

        setattr(owner, name, timed)
        return lambda: setattr(owner, name, real)


class Statements:
    """A connection that separates commits from other single statements."""

    def __init__(self, conn, spent: Spent):
        self._conn, self._spent = conn, spent

    def __getattr__(self, name):
        return getattr(self._conn, name)

    def execute(self, sql, *values):
        start = time.perf_counter()
        try:
            return self._conn.execute(sql, *values)
        finally:
            self._spent.seconds["commit and folding" if sql == "COMMIT" else "other statements"] += (
                time.perf_counter() - start)


def log(path: pathlib.Path) -> pathlib.Path:
    return path.with_name(path.name + "-wal")


def run(source: pathlib.Path, size: int, *, years: float = 1, limit: int = BASE.page_size,
        folding: int | None = None, careful: str | None = None, digest: bool = False,
        parts: bool = False, reopen: bool = False) -> dict:
    """One copy of a base save, moved forward and closed."""
    work = source.with_name(f"work-{size}-{limit}-{folding}-{careful}.save")
    discard(work)
    shutil.copyfile(source, work)
    store = open_save(work)
    if folding is not None:
        store.conn.execute(f"PRAGMA wal_autocheckpoint = {folding}")
    if careful:
        store.conn.execute(f"PRAGMA synchronous = {careful}")
    marks, logs, looks, undo = [time.perf_counter()], [], [], []

    def between() -> bool:
        marks.append(time.perf_counter())
        logs.append(log(work).stat().st_size)
        return False

    spent = Spent()
    if parts:
        undo = [spent.watch(page.Page, "write", "writing pages"),
                spent.watch(processes, "fire", "firing")]
        store.conn = Statements(store.conn, spent)
    start = marks[0] = time.perf_counter()
    items = advance(store, dataclasses.replace(BASE, page_size=limit), int(years * YEAR),
                    should_stop=between).processed
    marks.append(time.perf_counter())
    logs.append(log(work).stat().st_size)
    for restore in undo:
        restore()
    seconds = marks[-1] - start
    found = {"advance": round(seconds, 3), "items": items, "pages": len(marks) - 2,
             "longest_page": round(max(b - a for a, b in zip(marks, marks[1:])), 3),
             "largest_log_mb": round(max(logs) / MB, 1)}
    if digest:
        found |= {"digest": world_digest(store)[:16], "failed_checks": check_invariants(store)}
    if reopen:  # what a kill at the last commit would leave, opened by a new session
        left = work.with_name("left-" + work.name)
        discard(left)
        shutil.copyfile(work, left)
        shutil.copyfile(log(work), log(left))
        for name, action in (("look_while_running", lambda: check_current(left)),
                             ("reopen", lambda: open_save(left))):
            begun = time.perf_counter()
            opened = action()
            found[name] = round(time.perf_counter() - begun, 3)
        opened.close()
        discard(left)
    begun = time.perf_counter()
    store.close()
    found["close"] = round(time.perf_counter() - begun, 3)
    found["total"] = round(seconds + found["close"], 3)
    if parts:
        rest = seconds - sum(spent.seconds.values())
        found["parts"] = {k: round(1e6 * v / size, 2) for k, v in
                          (dict(spent.seconds) | {"reading and ordering": rest}).items()}
    discard(work)
    return found


def _world(job: tuple) -> tuple:
    out, size, years, limit, folding = job
    return job[1:], run(base(pathlib.Path(out), size), size, years=years, limit=limit,
                        folding=folding, digest=True)


def worlds(out: pathlib.Path) -> None:
    settings = [(limit, None) for limit in (500, *LIMITS)] + [
        (BASE.page_size, folding) for folding in (4_000, 16_000, 64_000)]
    jobs = [(str(out), size, years, *setting) for size, years in (
        (200_000, 1), (100_000, 1), (2_000, 100)) for setting in settings]
    found = collections.defaultdict(set)
    with concurrent.futures.ProcessPoolExecutor(6) as pool:
        for (size, years, limit, folding), row in pool.map(_world, jobs):
            print(size, years, "limit", limit, "folding", folding, json.dumps(row), flush=True)
            found[size].add((row["digest"], row["items"], tuple(row["failed_checks"])))
    for size, outcomes in found.items():
        print(size, "one sound world" if len(outcomes) == 1 and not next(iter(outcomes))[2]
              else f"DIFFERENT OR UNSOUND: {outcomes}")


def _table(rows: dict, keys: tuple) -> None:
    for name, found in rows.items():
        print(name, json.dumps({key: [row[key] for row in found] for key in keys}
                               | {"median": statistics.median(row[keys[0]] for row in found)}),
              flush=True)


def pages(out: pathlib.Path) -> None:
    rows = collections.defaultdict(list)
    for _ in range(RUNS):
        for size in SIZES[2:]:
            for limit in LIMITS:
                rows[size, limit].append(run(base(out, size), size, limit=limit))
    _table(rows, ("total", "longest_page", "pages"))


def folding(out: pathlib.Path) -> None:
    rows = collections.defaultdict(list)
    for number in range(RUNS):
        order = FOLDING if number % 2 == 0 else FOLDING[::-1]  # so none is always first
        for every, careful in order:
            rows[every, careful].append(run(base(out, 100_000), 100_000, folding=every,
                                            careful=careful, reopen=True))
    _table({name: rows[name] for name in FOLDING}, (
        "total", "advance", "close", "largest_log_mb", "longest_page", "look_while_running",
        "reopen"))


def rise(out: pathlib.Path) -> None:
    for parts in (False, True):
        rows = collections.defaultdict(list)
        for _ in range(RUNS):
            for every in (1_000, 0):  # 0: never during the run
                for size in SIZES[:3]:
                    rows[every, size].append(run(base(out, size), size, folding=every, parts=parts))
        for (every, size), found in rows.items():
            print("folding", every or "never", size, "microseconds a person", json.dumps(
                {"advance": round(1e6 * statistics.median(r["advance"] for r in found) / size, 1),
                 "with_close": round(1e6 * statistics.median(r["total"] for r in found) / size, 1)}
                | ({name: statistics.median(r["parts"][name] for r in found)
                    for name in found[0]["parts"]} if parts else {})), flush=True)


def sizes(out: pathlib.Path) -> None:
    """Drop each table and index from a copy and count the pages that become free."""
    source, copy = base(out, 100_000), out / "sizes.tmp"
    shutil.copyfile(source, copy)
    conn = sqlite3.connect(copy, isolation_level=None)
    conn.execute("PRAGMA journal_mode = OFF")
    size = conn.execute("PRAGMA page_size").fetchone()[0]

    def dropped(kind: str, name: str) -> int:
        before = conn.execute("PRAGMA freelist_count").fetchone()[0]
        conn.execute(f"DROP {kind} {name}")
        return size * (conn.execute("PRAGMA freelist_count").fetchone()[0] - before)

    names = collections.defaultdict(list)
    for kind, name in conn.execute("SELECT type, name FROM sqlite_master WHERE sql IS NOT NULL"
                                   " AND name NOT LIKE 'sqlite_%'"):
        names[kind].append(name)
    for kind in ("trigger", "view"):
        for name in names[kind]:
            conn.execute(f"DROP {kind} {name}")
    rows = [(dropped("INDEX", name), f"index {name}", 0) for name in names["index"]]
    for name in names["table"]:
        count = conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        rows.append((dropped("TABLE", name), name, count))
    conn.close()
    copy.unlink()
    print(f"whole file {source.stat().st_size / MB:.1f} MB")
    for taken, name, count in sorted(rows, reverse=True):
        if taken > MB / 20:
            print(f"{taken / MB:8.2f} MB  {name}", f"{count} rows" if count else "")


# Records not adopted, and job histories both ways. Whole numbers would change stored values.
_AGO = "-1000000000 + 300000000 * {} + id % 99991"
ALTERNATIVES = {
    "relationships, whole numbers": [
        "CREATE TABLE a(f, t, a INT, b INT, c INT, d INT, e INT, PRIMARY KEY(f, t)) WITHOUT ROWID",
        "INSERT INTO a SELECT from_id, to_id, " + ", ".join(
            f"CAST({c} * 1000 AS INT)" for c in
            ("affection", "trust", "respect", "resentment", "familiarity"))
        + " FROM o.relationship ORDER BY 1, 2"],
    "events, a code for the kind and nothing for empty details": [
        "CREATE TABLE b(id INTEGER PRIMARY KEY, t INT, k INT, p TEXT, c INT)",
        "INSERT INTO b SELECT id, sim_time, 1, NULL, cause_event_id FROM o.event"],
    "participants, a code for the role": [
        "CREATE TABLE c(n INT, e INT, r INT, PRIMARY KEY(n, e, r)) WITHOUT ROWID",
        "INSERT INTO c SELECT npc_id, event_id, 1 FROM o.event_participant ORDER BY 1, 2"],
    "job histories, one row for each of 4 jobs": [
        "CREATE TABLE d(n INT, started INT, ended INT, place INT, work INT, grade INT, why INT,"
        " PRIMARY KEY(n, started)) WITHOUT ROWID",
        f"INSERT INTO d SELECT id, {_AGO.format('x')}, {_AGO.format('(x + 1)')},"
        " (id * 7919 + x) % 6000, id % 35, x % 3, 3 FROM adults, four ORDER BY 1, 2"],
    "job histories, an event for each start and end": [
        "CREATE TABLE e(id INTEGER PRIMARY KEY, t INT, kind TEXT, payload TEXT, cause INT)",
        "CREATE TABLE f(n INT, e INT, r TEXT, PRIMARY KEY(n, e, r)) WITHOUT ROWID",
        "CREATE TABLE g(e INTEGER PRIMARY KEY, v INT, o TEXT)",
        "INSERT INTO e SELECT NULL, " + _AGO.format("(x + y)") + ", 'hiring',"
        " '{\"place\": ' || ((id * 7919 + x) % 6000) || '}', NULL"
        " FROM adults, four, (SELECT 0 y UNION SELECT 1)",
        "INSERT INTO f SELECT (id * 7919) % 100000, id, 'worker' FROM e",
        "INSERT INTO g SELECT id, 2, 'initialization' FROM e"],
}


def records(out: pathlib.Path) -> None:
    copy = out / "records.tmp"
    copy.unlink(missing_ok=True)
    conn = sqlite3.connect(copy, isolation_level=None)
    conn.execute("PRAGMA journal_mode = OFF")
    conn.execute("ATTACH ? AS o", (str(base(out, 100_000)),))
    conn.execute("CREATE TEMP TABLE adults AS SELECT id FROM o.npc WHERE death_time IS NULL"
                 " AND birth_time < ?", (-18 * YEAR,))
    conn.execute("CREATE TEMP TABLE four AS SELECT 0 x UNION SELECT 1 UNION SELECT 2 UNION SELECT 3")
    size = conn.execute("PRAGMA main.page_size").fetchone()[0]
    for name, statements in ALTERNATIVES.items():
        before = conn.execute("PRAGMA main.page_count").fetchone()[0]
        for sql in statements:
            conn.execute(sql)
        taken = size * (conn.execute("PRAGMA main.page_count").fetchone()[0] - before)
        print(f"{taken / MB:8.2f} MB  {name}")
    conn.close()
    copy.unlink()


TASKS = {task.__name__: task for task in (bases, worlds, pages, folding, rise, sizes, records)}
TIMED = ("pages", "folding", "rise")

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in TASKS:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[2]).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] in TIMED:
        m2b_measure.mains()
    TASKS[sys.argv[1]](folder)
    if sys.argv[1] in TIMED:
        m2b_measure.mains()
