"""Fingerprint of world state, for replay and reload checks."""
import hashlib

from origin.store.db import Store

_SKIPPED = ("applied_command", "recent_change", "sqlite_sequence")


def world_digest(store: Store) -> str:
    result = hashlib.sha256()
    tables = [row[0] for row in store.conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
    for table in tables:
        if table in _SKIPPED:
            continue
        columns = store.conn.execute(f"PRAGMA table_info({table})").fetchall()
        order = ", ".join(str(number + 1) for number in range(len(columns)))
        result.update(table.encode())
        for row in store.conn.execute(f"SELECT * FROM {table} ORDER BY {order}"):
            result.update(repr(row).encode())
    return result.hexdigest()
