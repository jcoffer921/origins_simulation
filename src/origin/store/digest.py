"""Fingerprints of world state, for replay and reload checks."""
import dataclasses
import hashlib
import json

from origin.config import GENERATION_FIELDS, RULE_FIELDS, Config
from origin.store.db import Store

# Bookkeeping about how the world was driven, which may differ between equal worlds.
_SKIPPED = ("applied_command", "command_record", "recent_change", "sqlite_sequence",
            "save_identity", "world_revision")
# How work is paged, cached, journaled or logged. Saved for information; not the world.
_NOT_WORLD = {field.name for field in dataclasses.fields(Config)} - {
    *RULE_FIELDS, *GENERATION_FIELDS}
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
            if table == "world_policy":
                row = _policy(columns, row)
            result.update(repr(row).encode())
    return result.hexdigest()


def _policy(columns, row) -> list:
    """A policy row without the settings that never change a world."""
    values = {column[1]: value for column, value in zip(columns, row)}
    settings = json.loads(values["settings"])
    values["settings"] = sorted(
        (name, value) for name, value in settings.items() if name not in _NOT_WORLD)
    return list(values.items())


def world_digest(store: Store) -> str:
    """Everything that is simulation state."""
    tables = [row[0] for row in store.conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
    return _digest(store, [table for table in tables if table not in _SKIPPED])


def legacy_digest(store: Store) -> str:
    """Only what a schema-1 world held, to compare behaviour across versions."""
    return _digest(store, _LEGACY)
