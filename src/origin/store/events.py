"""Append-only history."""
import json

from origin.store.db import Store


def record_event(store: Store, *, sim_time: int, kind: str, payload: dict,
                 participants: list[tuple[int, str]] = (),
                 cause_event_id: int | None = None) -> int:
    with store.transaction():
        event_id = store.conn.execute(
            "INSERT INTO event (sim_time, kind, payload, cause_event_id) VALUES (?, ?, ?, ?)",
            (sim_time, kind, json.dumps(payload, sort_keys=True), cause_event_id)).lastrowid
        store.conn.executemany(
            "INSERT INTO event_participant (event_id, npc_id, role) VALUES (?, ?, ?)",
            [(event_id, npc_id, role) for npc_id, role in participants])
    return event_id
