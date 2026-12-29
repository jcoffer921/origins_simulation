"""The rules a world was created under, saved with it."""
import dataclasses
import functools
import json

from origin.config import RULE_FIELDS, Config
from origin.store.db import Store


@dataclasses.dataclass(frozen=True)
class WorldPolicy:
    scheduling: str  # quarterly | event
    calendar: str
    rules_version: int
    preset: str | None
    preset_version: int | None
    settings: dict
    settings_assumed: bool  # true when an old save never stored its own


def read_policy(store: Store) -> WorldPolicy:
    row = store.conn.execute(
        "SELECT scheduling, calendar, rules_version, preset, preset_version, settings,"
        " settings_assumed FROM world_policy").fetchone()
    return WorldPolicy(*row[:5], json.loads(row[5]), bool(row[6]))


@functools.lru_cache(maxsize=8)
def _rules(settings: str) -> dict:
    """Asked for at every birth and death. Only read from, never changed."""
    saved = json.loads(settings)
    # A world from before social life saved no rates for it, and does without.
    return {name: saved.get(name, {}) if name == "social" else saved[name] for name in RULE_FIELDS}


def effective_config(store: Store, config: Config) -> Config:
    """An event world runs on its saved rules. A quarterly world behaves as before M1."""
    if store.scheduling != "event":
        return config
    return dataclasses.replace(config, **_rules(store.conn.execute(
        "SELECT settings FROM world_policy").fetchone()[0]))
