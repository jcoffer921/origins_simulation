"""Before-images of reversible state, kept for seven days (design section 8)."""
import json

from origin.store.db import Store


def record(store: Store, table: str, row_id: int, before: dict) -> None:
    store.conn.execute(
        "INSERT INTO recent_change (sim_time, table_name, row_id, before) VALUES (?, ?, ?, ?)",
        (store.sim_time, table, row_id, json.dumps(before)))


def prune(store: Store, now: int, retention: int) -> int:
    return store.conn.execute("DELETE FROM recent_change WHERE sim_time < ?",
                              (now - retention,)).rowcount


def record_many(store: Store, rows: list[tuple[int, str, int, dict]]) -> None:
    """rows of (sim_time, table, row_id, before)."""
    store.conn.executemany(
        "INSERT INTO recent_change (sim_time, table_name, row_id, before) VALUES (?, ?, ?, ?)",
        [(time, table, row_id, json.dumps(before, separators=(",", ":"))) for time, table, row_id, before in rows])
