"""Measurements for the M1 completion report. Run the parts in this order:

    py -3.14 tools/m1_report.py OUT_DIR timed     # alone: these are timings
    py -3.14 tools/m1_report.py OUT_DIR logged    # timer distributions; may share the machine
"""
import dataclasses
import json
import pathlib
import statistics
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from origin.bench import measure  # noqa: E402
from origin.config import default_config  # noqa: E402
from origin.engine import calendar  # noqa: E402
from origin.engine.clock import DAY  # noqa: E402
from origin.engine.commands import Saves  # noqa: E402
from origin.engine.population import check_invariants  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.store.db import open_save  # noqa: E402
from origin.store.digest import world_digest  # noqa: E402

SEED = 2026


def by_decade(path, config) -> tuple[float, list[int], str]:
    """A century a decade at a time: seconds, save size after each decade and the digest."""
    store = open_save(path)
    try:
        sizes, total = [], 0.0
        for decade in range(1, 11):
            total += timed(lambda: advance(store, config, calendar.add_years(0, 10 * decade)))
            store.conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            sizes.append(measure.database_bytes(path))
        return total, sizes, world_digest(store)
    finally:
        store.close()


def timed(action) -> float:
    start = time.perf_counter()
    action()
    return time.perf_counter() - start


def run_to(saves: Saves, name: str, years) -> tuple[float, str]:
    """Advance to each year in turn; total seconds and the final digest."""
    store = open_save(saves.path(name))
    try:
        total = sum(timed(lambda: advance(store, default_config(), calendar.add_years(0, year)))
                    for year in years)
        assert check_invariants(store) == [], check_invariants(store)
        return total, world_digest(store)
    finally:
        store.close()


def counters(path) -> list[tuple]:
    store = open_save(path)
    try:
        return store.conn.execute(
            "SELECT npc_id, kind, occurrence, next_due FROM process ORDER BY 1, 2").fetchall()
    finally:
        store.close()


def timers(path) -> dict:
    store = open_save(path)
    try:
        people = store.conn.execute("SELECT COUNT(*) FROM npc").fetchone()[0]
        result = {}
        for kind, mean in (("initiative", default_config().initiative_mean_seconds),
                           ("chance", default_config().chance_mean_seconds)):
            counts, gaps, last = {}, [], {}
            for npc_id, when in store.conn.execute(
                    "SELECT p.npc_id, e.sim_time FROM event e JOIN event_participant p"
                    " ON p.event_id = e.id WHERE e.kind = ? ORDER BY e.id",
                    (f"placeholder_{kind}",)):
                counts[npc_id] = counts.get(npc_id, 0) + 1
                gaps.append((when - last.get(npc_id, 0)) / DAY)
                last[npc_id] = when
            cuts = statistics.quantiles(gaps, n=10)
            result[kind] = {
                "occurrences": len(gaps),
                "expected": round(people * calendar.add_years(0, 100) / mean),
                "per_person_min_median_max": [min(counts.values()),
                                              statistics.median(counts.values()),
                                              max(counts.values())],
                "people_with_none": people - len(counts),
                "gap_days_p10_p50_p90": [round(cuts[0], 1), round(cuts[4], 1),
                                         round(cuts[8], 1)],
                "gap_days_mean": round(statistics.fmean(gaps), 1),
                "configured_mean_days": mean / DAY}
        result["level_changes"] = store.conn.execute(
            "SELECT COUNT(*) FROM event WHERE kind = 'level_change'").fetchone()[0]
        return result
    finally:
        store.close()


def timed_part(out: pathlib.Path) -> dict:
    saves = Saves(out)
    report = {"environment": measure.environment("NVMe SSD")}
    generation, year = [], []
    for number in range(3):
        generation.append(timed(lambda: saves.new_world(f"year{number}", seed=SEED)))
        year.append(run_to(saves, f"year{number}", [1])[0])
    report["generation_seconds"] = generation
    report["one_year_seconds"] = year

    saves.new_world("skip", seed=SEED)
    start_bytes = measure.database_bytes(saves.path("skip"))
    seconds, skipped = run_to(saves, "skip", [100])
    report["century_one_skip_seconds"] = seconds
    report["start_bytes"] = start_bytes
    report["century_end_bytes"] = measure.database_bytes(saves.path("skip"))

    saves.new_world("decades", seed=SEED)
    total, sizes, stepped = by_decade(saves.path("decades"), default_config())
    report["century_by_decade_seconds"] = total
    report["bytes_after_each_decade"] = sizes

    saves.new_world("commands", seed=SEED)

    def by_commands():
        for number in range(100):
            saves.advance("commands", f"y{number}", number, months=12)

    report["century_by_yearly_commands_seconds"] = timed(by_commands)
    store = open_save(saves.path("commands"))
    try:
        commanded = world_digest(store)
    finally:
        store.close()
    report["replay"] = {"skip_equals_decades": skipped == stepped,
                        "skip_equals_yearly_commands": skipped == commanded}
    report["peak_memory_bytes"] = measure.peak_memory_bytes()
    return report


def logged_part(out: pathlib.Path) -> dict:
    """The same century with the diagnostic log on: the gaps between firings come from it."""
    saves, report = Saves(out), {}
    saves.new_world("logged", seed=SEED)
    seconds, sizes, _ = by_decade(
        saves.path("logged"), dataclasses.replace(default_config(), timer_event_log=True))
    report["logged_century_seconds"] = seconds
    report["logged_bytes_after_each_decade"] = sizes
    report["timers"] = timers(saves.path("logged"))
    report["counters_match_log"] = counters(saves.path("skip")) == counters(saves.path("logged"))
    return report


if __name__ == "__main__":
    part = {"timed": timed_part, "logged": logged_part}[sys.argv[2]]
    print(json.dumps(part(pathlib.Path(sys.argv[1])), indent=2))
