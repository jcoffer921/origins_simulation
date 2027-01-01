"""The single event queue. Order: (due_time, priority, subject_id, id)."""
import dataclasses
import gc
import heapq
import json
from collections.abc import Callable

from origin.config import Config
from origin.engine import changed, social, theft, versions
from origin.engine.page import TIMER, Page, last_id, set_last_id
from origin.engine.rng import draw, draw_int
from origin.store import journal
from origin.store.db import Store
from origin.store.policy import effective_config

DEMOGRAPHIC = 10
ESCALATION = 20
CIRCUMSTANCE = 30  # rates change before the timers (40) of the same second run
ROUTINE = 50
EXPIRY = 90
_INSERT_ROWS = 5_000  # four values each, within SQLite's limit per statement
# Queue rows are tuples: (due_time, priority, subject_id, id, kind, payload).
_COLUMNS = "due_time, priority, subject_id, id, kind, payload"
# In an event-driven world each person's timers join them, from their own table:
# (next_due, priority, npc_id, place, "timer", kind, occurrence, mean).
_DUE_TIMERS = (f"SELECT next_due, {TIMER}, npc_id, place, 'timer', kind, occurrence, mean"
               " FROM process WHERE next_due <= ? ORDER BY next_due, npc_id, place LIMIT ?")
_FIRST_QUEUED = "SELECT min(due_time) FROM queue"
_FIRST = {False: _FIRST_QUEUED,
          True: _FIRST_QUEUED + " UNION ALL"
                " SELECT min(next_due) FROM process WHERE next_due IS NOT NULL"}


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
    if store.page:
        return store.page.queue(due_time, priority, subject_id, kind, text)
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


def next_place(store: Store) -> int:
    """A place in the order of queued work, from the same numbers as queue IDs."""
    place = last_id(store, "queue") + 1
    set_last_id(store, "queue", place)
    return place


def cancel(store: Store, kind: str, subject_id: int) -> None:
    if store.page:
        store.page.cancel(kind, subject_id)
        return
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
    versions.start()
    with store.owned():
        store.desk = store.social = None
        try:
            return _advance(store, config, to_time, should_stop)
        finally:
            store.desk = store.social = None


def _advance(store: Store, config: Config, to_time: int,
             should_stop: Callable[[], bool]) -> AdvanceResult:
    if to_time < store.sim_time:
        raise ValueError("time only moves forward")
    config = effective_config(store, config)
    timed = store.scheduling == "event"
    people_act = social.active(store)
    processed = 0
    pages = 0
    while True:
        if pages and should_stop():
            return AdvanceResult(store.sim_time, processed, True)
        with store.transaction():
            if to_time < store.sim_time:
                raise ValueError("time only moves forward")
            first = min((row[0] for row in store.conn.execute(_FIRST[timed])
                         if row[0] is not None), default=None)
            if first is None or first > to_time:
                since, store.sim_time, store.free = store.sim_time, to_time, []
                if people_act:
                    _between_people(store, config, since)
                return AdvanceResult(to_time, processed, False)
            limit = min(to_time, first + config.page_span_seconds)
            rows = store.conn.execute(
                f"SELECT {_COLUMNS} FROM queue WHERE due_time <= ?"
                " ORDER BY due_time, priority, subject_id, id LIMIT ?",
                (limit, config.page_size)).fetchall()
            if timed:
                rows = sorted(rows + store.conn.execute(
                    _DUE_TIMERS, (limit, config.page_size)).fetchall())[:config.page_size]
            since, store.free = store.sim_time, []
            processed += (_run_event_page if timed else _run_page)(store, config, rows, limit)
            if people_act:
                _between_people(store, config, since)
            store.persist_time()
            journal.prune(store, store.sim_time, config.journal_retention_seconds)
        pages += 1


def _between_people(store: Store, config: Config, since: int) -> None:
    """The free moments of the page just run and the meetings that came due (social.py), saved
    together with it or not at all."""
    looking = gc.isenabled()
    gc.disable()  # it leaves nothing that needs it, and looking takes longer the more people there are
    try:
        if store.social is None or store.social.grown_up_by(store.sim_time):
            store.social = social.Social(store, config, since)
        store.social.step(store.free, since, store.sim_time)
        theft.step(store, config, since, store.sim_time)
    finally:
        if looking:
            gc.enable()


def _run_page(store: Store, config: Config, rows: list[tuple], limit: int) -> int:
    """Quarterly worlds, exactly as before M1: reviews in batches, written as they happen."""
    from origin.engine import routine  # it schedules work through this module

    end = rows[-1][:4] if len(rows) == config.page_size else (limit + 1,)
    heap = list(rows)  # already sorted, so already a heap
    cancelled: set[int] = set()
    shortest = min(config.review_interval_seconds.values())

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
                while (heap and len(done) + len(batch) < config.page_size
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


def _run_event_page(store: Store, config: Config, rows: list[tuple], limit: int) -> int:
    """One item at a time, in queue order, through page memory (page.py)."""
    from origin.engine import (  # they schedule through this module
        beliefs, hiring, processes, routine, rust_page)

    if versions.chosen() == "rust" and rust_page.possible(config):
        return rust_page.run(store, config, rows, limit)
    end = rows[-1][:4] if len(rows) == config.page_size else (limit + 1,)
    store.page = page = Page(store, rows, end)
    # A page makes many objects and no cycles, so looking for cycles meanwhile is only a cost.
    collecting = gc.isenabled()
    gc.disable()
    heap, gone, done = page.heap, page.gone, 0
    try:
        hiring.begin_page(store, config, rows)
        while heap and done < config.page_size:  # the rest stays queued
            item = heapq.heappop(heap)
            if item[3] in gone:
                continue
            store.set_item_time(item[0])
            kind = item[4]
            done += 1
            if kind == "timer":
                processes.fire(store, config, item)
                continue
            page.finish(item)
            if kind == "routine":
                routine.review_level(store, config, item)
            elif kind in hiring.KINDS:
                hiring.handle(store, config, item)
            elif kind == processes.AGE_RATE:
                processes.age_rate(store, config, item[2])
            elif kind == beliefs.FORM:
                beliefs.form(store, item[2])
            else:
                with page.outside(kind, item[2]):
                    _handle(store, config, item)
        page.write()
    finally:
        store.page = store.on_scheduled = store.on_cancelled = None
        if collecting:
            gc.enable()
    return done


def _handle(store: Store, config: Config, item: tuple) -> None:
    from origin.engine import lifecycle, population  # they schedule through here

    _, _, subject_id, item_id, kind, payload = item
    key = f"queue:{item_id}"
    if kind == "hold_expiry":
        population.expire_hold(store, subject_id)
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
            changed.tell(store, changed.NOTHING)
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
