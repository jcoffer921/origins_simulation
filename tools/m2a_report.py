"""M2A against M1, from the repository alone.

Usage: py -3.14 tools/m2a_report.py same|timed|activity OUT_DIR

same      M1's own code (exported from its accepted commit) and this code run the same
          worlds: 2,000 people for a century and 100,000 for a year. Every person, event,
          queue item and timer must match, IDs included. Then page lengths, steps and rates
          that vary with age must each give one world. Runs side by side; not for timing.
timed     Three runs of each, alternating, one at a time, with the machine's condition.
          Leave the computer alone meanwhile.
activity  From the diagnostic log: firings, waits and long silences at different ages.
"""
import concurrent.futures
import ctypes
import dataclasses
import io
import json
import os
import pathlib
import statistics
import subprocess
import sys
import tarfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from origin.bench import activity  # noqa: E402
from origin.bench.report import judge  # noqa: E402
from origin.config import default_config  # noqa: E402
from origin.engine.clock import DAY, YEAR  # noqa: E402
from origin.engine.population import check_invariants  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.store.digest import world_digest  # noqa: E402

M1 = "31105ebb1104338eba12a54264bdc46cc22c63b8"  # accepted by the owner on 2026-12-25
SEED, CENTURY = 2026, 100 * YEAR
# Runs under either revision: only calls that both have.
PLAY = """
import importlib.util, json, pathlib, sys
from origin.config import default_config
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.store.db import create_save, open_save
path, size, seconds, outcome = pathlib.Path(sys.argv[1]), *map(int, sys.argv[2:4]), sys.argv[4]
if size == 2000:
    from origin.world.region import create_world
    create_world(path, seed=2026)
    store = open_save(path)
else:
    from origin.world.synthetic import generate
    store = create_save(path, seed=2026, cap=round(1.1 * size), scheduling="event")
    generate(store, living=size, dead=size // 2)
spec = importlib.util.spec_from_file_location("outcome", outcome)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
start = module.outcome(store.conn)
items = advance(store, default_config(), seconds).processed
print(json.dumps({"items": items, "start": start, "end": module.outcome(store.conn),
                  "failed_checks": check_invariants(store)}))
store.close()
"""


def exported(out: pathlib.Path) -> pathlib.Path:
    """M1's source, straight from its commit."""
    folder = out / "m1-source"
    if not folder.exists():
        data = subprocess.run(["git", "archive", M1, "src", "config"], cwd=ROOT, check=True,
                              capture_output=True).stdout
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            archive.extractall(folder, filter="data")
    return folder / "src"


def python(source: pathlib.Path, *arguments: str) -> str:
    done = subprocess.run([sys.executable, *arguments], text=True, capture_output=True,
                          env=os.environ | {"PYTHONPATH": str(source)})
    if done.returncode:
        raise SystemExit(done.stderr)
    return done.stdout


def world(path: pathlib.Path, config=None):
    from origin.store.db import open_save
    from origin.world.region import create_world

    create_world(path, seed=SEED, config=config)
    return open_save(path)


def one_way(job: tuple) -> tuple:
    """A century with varied rates, driven one particular way."""
    folder, name, change, step = job
    config = dataclasses.replace(activity.varied(default_config()), **change)
    store = world(pathlib.Path(folder) / f"varied-{name}.save", config)
    try:
        while store.sim_time < CENTURY:
            advance(store, config, min(CENTURY, store.sim_time + step))
        return name, world_digest(store), check_invariants(store)
    finally:
        store.close()


def same(out: pathlib.Path) -> bool:
    sources = {"m1": exported(out), "m2a": ROOT / "src"}
    found_in = str(ROOT / "src/origin/bench/outcome.py")
    ways = [("one skip", {}, CENTURY), ("pages of 7 days", {"page_span_seconds": 7 * DAY}, CENTURY),
            ("pages of 90 days", {"page_span_seconds": 90 * DAY}, CENTURY),
            ("pages of 100 items", {"page_size": 100}, CENTURY), ("decades", {}, 10 * YEAR),
            ("steps of 31 days", {}, 31 * DAY + 7)]
    with concurrent.futures.ThreadPoolExecutor(3) as threads, \
            concurrent.futures.ProcessPoolExecutor(3) as processes:
        runs = {(size, name): threads.submit(
            python, source, "-c", PLAY, str(out / f"same-{size}-{name}.save"), str(size),
            str(seconds), found_in)
            for size, seconds in ((100_000, YEAR), (2_000, CENTURY))
            for name, source in sources.items()}
        driven = list(processes.map(one_way, [(str(out), *way) for way in ways]))
        results = {key: json.loads(run.result()) for key, run in runs.items()}
    report = {f"{size} people": {
        "same_start": results[size, "m1"]["start"] == results[size, "m2a"]["start"],
        "same_end": results[size, "m1"]["end"] == results[size, "m2a"]["end"],
        "different_parts": [part for part, value in results[size, "m1"]["end"].items()
                            if results[size, "m2a"]["end"][part] != value],
        "items": [results[size, name]["items"] for name in sources],
        "failed_checks": [results[size, name]["failed_checks"] for name in sources]}
        for size in (2_000, 100_000)}
    report["varied rates, one world however driven"] = {
        "ways": [name for name, _, _ in driven], "same": len({d for _, d, _ in driven}) == 1,
        "failed_checks": [failed for _, _, failed in driven if failed]}
    print(json.dumps(report, indent=2))
    return all(part.get("same_end", part.get("same")) and part.get("same_start", True)
               and not any(part["failed_checks"]) for part in report.values())


def power() -> dict:
    if os.name != "nt":
        return {}

    class Status(ctypes.Structure):
        _fields_ = [("ac", ctypes.c_ubyte), ("flag", ctypes.c_ubyte), ("percent", ctypes.c_ubyte),
                    ("saver", ctypes.c_ubyte), ("left", ctypes.c_ulong), ("full", ctypes.c_ulong)]

    status = Status()
    ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(status))
    return {"on_mains": status.ac == 1, "battery_percent": status.percent,
            "battery_saver": bool(status.saver)}


def timed(out: pathlib.Path) -> bool:
    sources = {"m1": exported(out), "m2a": ROOT / "src"}
    jobs = [("m1", "events"), ("m2a", "events")] * 3 + [("m2a", "varied")]
    seconds: dict[tuple, list[float]] = {}
    print(json.dumps(power()))
    for name, workload in jobs:
        folder = out / f"timed-{name}"
        python(sources[name], "-m", "origin.bench", "--size", "100000", "--workload", workload,
               "--out", str(folder), "--disk", "NVMe", "--settle", "3")
        newest = max(folder.glob(f"result-*-{workload}-*.json"), key=lambda p: p.stat().st_mtime)
        data = json.loads(newest.read_text("utf-8"))
        if data["invariant_failures"]:
            raise SystemExit(f"{name}: {data['invariant_failures']}")
        seconds.setdefault((name, workload), []).append(data["metrics"]["seconds"])
        shown = {key: round(value, 2) for key, value in data["metrics"].items() if key in (
            "seconds", "cpu_seconds", "items") or "timers_" in key or "_per_person" in key
            or "_nobody_yet" in key}
        shown["background_percent"] = round(
            data["processor"].get("background_during_percent", -1), 1)
        print(name, workload, json.dumps(shown), flush=True)
    found = judge(seconds["m1", "events"], seconds["m2a", "events"])
    print(json.dumps(found | {"varied": statistics.median(seconds["m2a", "varied"])}, indent=2))
    return True


def _active(job: tuple) -> tuple[str, dict]:
    folder, name = job
    config = dataclasses.replace(default_config(), timer_event_log=True)
    config = activity.varied(config) if name == "varied" else config
    store = world(pathlib.Path(folder) / f"active-{name}.save", config)
    try:
        advance(store, config, CENTURY)
        return name, activity.by_age(store, 0)
    finally:
        store.close()


def active(out: pathlib.Path) -> bool:
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        for name, found in pool.map(_active, [(str(out), "fixed"), (str(out), "varied")]):
            print(f"## {name} rates, 2,000 people, a century")
            for kind, bands in found.items():
                for band, row in bands.items():
                    print(kind, band, json.dumps(row))
    return True


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("same", "timed", "activity"):
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[2]).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    if any(folder.glob("*.save")):
        raise SystemExit("OUT_DIR holds saves from an earlier run: use another folder")
    raise SystemExit(not {"same": same, "timed": timed, "activity": active}[sys.argv[1]](folder))
