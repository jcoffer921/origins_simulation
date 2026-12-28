"""One page of an event-driven world, worked through in memory and written once.

Rules act through the same calls inside and outside a page: recording an event, queueing
work, reading or changing a timer or a level all come here while a page is open, so later
work on the page sees what earlier work did. Events and queue IDs get the numbers they
would have had one at a time, whatever the page length.

Births, deaths and other commands work on the database directly. `outside()` writes out
what the page knows before them and forgets it afterwards.
"""
import contextlib
import heapq

from origin.store.db import RULES_VERSION, Store

# An item starts (due_time, priority, subject_id, id, kind). A timer's place serves as its id.
Item = tuple
TIMER = 40  # the priority of timers among work due in the same second


class Page:
    def __init__(self, store: Store, items: list[Item], end: tuple):
        self.store, self.heap, self.end = store, items, end  # sorted, so already a heap
        self.gone: set[int] = set()  # ids and places that no longer stand for any work
        self._timers: dict[tuple[int, str], tuple] = {}
        self._levels: dict[int, tuple[str, int]] = {}
        self._changed_levels: set[int] = set()
        self._queued: dict[tuple[str, int], dict[int, Item]] = {}
        self._finished: list[tuple[int]] = []
        self._events, self._participants, self._meta = [], [], []
        self._count()

    def _count(self) -> None:
        self._place, self._event = last_id(self.store, "queue"), last_id(self.store, "event")

    # Work

    def join(self, item: Item) -> None:
        """Work due before the page ends is done on this page."""
        if item[:4] < self.end:
            heapq.heappush(self.heap, item)

    def next_place(self) -> int:
        self._place += 1
        return self._place

    def queue(self, due: int, priority: int, subject_id: int, kind: str,
              payload: str | None) -> int:
        item = (due, priority, subject_id, self.next_place(), kind, payload)
        self._queued.setdefault((kind, subject_id), {})[item[3]] = item
        self.join(item)
        return item[3]

    def cancel(self, kind: str, subject_id: int) -> None:
        self.gone.update(self._queued.pop((kind, subject_id), ()))
        self.gone.update(row[0] for row in self.store.conn.execute(
            "DELETE FROM queue WHERE kind = ? AND subject_id = ? RETURNING id",
            (kind, subject_id)).fetchall())

    def finish(self, item: Item) -> None:
        """Queued work is over. Work that began and ended on this page is never written."""
        if self._queued.get((item[4], item[2]), {}).pop(item[3], None) is None:
            self._finished.append((item[3],))

    # State

    def set_timer(self, npc_id: int, kind: str, occurrence: int, mean: int, place: int,
                  due: int) -> None:
        self._timers[npc_id, kind] = (occurrence, mean, place, due, npc_id, kind)
        self.join((due, TIMER, npc_id, place, "timer", kind, occurrence, mean))

    def timer(self, npc_id: int, kind: str) -> tuple | None:
        """(occurrence, mean, place, next_due) if it changed on this page."""
        found = self._timers.get((npc_id, kind))
        return found and found[:4]

    def level(self, npc_id: int) -> tuple[str, int]:
        if npc_id not in self._levels:
            self._levels[npc_id] = self.store.conn.execute(
                "SELECT level, level_since FROM npc WHERE id = ?", (npc_id,)).fetchone()
        return self._levels[npc_id]

    def set_level(self, npc_id: int, level: str, since: int) -> None:
        self._levels[npc_id] = (level, since)
        self._changed_levels.add(npc_id)

    def event(self, sim_time: int, kind: str, payload: str, cause: int | None,
              participants, origin: str) -> int:
        self._event += 1
        number = self._event
        self._events.append((number, sim_time, kind, payload, cause))
        self._participants += [(number, npc_id, role) for npc_id, role in participants]
        self._meta.append((number, RULES_VERSION, origin))
        return number

    # The database

    def write_events(self) -> None:
        many = self.store.conn.executemany
        many("INSERT INTO event (id, sim_time, kind, payload, cause_event_id)"
             " VALUES (?, ?, ?, ?, ?)", self._events)
        many("INSERT INTO event_participant (event_id, npc_id, role) VALUES (?, ?, ?)",
             self._participants)
        many("INSERT INTO event_meta VALUES (?, ?, ?)", self._meta)
        for memory in (self._events, self._participants, self._meta):
            memory.clear()

    def write(self) -> None:
        many = self.store.conn.executemany
        self.write_events()
        if self.store.desk:
            self.store.desk.write()
        # In key order, so neighbours are written together.
        many("UPDATE process SET occurrence = ?, mean = ?, place = ?, next_due = ?"
             " WHERE npc_id = ? AND kind = ?",
             [self._timers[key] for key in sorted(self._timers)])
        many("UPDATE npc SET level = ?, level_since = ? WHERE id = ?",
             [(*self._levels[npc_id], npc_id) for npc_id in sorted(self._changed_levels)])
        many("DELETE FROM queue WHERE id = ?", self._finished)
        many("INSERT INTO queue (due_time, priority, subject_id, id, kind, payload)"
             " VALUES (?, ?, ?, ?, ?, ?)",
             sorted((item for items in self._queued.values() for item in items.values()),
                    key=lambda item: item[3]))
        set_last_id(self.store, "queue", self._place)
        for memory in (self._timers, self._levels, self._changed_levels, self._finished,
                       self._queued):
            memory.clear()

    @contextlib.contextmanager
    def outside(self):
        """For commands that read and write the database themselves."""
        store = self.store
        self.write()
        store.desk = store.social = None  # a command may change anything they remember
        store.page, store.on_scheduled, store.on_cancelled = None, self.join, self.gone.update
        try:
            yield
        finally:
            store.page, store.on_scheduled, store.on_cancelled = self, None, None
        self._count()


def last_id(store: Store, table: str) -> int:
    row = store.conn.execute("SELECT seq FROM sqlite_sequence WHERE name = ?", (table,)).fetchone()
    return row[0] if row else 0


def set_last_id(store: Store, table: str, value: int) -> None:
    if not store.conn.execute("UPDATE sqlite_sequence SET seq = ? WHERE name = ?",
                              (value, table)).rowcount:
        store.conn.execute("INSERT INTO sqlite_sequence (name, seq) VALUES (?, ?)", (table, value))
