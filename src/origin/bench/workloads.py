"""Each workload takes a fresh copy of a generated save and returns numbers."""
import dataclasses
import json
import time

from origin.bench import activity
from origin.config import Config
from origin.engine import levels, lifecycle
from origin.engine.clock import DAY, YEAR
from origin.engine.population import check_invariants, counts
from origin.engine.rng import draw, draw_int
from origin.engine.scheduler import advance
from origin.store import lineage
from origin.store.db import Store, discard, open_save, save_copy
from origin.store.events import record_event
from origin.bench.measure import database_bytes

BATCH = 5_000
FIXED_BACKGROUND = 30 * DAY
# The owner's approved test population: the rest stay in the background.
HIGH_SHARE, ACTIVE_SHARE, BURST_SHARE = 0.001, 0.008, 0.01
PARTS = 4


class Timer:
    def __enter__(self):
        self.start = time.perf_counter()
        return self

    def __exit__(self, *_):
        self.seconds = max(time.perf_counter() - self.start, 1e-9)


def _living(store: Store, limit: int) -> list[int]:
    return [row[0] for row in store.conn.execute(
        "SELECT id FROM npc WHERE death_time IS NULL ORDER BY id LIMIT ?", (limit,))]


def _batched(store: Store, items: list, action) -> float:
    """Run action per item, committing in groups; returns seconds."""
    with Timer() as timer:
        for start in range(0, len(items), BATCH):
            with store.transaction():
                for item in items[start:start + BATCH]:
                    action(item)
    return timer.seconds


def _advance_span(store: Store, config: Config, days: float) -> dict:
    with Timer() as timer:
        result = advance(store, config, store.sim_time + int(days * DAY))
    return {"items": result.processed, "seconds": timer.seconds,
            "items_per_second": result.processed / timer.seconds,
            "simulated_days": days, "seconds_per_simulated_day": timer.seconds / days,
            "seconds_per_year": timer.seconds * (YEAR / DAY) / days}


def routine(store: Store, config: Config, days: float) -> dict:
    """Everyone quiet is reviewed monthly, whatever the configuration says."""
    intervals = {**config.review_interval_seconds, "background": FIXED_BACKGROUND}
    metrics = _advance_span(
        store, dataclasses.replace(config, review_interval_seconds=intervals), days)
    metrics["extrapolated"] = int(days < 365)
    return metrics


def _seed_mix(store: Store, config: Config, part: int) -> None:
    """Raise this part's share of the living; part 1 (the second) also has the burst."""
    chosen = []
    for npc_id, level in store.conn.execute(
            "SELECT id, level FROM npc WHERE death_time IS NULL ORDER BY id").fetchall():
        if part == 1 and draw(store.seed, npc_id, "burst", part) < BURST_SHARE:
            chosen.append((npc_id, "high_impact"))
            continue
        roll = draw(store.seed, npc_id, "mix", part)
        if roll < HIGH_SHARE:
            chosen.append((npc_id, "high_impact"))
        elif roll < HIGH_SHARE + ACTIVE_SHARE and level != "high_impact":
            chosen.append((npc_id, "active"))
    _batched(store, chosen, lambda pick: levels.escalate(store, config, *pick, "bench_mix"))


def _by_level(store: Store) -> dict[str, int]:
    found = dict(store.conn.execute(
        "SELECT level, COUNT(*) FROM npc WHERE death_time IS NULL GROUP BY level"))
    return {level: found.get(level, 0) for level in levels.LEVELS}


def _average_by_level(store: Store, start: int, first: dict[str, str]) -> dict:
    """People at each level, weighted by time, replayed from the level changes."""
    current, counts_now = dict(first), dict.fromkeys(levels.LEVELS, 0)
    for level in current.values():
        counts_now[level] += 1
    totals, since = dict.fromkeys(levels.LEVELS, 0), start
    changes = store.conn.execute(
        "SELECT e.sim_time, p.npc_id, e.payload FROM event e"
        " JOIN event_participant p ON p.event_id = e.id"
        " WHERE e.kind = 'level_change' AND e.sim_time >= ? ORDER BY e.sim_time, e.id",
        (start,)).fetchall()
    for when, npc_id, payload in changes + [(store.sim_time, None, None)]:
        for level in levels.LEVELS:
            totals[level] += counts_now[level] * (when - since)
        since = when
        if npc_id is not None:
            level = json.loads(payload)["level"]
            counts_now[current[npc_id]] -= 1
            counts_now[level] += 1
            current[npc_id] = level
    return {f"average_{level}": totals[level] / (store.sim_time - start)
            for level in levels.LEVELS}


def adaptive(store: Store, config: Config, days: float) -> dict:
    """A year by configured levels, with the approved mix and one burst. All timed."""
    start, items, shares = store.sim_time, 0, {}
    first = dict(store.conn.execute("SELECT id, level FROM npc WHERE death_time IS NULL"))
    with Timer() as timer:
        for part in range(PARTS):
            _seed_mix(store, config, part)
            shares |= {f"part{part + 1}_{level}": number
                       for level, number in _by_level(store).items()}
            end = start + int(days * DAY) * (part + 1) // PARTS
            items += advance(store, config, end).processed
    shares |= _average_by_level(store, start, first)
    return {"items": items, "seconds": timer.seconds, "items_per_second": items / timer.seconds,
            "simulated_days": days, "seconds_per_simulated_day": timer.seconds / days,
            "seconds_per_year": timer.seconds * (YEAR / DAY) / days,
            "extrapolated": int(days < 365), **shares}


def surge(store: Store, config: Config, days: float) -> dict:
    """A tenth die in one catastrophe and are restored, a tenth escalate, births pile up."""
    living = counts(store).living
    tenth = _living(store, living // 10)
    cause = record_event(store, sim_time=store.sim_time, kind="disaster", payload={})
    lifecycle.mark_catastrophe(store, command_key="surge:mark", event_id=cause)
    death_seconds = _batched(store, tenth, lambda npc_id: lifecycle.record_death(
        store, command_key=f"surge:die:{npc_id}", npc_id=npc_id, reversible=True,
        cause_event_id=cause, config=config))
    restore_seconds = _batched(store, tenth, lambda npc_id: lifecycle.restore_death(
        store, command_key=f"surge:restore:{npc_id}", npc_id=npc_id, config=config))
    escalate_seconds = _batched(store, tenth, lambda npc_id: levels.escalate(
        store, config, npc_id, "high_impact", "disaster"))

    people = _living(store, living)
    pairs = list(zip(people[::2], people[1::2]))[:counts(store).free]
    conceive_seconds = _batched(store, pairs, lambda pair: lifecycle.conceive(
        store, command_key=f"surge:conceive:{pair[0]}", gestating_id=pair[0], other_id=pair[1],
        expected=1, due_time=store.sim_time + DAY * (1 + draw_int(
            store.seed, pair[0], "surge_due", 0, 29))))

    before = counts(store).living
    span = _advance_span(store, config, 30)
    return {
        "deaths": len(tenth), "deaths_per_second": len(tenth) / death_seconds,
        "restores": len(tenth), "restores_per_second": len(tenth) / restore_seconds,
        "escalations": len(tenth), "escalations_per_second": len(tenth) / escalate_seconds,
        "conceptions": len(pairs),
        "conceptions_per_second": len(pairs) / conceive_seconds if pairs else 0,
        "births": counts(store).living - before,
        "events_per_second": span["items_per_second"], "items": span["items"],
        "seconds_per_simulated_day": span["seconds_per_simulated_day"],
    }


def storage(store: Store, config: Config, days: float) -> dict:
    copy = store.path.with_name(store.path.name + ".copy")
    try:
        with Timer() as saving:
            save_copy(store, copy)
        with Timer() as opening:
            loaded = open_save(copy)
        with Timer() as checking:
            problems = check_invariants(loaded)
        loaded.close()
        return {"save_seconds": saving.seconds, "open_seconds": opening.seconds,
                "check_seconds": checking.seconds, "copy_bytes": copy.stat().st_size,
                "copy_invariant_failures": len(problems)}
    finally:
        discard(copy)


def _percentiles(samples: list[float], name: str) -> dict:
    ordered = sorted(samples)
    return {f"{name}_p50_ms": 1000 * ordered[len(ordered) // 2],
            f"{name}_p95_ms": 1000 * ordered[min(len(ordered) - 1, len(ordered) * 95 // 100)]}


def queries(store: Store, config: Config, days: float) -> dict:
    conn = store.conn
    top = conn.execute("SELECT MAX(id) FROM npc").fetchone()[0]
    sample = [1 + draw_int(store.seed, number, "query", 0, top) for number in range(1000)]

    def profile(npc_id):
        conn.execute("SELECT * FROM npc JOIN psychology p ON p.npc_id = npc.id"
                     " JOIN needs n ON n.npc_id = npc.id WHERE npc.id = ?", (npc_id,)).fetchall()
        for sql in ("SELECT trait_id FROM trait WHERE npc_id = ?",
                    "SELECT * FROM family_edge WHERE from_id = ?",
                    "SELECT * FROM family_edge WHERE to_id = ?",
                    "SELECT * FROM relationship WHERE from_id = ?",
                    "SELECT * FROM knowledge WHERE observer_id = ?"):
            conn.execute(sql, (npc_id,)).fetchall()

    def history(npc_id):
        conn.execute("SELECT e.* FROM event_participant p JOIN event e ON e.id = p.event_id"
                     " WHERE p.npc_id = ? ORDER BY e.sim_time", (npc_id,)).fetchall()

    metrics = {}
    for name, query in (("ancestors", lambda i: lineage.ancestors(store, i)),
                        ("descendants", lambda i: lineage.descendants(store, i)),
                        ("profile", profile), ("history", history)):
        samples = []
        for npc_id in sample:
            with Timer() as timer:
                query(npc_id)
            samples.append(timer.seconds)
        metrics |= _percentiles(samples, name)
    return metrics


def journal(store: Store, config: Config, days: float) -> dict:
    """The same 90 days with the seven-day journal off and on."""
    other = store.path.with_name(store.path.name + ".off")
    try:
        save_copy(store, other)
        plain = open_save(other)
        off = _advance_span(plain, dataclasses.replace(config, journal_enabled=False), 90)
        plain.close()
        on = _advance_span(store, dataclasses.replace(config, journal_enabled=True), 90)
        rows = store.conn.execute("SELECT COUNT(*) FROM recent_change").fetchone()[0]
        return {"seconds_off": off["seconds"], "seconds_on": on["seconds"], "journal_rows": rows,
                "growth_bytes": database_bytes(store.path) - database_bytes(other)}
    finally:
        discard(other)


def skip(store: Store, config: Config, days: float) -> dict:
    before = database_bytes(store.path)
    metrics = _advance_span(store, config, 10 * YEAR / DAY)
    metrics["growth_bytes"] = database_bytes(store.path) - before
    return metrics


def events(store: Store, config: Config, days: float) -> dict:
    """Timers alone on an event-driven world: every living person has their own two."""
    def fired() -> dict:
        return dict(store.conn.execute(
            "SELECT kind, SUM(occurrence - 1) FROM process GROUP BY kind"))

    def written(where: str) -> int:
        return store.conn.execute(f"SELECT COUNT(*) FROM event WHERE {where}").fetchone()[0]

    timers, placeholders, changes = (
        fired(), written("kind LIKE 'placeholder%'"), written("kind = 'level_change'"))
    earlier = activity.counters(store)
    size, processor = database_bytes(store.path), time.process_time()
    metrics = _advance_span(store, config, days)
    metrics["cpu_seconds"] = time.process_time() - processor
    metrics["growth_bytes"] = database_bytes(store.path) - size
    for kind, total in fired().items():
        metrics[f"timers_{kind}"] = total - timers[kind]
    metrics["reviews"] = metrics["items"] - sum(
        metrics[f"timers_{kind}"] for kind in timers)
    metrics |= activity.per_person(store, earlier)
    metrics["placeholder_events"] = written("kind LIKE 'placeholder%'") - placeholders
    metrics["level_changes"] = written("kind = 'level_change'") - changes
    metrics["queue_items"] = store.conn.execute("SELECT COUNT(*) FROM queue").fetchone()[0]
    return metrics



WORKLOADS = {"routine": routine, "adaptive": adaptive, "surge": surge,
             "storage": storage, "queries": queries, "journal": journal, "skip": skip,
             "events": events,
             "varied": events}  # the same on a world whose rates vary with age
