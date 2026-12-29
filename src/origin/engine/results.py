"""Outcome of an Engine command, and idempotency by command key."""
import dataclasses
import json
from collections.abc import Callable

from origin.engine import changed
from origin.store.db import Store


@dataclasses.dataclass(frozen=True)
class Result:
    status: str  # accepted | rejected | deferred | needs_canon_review
    reason: str = ""
    rule_ids: tuple[str, ...] = ()
    event_ids: tuple[int, ...] = ()
    entity_ids: tuple[int, ...] = ()


def accepted(event_id: int, *entity_ids: int) -> Result:
    return Result("accepted", event_ids=(event_id,), entity_ids=entity_ids)


def rejected(reason: str, *rule_ids: str) -> Result:
    return Result("rejected", reason, rule_ids)


def once(store: Store, command_key: str, action: Callable[[], Result]) -> Result:
    with store.transaction():
        stored = store.conn.execute(
            "SELECT result FROM applied_command WHERE command_key = ?", (command_key,)).fetchone()
        if stored:
            data = json.loads(stored[0])
            return Result(**{key: tuple(value) if isinstance(value, list) else value
                             for key, value in data.items()})
        result = action()
        if result.status == "rejected":
            changed.tell(store, changed.NOTHING)
        store.conn.execute("INSERT INTO applied_command (command_key, result) VALUES (?, ?)",
                           (command_key, json.dumps(dataclasses.asdict(result))))
        return result
