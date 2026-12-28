"""The engine measured at 100,000 people, in ordinary worlds with no added load.

Usage: py -3.14 tools/m2b_first_step.py TASK OUT_DIR

bases     Starting worlds of 100,000 people with working lives, three seeds. Run it first.
balance   Do people leaving, looking, being hired and giving up balance? Years one and two at
          three seeds. Side by side; not for timing. Look at it before timing anything.
same      One world at every page limit, stepped, and simple against fast, and Python
          only against the Rust part. Side by side.
killed    The running program is killed five times at 100,000 people and resumed, by the Rust
          part and by Python in turn: once with short pages, once as shipped.
decade    Ten years at 2,000, 10,000 and 100,000 people. Not for timing.
tenth     Ten years at 100,000 people, alone and between two M1 references, for year ten.
timed     Three rounds of one run each, one at a time: 11,000, 19,000 and 30,000 looks a year,
          eight vacancies weighed, and the same world without hiring. An M1 reference runs
          before every round and after the last.
deciding  The same rounds with the deciding case alone, at three seeds.
century   2,000 people for a century, between two M1 references.
existing  Three runs each of a world without working lives: the revision before this step, this
          code, and this code in Python only, in turn.
lives     A quarter of a year at 100,000 people with none, 125 or 250 deaths and 250 births, in
          both versions, one run each.
profile   Where a year goes. Not a timing.

tenth, timed, deciding, century and existing need mains power and a computer left alone. A session does
not count if any M1 reference in it was slower than 13.53 s. If one was faster than 11.07 s, a pass
must also hold for the result times 12.3 divided by the fastest reference. Both are printed.

Whatever is built runs, and is named. ORIGIN_ENGINE=python or rust chooses.
"""
import collections
import concurrent.futures
import cProfile
import dataclasses
import hashlib
import io
import json
import os
import pathlib
import pstats
import random
import shutil
import statistics
import subprocess
import sys
import tarfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import m2a_report  # noqa: E402
import m2b_measure  # noqa: E402
from origin.bench import jobs, measure  # noqa: E402
from origin.config import default_config  # noqa: E402
from origin.engine import lifecycle, scheduler, versions  # noqa: E402
from origin.engine.clock import DAY, YEAR  # noqa: E402
from origin.engine.population import check_invariants  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.store.db import create_save, discard, open_save  # noqa: E402
from origin.store.digest import world_digest  # noqa: E402
from origin.world.synthetic import generate  # noqa: E402

MIDDLE = 12.3  # the usual M1 reference, for a computer that runs faster than the window
LIMITS = 12.0,  # the most any year may take, year ten included
PAUSE = 30  # seconds before each timed run, so that heat from the last one has gone
MONTHLY = {"page_size": 50_000, "page_span_seconds": 30 * DAY}  # as until 2026-12-26
BEFORE = "aa5afa4"  # the last revision before this step's engine work
SIZE, SEEDS, RUNS, LOOKS = 100_000, (2026, 2027, 2028), 3, 19_000
CASES = {
    "19000 looks": {}, "seed 2027": {"seed": 2027}, "seed 2028": {"seed": 2028}, "11000 looks": {"looks": 11_000}, "30000 looks": {"looks": 30_000},
    "19000 looks, eight weighed": {"weighed": 8},
    "no hiring": {"hiring": False}}


def base(out: pathlib.Path, seed: int, size: int = SIZE) -> pathlib.Path:
    return out / f"working-{size}-{seed}.save"


def make_base(job: tuple) -> str:
    path, start = base(pathlib.Path(job[0]), *job[1:]), time.perf_counter()
    if not path.exists():
        partial = path.with_suffix(".partial")
        discard(partial)
        store = create_save(partial, seed=job[1], cap=round(1.1 * job[2]), scheduling="event",
                            config=default_config())
        generate(store, living=job[2], dead=job[2] // 2, work=True)
        found = check_invariants(store)
        store.close()
        if found:
            raise SystemExit(f"{path.name}: {found}")
        partial.rename(path)
    return f"{path.name} {path.stat().st_size / 1e6:.0f} MB {time.perf_counter() - start:.0f} s"


def run(out: str, name: str, *, seed: int = 2026, size: int = SIZE, looks: int = LOOKS,
        weighed: int = 4, hiring: bool = True, years: int = 2, step: int = YEAR, profile: bool = False, end: int | None = None,
        **config) -> dict:
    """One copy of a base moved forward, with no load added. Only the engine's own work is timed: moving forward, and closing the save after the last year."""
    path = pathlib.Path(out) / f"run-{name.replace(' ', '-').replace(',', '')}.save"
    discard(path)
    shutil.copyfile(base(pathlib.Path(out), seed, size), path)
    store, rules = open_save(path), default_config().work
    changes = {"look": jobs.scaled_looks(rules, looks / LOOKS), "vacancies_weighed": weighed}
    with store.transaction():
        jobs.change_rules(store, **changes)
        if not hiring:  # the same people and timers, with nobody able to work
            store.conn.execute("DELETE FROM queue WHERE kind IN ('seek', 'vacancy_close', 'retire',"
                               " 'work_entry', 'school_start', 'high_school_start',"
                               " 'school_year', 'intake', 'promotion',"
                               " 'training_start', 'training_doubt', 'training_end', 'workplace_review',"
                               " 'workplace_closed', 'workplace_missing')")
            store.conn.execute("DELETE FROM worker")
    rules, found = rules | changes, {"case": name, "years": []}
    settings = dataclasses.replace(default_config(), **config)
    for year in range(years):
        size_before, before = path.stat().st_size, jobs.standing(store)
        store.tally = collections.Counter()
        seekers, seconds, cpu = [], 0.0, 0.0
        profiler = cProfile.Profile() if profile else None
        while store.sim_time < (year + 1) * YEAR:
            target = min((year + 1) * YEAR, store.sim_time + step)
            start, worked = time.perf_counter(), time.process_time()
            if profiler:
                profiler.enable()
            advance(store, settings, target)
            if profiler:
                profiler.disable()
            seconds += time.perf_counter() - start
            cpu += time.process_time() - worked
            seekers.append(jobs.standing(store)["seekers_percent"])
        after, tally = jobs.standing(store), dict(store.tally)
        store.tally = None
        if year == years - 1:
            found["digest"], found["failed_checks"] = world_digest(store), (
                check_invariants(store) if hiring else [])  # without workers, jobs have no holders
            start = time.perf_counter()
            store.close()
            seconds += time.perf_counter() - start
        else:  # fold the log in, so growth is that of the save itself
            store.close()
            store = open_save(path)
        employed = (before["working_any_age"] + after["working_any_age"]) / 2
        found["years"].append({
            "seconds": round(seconds, 2), "cpu": round(cpu, 2),
            "growth_mb": round((path.stat().st_size - size_before) / 1e6, 1),
            "direct_percent": round(100 * tally.get("changed_employer", 0) / max(1, employed), 2),
            "seekers_percent": [min(seekers), round(statistics.mean(seekers), 2), max(seekers)],
            "before": before, "after": after,
            "tally": tally})
        if profiler:
            text = io.StringIO()
            pstats.Stats(profiler, stream=text).sort_stats("tottime").print_stats(28)
            found["profile"] = text.getvalue()
    found["peak_memory_mb"] = round(measure.peak_memory_bytes() / 1e6)
    discard(path)
    return found


def alone(out: pathlib.Path, name: str, engine: str | None = None, task: str = "run",
          **options) -> dict:
    """In a process of its own, so memory and caches are never shared between runs."""
    code = ("import json, sys; sys.path[:0] = json.loads(sys.argv[1]); import m2b_first_step as m;"
            " print(json.dumps(getattr(m, sys.argv[5])(sys.argv[2], sys.argv[3],"
            " **json.loads(sys.argv[4]))))")
    done = subprocess.run([sys.executable, "-c", code, json.dumps(sys.path[:2]), str(out), name,
                           json.dumps(options), task], capture_output=True, text=True,
                          env=os.environ | ({"ORIGIN_ENGINE": engine} if engine else {}))
    if done.returncode:
        raise SystemExit(done.stderr)
    return json.loads(done.stdout)


def together(out: pathlib.Path, rows: dict[str, dict], workers: int = 4) -> dict[str, dict]:
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        waiting = {name: pool.submit(alone, out, name, **options)
                   for name, options in rows.items()}
        return {name: result.result() for name, result in waiting.items()}


def bases(out: pathlib.Path) -> None:
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        for line in pool.map(make_base, [(str(out), seed, SIZE) for seed in SEEDS]
                             + [(str(out), 2026, 10_000), (str(out), 2026, 2_000)]):
            print(line, flush=True)


def _flow(year: dict) -> dict:
    t = collections.Counter(year["tally"])
    started = t["searches_started"]
    ended = t["searches_ended"]
    return {"direct_percent": year["direct_percent"],
            "left": t["departed_left"], "retired": t["departed_retired"]
            + t["retired_out_of_work"], "finished_education": t["entered"],
            "started_looking": started, "of_them_on_their_own": t["searches_on_initiative"],
            "of_them_at_once": t["searches_at_once"],
            "of_them_after_education": t["searches_after_education"],
            "hired_from_no_job": t["hired_seeker"], "gave_up": t["gave_up"],
            # An application sent earlier can still succeed.
            "of_the_hired_no_longer_looking": t["hired_seeker"] + t["gave_up"] - ended,
            "seekers_before": year["before"]["looking_any_age"],
            "seekers_after": year["after"]["looking_any_age"],
            "unexplained": year["before"]["looking_any_age"] + started - ended
            - year["after"]["looking_any_age"],
            "seekers_percent_low_mean_high": year["seekers_percent"],
            "working": [year["before"]["working_any_age"], year["after"]["working_any_age"]],
            "empty_posts": [year["before"]["empty_posts"], year["after"]["empty_posts"]],
            "employed_looks": t["employed_looks"], "seeker_looks": t["seeker_looks"],
            "notices_known": round(t["known"] / max(1, t["employed_looks"] + t["seeker_looks"])),
            "applications": t["employed_applications"] + t["seeker_applications"],
            "offers": t["offers"], "accepted": t["accepted"], "withdrawn": t["withdrawn"],
            "refusals": t["refusals"], "significant_refusals": t["significant_refusals"],
            "mean_search_months": round(t["search_seconds"] / max(1, t["searches_ended"])
                                        / DAY / 30.4, 1)}


def balance(out: pathlib.Path) -> None:
    month = {"step": YEAR // 12}
    found = together(out, {f"seed {seed}": month | {"seed": seed} for seed in SEEDS} | {
        "11000 looks": month | {"looks": 11_000}, "30000 looks": month | {"looks": 30_000},
        "eight weighed": month | {"weighed": 8}})
    for name, row in found.items():
        for number, year in enumerate(row["years"], 1):
            print(name, "| year", number, json.dumps(_flow(year)), flush=True)
        if row["failed_checks"]:
            print("  UNSOUND", row["failed_checks"])


def same(out: pathlib.Path) -> None:
    large = {f"limit {limit}": {"page_size": limit} for limit in (5_000, 20_000, 50_000, 150_000)}
    large["written every month"] = MONTHLY
    large["python only"] = {"engine": "python"}
    small = {"small fast": {}, "small python only": {"engine": "python"}, "small, written every month": MONTHLY,
             "small simple": {"hiring_reference": True},
             "small simple, short pages": {"hiring_reference": True, "page_size": 777},
             "small stepped": {"step": 11 * DAY + 7}}
    found = together(out, large | {"stepped": {"step": 45 * DAY + 13}}
                     | {name: options | {"size": 10_000, "years": 5} for name, options in small.items()})
    # Five years, so that people who were children at the start leave school in some of them.
    for size, names in (("100,000 people, two years", [*large, "stepped"]),
                        ("10,000 people, five years", small)):
        digests = {found[name]["digest"] for name in names}
        sound = not any(found[name]["failed_checks"] for name in names)
        print(size, {name: found[name]["digest"][:12] for name in names},
              "ONE SOUND WORLD" if len(digests) == 1 and sound else "DIFFERENT OR UNSOUND",
              {"accepted offers": sum(year["tally"]["accepted"] for year in found[names[0] if isinstance(
                  names, list) else "small fast"]["years"])}, flush=True)


def _long(row: dict, size: int, every: int = 1) -> None:
    for number, year in enumerate(row["years"], 1):
        if number % every == 0:
            print(size, "| year", number, json.dumps(
                {"seconds": year["seconds"], "growth_mb": year["growth_mb"],
                 "neither": year["after"]["neither"], "seekers_percent_now":
                 year["after"]["seekers_percent"]} | {key: value for key, value in _flow(
                     year).items() if key in (
                         "direct_percent", "left", "retired", "finished_education",
                         "hired_from_no_job", "gave_up", "seekers_after",
                         "unexplained", "working", "empty_posts", "applications")}), flush=True)
    print(size, "memory MB", row["peak_memory_mb"], "digest", row["digest"][:12],
          "UNSOUND" if row["failed_checks"] else "SOUND", row["failed_checks"], flush=True)


def decade(out: pathlib.Path) -> None:
    sizes = (2_000, 10_000, SIZE)
    for size, row in zip(sizes, together(out, {
            f"decade {size}": {"size": size, "years": 10} for size in sizes}).values()):
        _long(row, size)


KILLED = """
import json, pathlib, sys
sys.path[:0] = json.loads(sys.argv[1])
from origin.config import default_config
from origin.engine.clock import YEAR
from origin.engine.scheduler import advance
from origin.store.db import open_save
store = open_save(pathlib.Path(sys.argv[2]))
import dataclasses
advance(store, dataclasses.replace(default_config(), **json.loads(sys.argv[3])),
        int(sys.argv[4]) * YEAR,
        should_stop=lambda: print(store.sim_time, flush=True))
store.close()
"""


def killed(out: pathlib.Path) -> None:
    """Killed without warning at different moments, inside a page and not only between two."""
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        for line in pool.map(lambda job: _killed(out, *job), (
                ("short pages", {"page_size": 5000}, 1, lambda n: (8 + 3 * n, 0.031 * (n + 1))),
                ("as shipped", {}, 2, lambda n: (1, 0.35 * (n + 1))))):
            print(line, flush=True)


def _killed(out: pathlib.Path, name: str, config: dict, years: int, moment) -> str:
    """moment(n): how many finished pages the n-th kill waits for, and seconds after that."""
    path = out / f"killed-{name.replace(' ', '-')}.save"
    discard(path)
    shutil.copyfile(base(out, 2026), path)
    control = path.with_name(f"control-{path.name}")
    shutil.copyfile(path, control)
    reached = []
    turns = ("rust" if versions.chosen() == "rust" else "python", "python")
    for number in range(6):
        process = subprocess.Popen([sys.executable, "-c", KILLED, json.dumps(sys.path[:2]),
                                    str(path), json.dumps(config), str(years)], stdout=subprocess.PIPE, text=True,
                                   env=os.environ | {"ORIGIN_ENGINE": turns[number % 2]})
        if number < 5:
            pages, wait = moment(number)
            for _ in range(pages):
                line = process.stdout.readline()
            time.sleep(wait)
            process.kill()
            reached.append(round(int(line) / DAY))
        process.communicate()
    if process.returncode:
        raise SystemExit("the last run failed")
    digests = []
    for save in (path, control):
        store = open_save(save)
        if save == control:
            advance(store, default_config(), years * YEAR)
        digests.append((world_digest(store), check_invariants(store)))
        store.close()
        discard(save)
    return (f"{name}: killed after day {reached} and resumed: {turns} " + (
        "ONE SOUND WORLD" if digests[0] == digests[1] and not digests[0][1] else
        f"DIFFERENT OR UNSOUND {digests}"))


def speed() -> float:
    """Seconds for one fixed calculation. It shows a computer that slowed down on the way; no
    timing is ever rescaled by it."""
    start = time.perf_counter()
    for _ in range(700_000):
        hashlib.blake2b(b"speed", digest_size=8).digest()
    return round(time.perf_counter() - start, 2)


def verdict(references: list[float], seconds: float, limit: float) -> tuple[str, float | None]:
    """The owner's rule of 2026-12-26: (PASS, FAIL or DOES NOT COUNT, the stricter figure).

    One reference slower than the window and nothing counts. If one is faster, a pass counts
    only if the result times 12.3 divided by the fastest reference also passes."""
    low, high = m2b_measure.REFERENCE_WINDOW
    if max(references) > high:
        return "DOES NOT COUNT", None
    strict = None
    if min(references) < low:
        strict = round(seconds * MIDDLE / min(references), 2)
    if seconds > limit:
        return "FAIL", strict
    return "PASS" if strict is None or strict <= limit else "DOES NOT COUNT", strict


def judged(references: list[float], seconds: float, limit: float) -> str:
    found, strict = verdict(references, seconds, limit)
    return (f"{seconds} s" + (f", or {strict} s by the stricter rule," if strict else "")
            + f" against {limit}: {found}")


def _reference(out: pathlib.Path) -> float:
    time.sleep(PAUSE)
    return m2b_measure._bench(out, "m1", SIZE)["seconds"]


def century(out: pathlib.Path) -> None:
    m2b_measure.mains()
    references = [_reference(out)]
    time.sleep(PAUSE)
    row = alone(out, "century", size=2_000, years=100)
    references.append(_reference(out))
    m2b_measure.mains()
    _long(row, 2_000, 10)
    total = round(sum(year["seconds"] for year in row["years"]), 1)
    print(versions.start(), "REFERENCES", references, "CENTURY", judged(references, total, 60.0),
          "slowest year", max(year["seconds"] for year in row["years"]), flush=True)


def tenth(out: pathlib.Path) -> None:
    m2b_measure.mains()
    references = [_reference(out)]
    time.sleep(PAUSE)
    row = alone(out, "tenth", years=10)
    references.append(_reference(out))
    m2b_measure.mains()
    _long(row, SIZE)
    print(versions.start(), "REFERENCES", references, "START MB",
          round(base(out, 2026).stat().st_size / 1e6), "YEAR TEN",
          *(judged(references, row["years"][-1]["seconds"], limit) for limit in LIMITS),
          "slowest year", max(year["seconds"] for year in row["years"]), flush=True)


def timed(out: pathlib.Path, cases: tuple = tuple(CASES), save: str = "timed") -> None:
    """An M1 reference before every round and after the last, since a computer can change within
    a session."""
    m2b_measure.mains()
    print(versions.start(), flush=True)
    rows, references = collections.defaultdict(list), []
    for number in range(RUNS):
        references.append(_reference(out))
        order = cases if number % 2 == 0 else cases[::-1]  # none is always first
        for name in order:
            time.sleep(PAUSE)
            before = speed()
            row = alone(out, name, **CASES[name])
            rows[name].append(row)
            print(name, json.dumps({
                "seconds": [y["seconds"] for y in row["years"]],
                "cpu": [y["cpu"] for y in row["years"]], "memory_mb": row["peak_memory_mb"],
                "speed_before_and_after": [before, speed()],
                "growth_mb": [y["growth_mb"] for y in row["years"]],
                "direct_percent": [y["direct_percent"] for y in row["years"]],
                "applications": [_flow(y)["applications"] for y in row["years"]],
                "failed": row["failed_checks"], "digest": row["digest"][:8]}), flush=True)
    references.append(_reference(out))
    m2b_measure.mains()
    print("REFERENCES", references, flush=True)
    for name in cases:
        medians = [statistics.median(r["years"][y]["seconds"] for r in rows[name])
                   for y in (0, 1)]
        print("MEDIAN", name, medians, flush=True)
        for limit in LIMITS:
            print("  ", judged(references, max(medians), limit), flush=True)
    (out / f"{save}.json").write_text(json.dumps(rows, indent=1), "utf-8")


def deciding(out: pathlib.Path) -> None:
    timed(out, ("19000 looks", "seed 2027", "seed 2028"), "deciding")


EXISTING = """
import json, pathlib, sys, time
from origin.bench import activity
activity.VARIED_RATES = json.loads(sys.argv[2])
import dataclasses
from origin.config import default_config
from origin.engine.clock import YEAR
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.store.db import create_save, discard, open_save
from origin.store.digest import world_digest
from origin.world.synthetic import generate
config = dataclasses.replace(default_config(), age_rates=json.loads(sys.argv[2]))
path = pathlib.Path(sys.argv[1])
discard(path)
store = create_save(path, seed=2026, cap=110_000, scheduling="event", config=config)
generate(store, living=100_000, dead=50_000)
store.close()
time.sleep(3)
store = open_save(path)
start = time.perf_counter()
items = advance(store, config, YEAR).processed
store.close()
print(json.dumps({"seconds": round(time.perf_counter() - start, 2), "items": items}))
discard(path)
"""


def vital(out: str, name: str, *, deaths: int = 0, births: int = 0, profile: bool = False) -> dict:
    """A quarter of a year at 100,000 people, with so many single deaths and births spread over
    it at random moments, each on its own. Only moving forward is timed."""
    path = pathlib.Path(out) / f"vital-{name}.save"
    discard(path)
    shutil.copyfile(base(pathlib.Path(out), 2026), path)
    store, config, end = open_save(path), default_config(), YEAR // 4
    chance = random.Random(1)
    living = [row[0] for row in store.conn.execute(
        "SELECT id FROM npc WHERE death_time IS NULL ORDER BY id")]
    adults = [row[0] for row in store.conn.execute(
        "SELECT id FROM npc WHERE death_time IS NULL AND birth_time BETWEEN ? AND ? ORDER BY id",
        (-40 * YEAR, -20 * YEAR))]
    with store.transaction():
        for npc_id in chance.sample(living, deaths):
            scheduler.schedule(store, due_time=chance.randrange(1, end), kind="death",
                               priority=scheduler.DEMOGRAPHIC, subject_id=npc_id,
                               payload={"reversible": False})
        parents = chance.sample(adults, 2 * births)
        for number in range(births):
            done = lifecycle.conceive(
                store, command_key=f"measure:{number}", gestating_id=parents[2 * number],
                other_id=parents[2 * number + 1], expected=1, due_time=chance.randrange(1, end))
            assert done.entity_ids, done
    profiler = cProfile.Profile() if profile else None
    before = store.conn.execute("SELECT COUNT(*) FROM npc").fetchone()[0]
    start = time.perf_counter()
    if profiler:
        profiler.enable()
    advance(store, config, end)
    if profiler:
        profiler.disable()
    found = {"seconds": round(time.perf_counter() - start, 2)}
    found["born"] = store.conn.execute("SELECT COUNT(*) FROM npc").fetchone()[0] - before
    found["died"] = store.conn.execute(
        "SELECT COUNT(*) FROM npc WHERE death_time > 0").fetchone()[0]
    found |= {"digest": world_digest(store), "failed_checks": check_invariants(store)}
    if profiler:
        text = io.StringIO()
        pstats.Stats(profiler, stream=text).sort_stats("tottime").print_stats(16)
        found["profile"] = text.getvalue()
    store.close()
    discard(path)
    return found


def lives(out: pathlib.Path) -> None:
    m2b_measure.mains()
    for case in ({}, {"deaths": 125}, {"deaths": 250}, {"births": 250},
                 {"deaths": 250, "births": 250}):
        digests = set()
        for engine in ("rust", "python"):
            row = alone(out, "vital", engine, "vital", **case)
            digests.add(row["digest"])
            print(case or "neither", engine, row["seconds"], "s, born", row["born"], "died",
                  row["died"], row["failed_checks"] or "SOUND", flush=True)
        print("  ", "ONE WORLD" if len(digests) == 1 else f"DIFFERENT {digests}", flush=True)


def existing(out: pathlib.Path) -> None:
    m2b_measure.mains()
    folder = out / "before-source"
    if not folder.exists():
        data = subprocess.run(["git", "archive", BEFORE, "src", "config"], cwd=ROOT, check=True,
                              capture_output=True).stdout
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            archive.extractall(folder, filter="data")
    names = ("before", "now", "now, python only")
    rows, references = collections.defaultdict(list), []
    for number in range(RUNS):
        references.append(_reference(out))
        for name in names if number % 2 == 0 else names[::-1]:
            time.sleep(PAUSE)
            os.environ["ORIGIN_ENGINE"] = "python" if name == "now, python only" else "auto"
            row = json.loads(m2a_report.python(
                folder / "src" if name == "before" else ROOT / "src", "-c", EXISTING,
                str(out / "existing.save"), json.dumps(m2b_measure.RATES_B)))
            rows[name].append(row)
            print(name, json.dumps(row), flush=True)
    references.append(_reference(out))
    m2b_measure.mains()
    print("REFERENCES", references)
    before, *others = (statistics.median(r["seconds"] for r in rows[n]) for n in names)
    print("MEDIAN before", before)
    for name, seconds in zip(names[1:], others):
        print("MEDIAN", name, seconds, f"{100 * seconds / before - 100:+.1f}%")


def profile(out: pathlib.Path) -> None:
    print(alone(out, "profile", years=1, profile=True)["profile"])


TASKS = {task.__name__: task for task in (
    bases, balance, same, killed, decade, tenth, timed, deciding, century, existing, lives, profile)}

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in TASKS:
        raise SystemExit(__doc__)
    folder_ = pathlib.Path(sys.argv[2]).resolve()
    folder_.mkdir(parents=True, exist_ok=True)
    TASKS[sys.argv[1]](folder_)
