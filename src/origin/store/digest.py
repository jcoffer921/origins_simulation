"""Fingerprints of world state, for replay and reload checks."""
import hashlib

from origin.store.db import Store

# Bookkeeping about how the world was driven, which may differ between equal worlds.
_SKIPPED = ("applied_command", "command_record", "recent_change", "sqlite_sequence",
            "world_revision")
# The schema-1 tables. Never add to this list: the legacy pin depends on it.
_LEGACY = ("catastrophe", "event", "event_participant", "family_edge", "household", "knowledge",
           "needs", "npc", "pregnancy", "psychology", "queue", "region", "relationship",
           "restoration_hold", "trait", "world")


def _digest(store: Store, tables) -> str:
    result = hashlib.sha256()
    for table in tables:
        columns = store.conn.execute(f"PRAGMA table_info({table})").fetchall()
        order = ", ".join(str(number + 1) for number in range(len(columns)))
        result.update(table.encode())
        for row in store.conn.execute(f"SELECT * FROM {table} ORDER BY {order}"):
            result.update(repr(row).encode())
    return result.hexdigest()


def world_digest(store: Store) -> str:
    """Everything that is simulation state."""
    tables = [row[0] for row in store.conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
    return _digest(store, [table for table in tables if table not in _SKIPPED])


def legacy_digest(store: Store) -> str:
    """Only what a schema-1 world held, to compare behaviour across versions."""
    return _digest(store, _LEGACY)
