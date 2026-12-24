"""The single event queue. Order: (due_time, priority, subject_id, id)."""
import json

from origin.store.db import Store

DEMOGRAPHIC = 10
ESCALATION = 20
ROUTINE = 50
EXPIRY = 90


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


def cancel(store: Store, kind: str, subject_id: int) -> None:
    removed = store.conn.execute(
        "DELETE FROM queue WHERE kind = ? AND subject_id = ? RETURNING id",
        (kind, subject_id)).fetchall()
    if store.on_cancelled:
        store.on_cancelled([row[0] for row in removed])
