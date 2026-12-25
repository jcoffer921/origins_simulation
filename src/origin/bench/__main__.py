"""python -m origin.bench --size N --workload NAME --out DIR | report --in DIR"""
import argparse
import cProfile
import json
import pathlib
import pstats
import shutil
import sys

from origin.bench import measure, report
from origin.bench.workloads import FIXED_BACKGROUND, WORKLOADS, Timer
from origin.config import Config, load_config
from origin.engine.clock import DAY
from origin.engine.population import check_invariants
from origin.store.db import SCHEMA_VERSION, create_save, open_save, save_version, upgrade
from origin.world.synthetic import generate

SEED = 2026
LARGE = 1_000_000
LARGE_FREE_BYTES = 20 * 1024**3


def _interval(config: Config, workload: str) -> int:
    """How widely a base save spreads first reviews: fixed and adaptive runs differ."""
    if workload == "routine":
        return FIXED_BACKGROUND
    return config.review_interval_seconds["background"]


def _base(out: pathlib.Path, size: int, interval: int) -> pathlib.Path:
    return out / f"base-{size}-{interval // DAY}d.save"


def _remove(path: pathlib.Path) -> None:
    for suffix in ("", "-wal", "-shm"):
        path.with_name(path.name + suffix).unlink(missing_ok=True)


def _generate(out: pathlib.Path, size: int, interval: int) -> dict:
    path = _base(out, size, interval)
    partial = out / f"partial-{size}.save"
    _remove(path)
    _remove(partial)
    store = create_save(partial, seed=SEED, cap=round(1.1 * size))
    try:
        with Timer() as timer:
            summary = generate(store, living=size, dead=size // 2, review_interval=interval)
    finally:
        store.close()
    partial.replace(path)  # only a finished save ever carries the base name
    bytes_total = measure.database_bytes(path)
    return {"seconds": timer.seconds, "database_bytes": bytes_total,
            "bytes_per_person": bytes_total / (size + size // 2),
            "rows": sum(summary.rows.values())}


def _top_functions(profiler: cProfile.Profile, limit: int = 25) -> list[str]:
    """File names only: full paths would identify the machine's owner."""
    stats = pstats.Stats(profiler).stats
    ranked = sorted(stats.items(), key=lambda item: item[1][3], reverse=True)[:limit]
    return [f"{cumulative:9.3f}s {calls:>10} {pathlib.Path(file).name}:{line} {name}"
            for (file, line, name), (_, calls, _, cumulative, _) in ranked]


def run(size: int, workload: str, out: pathlib.Path, *, profile: bool = False,
        days: float = 365.25, disk: str = "unknown") -> dict:
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    if size >= LARGE and shutil.disk_usage(out).free < LARGE_FREE_BYTES:
        raise SystemExit("need 20 GB of free disk for this size")
    profiler = cProfile.Profile() if profile else None
    config = load_config()
    interval = _interval(config, workload)
    base = _base(out, size, interval)
    if workload == "generate":
        if profiler:
            profiler.enable()
        metrics = _generate(out, size, interval)
        path = base
        work = None
    else:
        if not base.exists():
            _generate(out, size, interval)
        work = path = out / f"work-{size}-{workload}.save"
        _remove(work)
        shutil.copyfile(base, work)
        if save_version(work) < SCHEMA_VERSION:  # a base save from an older version
            upgraded = out / f"upgraded-{size}-{workload}.save"
            _remove(upgraded)
            upgrade(work, upgraded)
            _remove(work)
            upgraded.replace(work)
    store = open_save(path)
    try:
        if work:
            if profiler:
                profiler.enable()
            metrics = WORKLOADS[workload](store, config, days)
        if profiler:
            profiler.disable()
        problems = check_invariants(store)
    finally:
        store.close()
    metrics["peak_memory_bytes"] = measure.peak_memory_bytes()
    if work:
        _remove(work)
    result = {"size": size, "workload": workload, "metrics": metrics,
              "invariant_failures": problems, "environment": measure.environment(disk),
              "profile": _top_functions(profiler) if profiler else []}
    number = 1
    while (target := out / f"result-{size}-{workload}-{number}.json").exists():
        number += 1
    target.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(prog="origin.bench")
    if argv[:1] == ["report"]:
        parser.add_argument("--in", dest="source", required=True, type=pathlib.Path)
        print(report.render(parser.parse_args(argv[1:]).source))
        return
    parser.add_argument("--size", type=int, required=True)
    parser.add_argument("--workload", required=True, choices=["generate", *WORKLOADS])
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--profile", action="store_true")
    parser.add_argument("--days", type=float, default=365.25)
    parser.add_argument("--disk", default="unknown")
    args = parser.parse_args(argv)
    result = run(args.size, args.workload, args.out, profile=args.profile, days=args.days,
                 disk=args.disk)
    print(args.workload, args.size, json.dumps(
        {key: round(value, 3) for key, value in result["metrics"].items()}),
        "FAILURES" if result["invariant_failures"] else "")


if __name__ == "__main__":
    main(sys.argv[1:])
