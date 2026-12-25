"""Append-only history."""
import json

from origin.store.db import RULES_VERSION, Store


def record_event(store: Store, *, sim_time: int, kind: str, payload: dict,
                 participants: list[tuple[int, str]] = (),
                 cause_event_id: int | None = None, origin: str = "simulation") -> int:
    if store.page:
        return store.page.event(sim_time, kind, json.dumps(payload, sort_keys=True),
                                cause_event_id, participants, origin)
    with store.transaction():
        event_id = store.conn.execute(
            "INSERT INTO event (sim_time, kind, payload, cause_event_id) VALUES (?, ?, ?, ?)",
            (sim_time, kind, json.dumps(payload, sort_keys=True), cause_event_id)).lastrowid
        store.conn.executemany(
            "INSERT INTO event_participant (event_id, npc_id, role) VALUES (?, ?, ?)",
            [(event_id, npc_id, role) for npc_id, role in participants])
        if store.versioned:  # a schema-1 world has nowhere to say this
            store.conn.execute("INSERT INTO event_meta VALUES (?, ?, ?)",
                               (event_id, RULES_VERSION, origin))
    return event_id


# Engine bookkeeping and M1 stand-ins. Nothing here ever happened to the person.
_NOT_EXPERIENCE = ("level_change", "milestone")


def character_history(conn, npc_id: int) -> list[tuple]:
    """(id, sim_time, kind, payload) of what really happened to someone. Anything that
    shapes a character must read history through this, never the raw table."""
    marks = ", ".join("?" * len(_NOT_EXPERIENCE))
    return conn.execute(
        "SELECT DISTINCT e.id, e.sim_time, e.kind, e.payload FROM event_participant p"
        " JOIN event e ON e.id = p.event_id WHERE p.npc_id = ?"
        f" AND e.kind NOT IN ({marks}) AND e.kind NOT LIKE 'placeholder%'"
        " ORDER BY e.sim_time, e.id", (npc_id, *_NOT_EXPERIENCE)).fetchall()
