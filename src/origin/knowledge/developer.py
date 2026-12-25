"""Engine truth, for diagnosis. Read-only: nothing here is knowledge anyone gains."""
import json
import sqlite3

from origin.engine import calendar
from origin.engine.population import failed_checks


def _rows(conn: sqlite3.Connection, sql: str, *values) -> list[dict]:
    cursor = conn.execute(sql, values)
    names = [column[0] for column in cursor.description]
    return [dict(zip(names, row)) for row in cursor.fetchall()]


def overview(conn: sqlite3.Connection) -> dict:
    scheduling = conn.execute("SELECT scheduling FROM world_policy").fetchone()[0]
    pages, page_size = (conn.execute(f"PRAGMA {name}").fetchone()[0]
                        for name in ("page_count", "page_size"))
    return {
        "save_bytes": pages * page_size,
        "failed_checks": failed_checks(conn, scheduling),
        "world": _rows(conn, "SELECT seed, sim_time, living, pregnancy_reserved,"
                             " restoration_reserved, cap FROM world")[0],
        "policy": _rows(conn, "SELECT * FROM world_policy")[0],
        "queue": _rows(conn, "SELECT kind, COUNT(*) AS items, MIN(due_time) AS next_due"
                             " FROM queue GROUP BY kind ORDER BY kind"),
        "timers": _rows(conn, "SELECT kind, SUM(occurrence - 1) AS fired,"
                              " COUNT(next_due) AS running FROM process"
                              " GROUP BY kind ORDER BY kind"),
        "levels": _rows(conn, "SELECT level, COUNT(*) AS people FROM npc"
                              " WHERE death_time IS NULL GROUP BY level ORDER BY level"),
        "events": _rows(conn, "SELECT kind, COUNT(*) AS events FROM event GROUP BY kind"
                              " ORDER BY kind"),
    }


def profile(conn: sqlite3.Connection, npc_id: int, *, events: int = 100) -> dict | None:
    person = _rows(conn, "SELECT * FROM npc WHERE id = ?", npc_id)
    if not person:
        return None
    history = _rows(
        conn, "SELECT e.id, e.sim_time, e.kind, e.payload, e.cause_event_id"
              " FROM event_participant p JOIN event e ON e.id = p.event_id WHERE p.npc_id = ?"
              " ORDER BY e.sim_time DESC, e.id DESC LIMIT ?", npc_id, events)
    for item in history:
        item["date"] = calendar.to_date(item["sim_time"]).isoformat()
        item["payload"] = json.loads(item["payload"])
    return {
        "person": person[0],
        "traits": [r["trait_id"] for r in _rows(
            conn, "SELECT trait_id FROM trait WHERE npc_id = ? ORDER BY slot", npc_id)],
        "needs": _rows(conn, "SELECT * FROM needs WHERE npc_id = ?", npc_id),
        "psychology": _rows(conn, "SELECT * FROM psychology WHERE npc_id = ?", npc_id),
        "timers": _rows(conn, "SELECT kind, generation, occurrence, next_due, remaining"
                              " FROM process WHERE npc_id = ? ORDER BY kind", npc_id),
        "events": history,
    }
