"""What happened in an event-driven world, in a form M1 (schema 3) and M2A saves share.

M1 kept each timer twice: a record in `process` and a queue item holding its place in the
order of work. M2A keeps the place in the record. Everything else is compared as stored,
IDs included, so a single reordered event shows up.
"""
import hashlib
import sqlite3

_M1_TIMERS = """
    SELECT p.npc_id, p.kind, p.occurrence, p.next_due, p.remaining, q.id FROM process p
    LEFT JOIN queue q ON q.kind = 'timer' AND q.subject_id = p.npc_id
        AND q.due_time = p.next_due AND json_extract(q.payload, '$.process') = p.kind
        AND json_extract(q.payload, '$.generation') = p.generation
    ORDER BY 1, 2"""
_TIMERS = """
    SELECT npc_id, kind, occurrence, next_due, remaining,
        CASE WHEN next_due IS NULL THEN NULL ELSE place END FROM process ORDER BY 1, 2"""
_SHARED = {
    "world": "SELECT * FROM world",
    "people": "SELECT * FROM npc ORDER BY id",
    "events": "SELECT * FROM event ORDER BY id",
    "participants": "SELECT * FROM event_participant ORDER BY event_id, npc_id, role",
    "queue": "SELECT * FROM queue WHERE kind != 'timer' ORDER BY id",
    "pregnancies": "SELECT * FROM pregnancy ORDER BY id",
    "holds": "SELECT * FROM restoration_hold ORDER BY npc_id",
}


def outcome(conn: sqlite3.Connection) -> dict[str, str]:
    """A fingerprint of each part, so a difference says where it is."""
    m1 = conn.execute("PRAGMA user_version").fetchone()[0] < 4
    found = {}
    for part, sql in {**_SHARED, "timers": _M1_TIMERS if m1 else _TIMERS}.items():
        digest = hashlib.sha256()
        for row in conn.execute(sql):
            digest.update(repr(row).encode())
        found[part] = digest.hexdigest()[:16]
    return found
