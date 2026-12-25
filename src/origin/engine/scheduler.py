"""The single event queue. Order: (due_time, priority, subject_id, id)."""
import dataclasses
import heapq
import json
from collections.abc import Callable

from origin.config import Config
from origin.engine.rng import draw, draw_int
from origin.store import journal
from origin.store.db import Store
from origin.store.policy import effective_config

DEMOGRAPHIC = 10
ESCALATION = 20
TIMER = 40
ROUTINE = 50
EXPIRY = 90
_INSERT_ROWS = 5_000  # four values each, within SQLite's limit per statement
# Queue rows are tuples: (due_time, priority, subject_id, id, kind, payload).
_COLUMNS = "due_time, priority, subject_id, id, kind, payload"


@dataclasses.dataclass(frozen=True)
class AdvanceResult:
    reached: int
    processed: int
    stopped: bool


def schedule(store: Store, *, due_time: int, priority: int, kind: str, subject_id: int,
             payload: dict | None = None) -> int:
    if due_time <= store.sim_time:
        raise ValueError("work can only be scheduled in the future")
    text = None if payload is None else json.dumps(payload, sort_keys=True)
    item_id = store.conn.execute(
        "INSERT INTO queue (due_time, priority, subject_id, kind, payload) VALUES (?, ?, ?, ?, ?)",
        (due_time, priority, subject_id, kind, text)).lastrowid
    if store.on_scheduled:
        store.on_scheduled((due_time, priority, subject_id, item_id, kind, text))
    return item_id


def schedule_many(store: Store, rows: list[tuple[int, int, str, int]]) -> None:
    """rows of (due_time, priority, kind, subject_id), without payloads."""
    if any(due <= store.sim_time for due, _, _, _ in rows):
        raise ValueError("work can only be scheduled in the future")
    for start in range(0, len(rows), _INSERT_ROWS):
        chunk = rows[start:start + _INSERT_ROWS]
        added = store.conn.execute(
            "INSERT INTO queue (due_time, priority, kind, subject_id) VALUES "
            + ", ".join(["(?, ?, ?, ?)"] * len(chunk)) + f" RETURNING {_COLUMNS}",
            [value for row in chunk for value in row]).fetchall()
        if store.on_scheduled:
            for row in added:
                store.on_scheduled(row)


def cancel(store: Store, kind: str, subject_id: int) -> None:
    removed = store.conn.execute(
        "DELETE FROM queue WHERE kind = ? AND subject_id = ? RETURNING id",
        (kind, subject_id)).fetchall()
    if store.on_cancelled:
        store.on_cancelled([row[0] for row in removed])


def advance(store: Store, config: Config, to_time: int, *,
            should_stop: Callable[[], bool] = lambda: False) -> AdvanceResult:
    """Process everything due up to to_time, one committed page at a time.

    A page ends at page_size items or page_span_seconds of simulated time, so a
    stop never overshoots far. The order of work is the queue key alone, so page
    bounds, stepping and stopping never change the result. The world is owned from the
    first page to the last, so nobody else can act between two commits.
    """
    with store.owned():
        return _advance(store, config, to_time, should_stop)


def _advance(store: Store, config: Config, to_time: int,
             should_stop: Callable[[], bool]) -> AdvanceResult:
    if to_time < store.sim_time:
        raise ValueError("time only moves forward")
    config = effective_config(store, config)
    processed = 0
    pages = 0
    while True:
        if pages and should_stop():
            return AdvanceResult(store.sim_time, processed, True)
        with store.transaction():
            if to_time < store.sim_time:
                raise ValueError("time only moves forward")
            first = store.conn.execute("SELECT min(due_time) FROM queue").fetchone()[0]
            if first is None or first > to_time:
                store.sim_time = to_time
                return AdvanceResult(to_time, processed, False)
            limit = min(to_time, first + config.page_span_seconds)
            rows = store.conn.execute(
                f"SELECT {_COLUMNS} FROM queue WHERE due_time <= ?"
                " ORDER BY due_time, priority, subject_id, id LIMIT ?",
                (limit, config.page_size)).fetchall()
            processed += _run_page(store, config, rows, limit)
            store.persist_time()
            journal.prune(store, store.sim_time, config.journal_retention_seconds)
        pages += 1


def _run_page(store: Store, config: Config, rows: list[tuple], limit: int) -> int:
    from origin.engine import routine  # it schedules work through this module

    end = rows[-1][:4] if len(rows) == config.page_size else (limit + 1,)
    heap = list(rows)  # already sorted, so already a heap
    cancelled: set[int] = set()
    shortest = min(config.review_interval_seconds.values())
    # Event worlds run one item at a time until a batched path is shown to match.
    serial = store.scheduling == "event"

    def joined(row):
        if row[:4] < end:
            heapq.heappush(heap, row)

    store.on_scheduled, store.on_cancelled = joined, cancelled.update
    done = []
    try:
        while heap and len(done) < config.page_size:  # the rest stays queued
            item = heapq.heappop(heap)
            if item[3] in cancelled:
                continue
            store.set_item_time(item[0])
            if item[4] == "routine":
                batch = [item]
                # Nothing a batch schedules can be due inside the batch's own span.
                while (not serial and heap and len(done) + len(batch) < config.page_size
                       and heap[0][4] == "routine" and heap[0][0] < item[0] + shortest):
                    following = heapq.heappop(heap)
                    if following[3] not in cancelled:
                        batch.append(following)
                routine.review_batch(store, config, batch)
            else:
                batch = [item]
                _handle(store, config, item)
            done.extend((row[3],) for row in batch)
            store.conn.executemany("DELETE FROM queue WHERE id = ?", done[-len(batch):])
    finally:
        store.on_scheduled = store.on_cancelled = None
    return len(done)


def _handle(store: Store, config: Config, item: tuple) -> None:
    from origin.engine import lifecycle, population, processes  # they schedule through here

    _, _, subject_id, item_id, kind, payload = item
    key = f"queue:{item_id}"
    if kind == "hold_expiry":
        population.expire_hold(store, subject_id)
    elif kind == "timer":
        data = json.loads(payload)
        processes.fire(store, config, subject_id, data["process"], data["generation"], item[0])
    elif kind == "death":
        lifecycle.record_death(store, command_key=key, npc_id=subject_id,
                               reversible=json.loads(payload)["reversible"], config=config)
    elif kind == "delivery":
        expected = store.conn.execute(
            "SELECT expected FROM pregnancy WHERE id = ? AND status = 'active'",
            (subject_id,)).fetchone()
        if expected:
            lifecycle.deliver(store, command_key=key, pregnancy_id=subject_id, config=config,
                              children=[_child(store.seed, subject_id, index)
                                        for index in range(expected[0])])
    else:
        raise ValueError(f"unknown queue kind: {kind}")


def _child(seed: int, pregnancy_id: int, index: int):
    """PROTOTYPE: sex and three different traits out of 72."""
    sex = "f" if draw(seed, pregnancy_id, "child_sex", index) < 0.5 else "m"
    traits: list[int] = []
    attempt = 0
    while len(traits) < 3:
        trait = 1 + draw_int(seed, pregnancy_id, f"child_trait:{index}", attempt, 72)
        attempt += 1
        if trait not in traits:
            traits.append(trait)
    from origin.engine.lifecycle import NewChild

    return NewChild(sex, tuple(traits))
