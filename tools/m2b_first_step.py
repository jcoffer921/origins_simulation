"""The first step of M2B, measured on the real system.

Usage: py -3.14 tools/m2b_first_step.py TASK OUT_DIR

bases     Starting worlds of 100,000 people with working lives, three seeds. Run it first.
balance   Do people leaving, looking, being hired and giving up balance? Years one and two at
          three seeds, at exactly the approved rates, at the cautious load, and without anybody
          finishing school. Side by side; not for timing. Look at it before timing anything.
same      One world at every page limit, stepped, and simple against fast. Side by side.
killed    The running program is killed five times at 100,000 people and resumed.
decade    Ten years with each year's load at 2,000, 10,000 and 100,000 people. Not for timing.
timed     Three rounds of one run each, one at a time: 11,000, 19,000 and 30,000 looks a year,
          eight vacancies weighed, the cautious load, and the same world without hiring. An M1
          reference runs before every round and after the last.
deciding  The same rounds with the deciding case alone: a short session, when the computer does
          not stay steady for a long one.
century   2,000 people for a century with each year's load, between two M1 references.
existing  Three runs each of a world without working lives: the revision before this step and
          this code, alternating.
profile   Where a year goes. Not a timing.

timed, deciding, century and existing need mains power and a computer left alone. A session counts
only if every M1 reference in it is valid, so also the ones before and after the runs.
"""
import collections
import concurrent.futures
import cProfile
import dataclasses
import hashlib
import io
import json
import pathlib
import pstats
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
from origin.engine.clock import DAY, YEAR  # noqa: E402
from origin.engine.population import check_invariants  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.store.db import create_save, discard, open_save  # noqa: E402
from origin.store.digest import world_digest  # noqa: E402
from origin.world.synthetic import generate  # noqa: E402

PAUSE = 30  # seconds before each timed run, so that heat from the last one has gone
BEFORE = "aa5afa4"  # the last revision before this step's engine work
SIZE, SEEDS, RUNS, LOOKS = 100_000, (2026, 2027, 2028), 3, 19_000
CASES = {
    "19000 looks": {}, "11000 looks": {"looks": 11_000}, "30000 looks": {"looks": 30_000},
    "19000 looks, eight weighed": {"weighed": 8},
    "19000 looks, cautious load": {"departures": 6_000}, "no hiring": {"hiring": False}}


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
        weighed: int = 4, departures: int = 3_600, entries: bool = True, hiring: bool = True,
        years: int = 2, step: int = YEAR, profile: bool = False, end: int | None = None,
        **config) -> dict:
    """One copy of a base moved forward, with the load of each year added before it. Only the
    engine's own work is timed: moving forward, and closing the save after the last year."""
    path = pathlib.Path(out) / f"run-{name.replace(' ', '-').replace(',', '')}.save"
    discard(path)
    shutil.copyfile(base(pathlib.Path(out), seed, size), path)
    store, rules = open_save(path), default_config().work
    changes = {"look": jobs.scaled_looks(rules, looks / LOOKS), "vacancies_weighed": weighed}
    with store.transaction():
        jobs.change_rules(store, **changes)
        if not hiring:  # the same people and timers, with nobody able to work
            store.conn.execute("DELETE FROM queue WHERE kind IN ('seek', 'vacancy_close')")
            store.conn.execute("DELETE FROM worker")
    rules, found = rules | changes, {"case": name, "years": []}
    settings = dataclasses.replace(default_config(), **config)
    for year in range(years):
        size_before, before = path.stat().st_size, jobs.standing(store)
        causes, entered = {}, 0
        if hiring:
            causes = dict(jobs.schedule_departures(store, rules, round(departures * size / SIZE)))
            entered = jobs.schedule_entries(store, rules) if entries else 0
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
            "departures": causes, "finished_education": entered, "before": before, "after": after,
            "tally": tally})
        if profiler:
            text = io.StringIO()
            pstats.Stats(profiler, stream=text).sort_stats("tottime").print_stats(28)
            found["profile"] = text.getvalue()
    found["peak_memory_mb"] = round(measure.peak_memory_bytes() / 1e6)
    discard(path)
    return found


def alone(out: pathlib.Path, name: str, **options) -> dict:
    """In a process of its own, so memory and caches are never shared between runs."""
    code = ("import json, sys; sys.path[:0] = json.loads(sys.argv[1]); import m2b_first_step as m;"
            " print(json.dumps(m.run(sys.argv[2], sys.argv[3], **json.loads(sys.argv[4]))))")
    done = subprocess.run([sys.executable, "-c", code, json.dumps(sys.path[:2]), str(out), name,
                           json.dumps(options)], capture_output=True, text=True)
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
            "left_a_job": sum(year["departures"].values()),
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
        # 3,294 is 8.6% of 38,300: lost with a gap, left, or retired before 65.
        "exactly the approved rates": month | {"departures": 3_294},
        "cautious load": month | {"departures": 6_000},
        "nobody finishes school": month | {"entries": False},
        "11000 looks": month | {"looks": 11_000}, "30000 looks": month | {"looks": 30_000},
        "eight weighed": month | {"weighed": 8}})
    for name, row in found.items():
        for number, year in enumerate(row["years"], 1):
            print(name, "| year", number, json.dumps(_flow(year)), flush=True)
        if row["failed_checks"]:
            print("  UNSOUND", row["failed_checks"])


def same(out: pathlib.Path) -> None:
    large = {f"limit {limit}": {"page_size": limit} for limit in (5_000, 20_000, 50_000, 100_000)}
    small = {"small fast": {}, "small simple": {"hiring_reference": True},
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
                 "departures": sum(year["departures"].values()),
                 "finished_education": year["finished_education"],
                 "neither": year["after"]["neither"], "seekers_percent_now":
                 year["after"]["seekers_percent"]} | {key: value for key, value in _flow(
                     year).items() if key in (
                         "direct_percent", "hired_from_no_job", "gave_up", "seekers_after",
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
advance(store, dataclasses.replace(default_config(), page_size=5000), YEAR,
        should_stop=lambda: print(store.sim_time, flush=True))
store.close()
"""


def killed(out: pathlib.Path) -> None:
    """Killed without warning at different moments, inside a page and not only between two."""
    path = out / "killed.save"
    discard(path)
    shutil.copyfile(base(out, 2026), path)
    store, rules = open_save(path), default_config().work
    jobs.schedule_departures(store, rules, 3_600)
    jobs.schedule_entries(store, rules)
    store.close()
    control = out / "control.save"
    shutil.copyfile(path, control)
    reached = []
    for number in range(6):
        process = subprocess.Popen([sys.executable, "-c", KILLED, json.dumps(sys.path[:2]),
                                    str(path)], stdout=subprocess.PIPE, text=True)
        if number < 5:
            for _ in range(8 + 3 * number):
                line = process.stdout.readline()
            time.sleep(0.031 * (number + 1))
            process.kill()
            reached.append(round(int(line) / DAY))
        process.communicate()
    if process.returncode:
        raise SystemExit("the last run failed")
    digests = []
    for save in (path, control):
        store = open_save(save)
        if save == control:
            advance(store, default_config(), YEAR)
        digests.append((world_digest(store), check_invariants(store)))
        store.close()
        discard(save)
    print("killed after day", reached, "and resumed:",
          "ONE SOUND WORLD" if digests[0] == digests[1] and not digests[0][1] else
          f"DIFFERENT OR UNSOUND {digests}")


def speed() -> float:
    """Seconds for one fixed calculation. It shows a computer that slowed down on the way; no
    timing is ever rescaled by it."""
    start = time.perf_counter()
    for _ in range(700_000):
        hashlib.blake2b(b"speed", digest_size=8).digest()
    return round(time.perf_counter() - start, 2)


def comparable(references: list[float]) -> str:
    low, high = m2b_measure.REFERENCE_WINDOW
    good = all(low <= seconds <= high for seconds in references)
    return f"REFERENCES {references} " + ("COMPARABLE" if good else "NOT COMPARABLE")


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
    print("CENTURY", round(sum(year["seconds"] for year in row["years"]), 1), "s; slowest year",
          max(year["seconds"] for year in row["years"]), "s;", comparable(references), flush=True)


def timed(out: pathlib.Path, cases: tuple = tuple(CASES), save: str = "timed") -> None:
    """An M1 reference before every round and after the last, since a computer can change within
    a session."""
    m2b_measure.mains()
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
    print(comparable(references), flush=True)
    for name in cases:
        medians = [statistics.median(r["years"][y]["seconds"] for r in rows[name])
                   for y in (0, 1)]
        print("MEDIAN", name, medians, "deciding", max(medians), flush=True)
    (out / f"{save}.json").write_text(json.dumps(rows, indent=1), "utf-8")


def deciding(out: pathlib.Path) -> None:
    timed(out, ("19000 looks",), "deciding")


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


def existing(out: pathlib.Path) -> None:
    m2b_measure.mains()
    folder = out / "before-source"
    if not folder.exists():
        data = subprocess.run(["git", "archive", BEFORE, "src", "config"], cwd=ROOT, check=True,
                              capture_output=True).stdout
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            archive.extractall(folder, filter="data")
    rows = collections.defaultdict(list)
    for number in range(RUNS):
        for name in (("before", "now") if number % 2 == 0 else ("now", "before")):
            time.sleep(PAUSE)
            row = json.loads(m2a_report.python(
                folder / "src" if name == "before" else ROOT / "src", "-c", EXISTING,
                str(out / f"existing-{name}.save"), json.dumps(m2b_measure.RATES_B)))
            rows[name].append(row)
            print(name, json.dumps(row), flush=True)
    m2b_measure.mains()
    before, now = (statistics.median(r["seconds"] for r in rows[n]) for n in ("before", "now"))
    print("MEDIAN before", before, "now", now, f"{100 * now / before - 100:+.1f}%")


def profile(out: pathlib.Path) -> None:
    print(alone(out, "profile", years=1, profile=True)["profile"])


TASKS = {task.__name__: task for task in (
    bases, balance, same, killed, decade, timed, deciding, century, existing, profile)}

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in TASKS:
        raise SystemExit(__doc__)
    folder_ = pathlib.Path(sys.argv[2]).resolve()
    folder_.mkdir(parents=True, exist_ok=True)
    TASKS[sys.argv[1]](folder_)
