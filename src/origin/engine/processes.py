"""Each living person's own timers in an event-driven world.

M1 timers only mark that their time came, and each one's occurrence number counts how
often. With the diagnostic log on, every firing also writes a placeholder event:
developer evidence, never a character's history.
"""
import math

from origin.config import Config
from origin.engine import levels, scheduler
from origin.engine.rng import draw
from origin.store.db import Store
from origin.store.events import record_event

KINDS = ("initiative", "chance")
PLACEHOLDER = "placeholder_"


def wait(seed: int, npc_id: int, kind: str, occurrence: int, mean: int) -> int:
    """An exponential wait, keyed to the person and the occurrence, never to when we looked."""
    u = draw(seed, npc_id, f"timer:{kind}:1", occurrence)
    return max(1, math.ceil(-math.log1p(-u) * mean))


def _mean(config: Config, kind: str) -> int:
    return config.initiative_mean_seconds if kind == "initiative" else config.chance_mean_seconds


def _queue(store: Store, npc_id: int, kind: str, generation: int, due: int) -> None:
    scheduler.schedule(store, due_time=due, priority=scheduler.TIMER, kind="timer",
                       subject_id=npc_id, payload={"process": kind, "generation": generation})


def start(store: Store, config: Config, npc_id: int) -> None:
    for kind in KINDS:
        due = store.sim_time + wait(store.seed, npc_id, kind, 1, _mean(config, kind))
        store.conn.execute("INSERT INTO process VALUES (?, ?, 1, 1, ?, NULL)", (npc_id, kind, due))
        _queue(store, npc_id, kind, 1, due)


def pause(store: Store, npc_id: int) -> None:
    """Keep what is left of each wait; time spent dead does not count."""
    store.conn.execute(
        "UPDATE process SET remaining = next_due - ?, next_due = NULL, generation = generation + 1"
        " WHERE npc_id = ? AND next_due IS NOT NULL", (store.sim_time, npc_id))
    scheduler.cancel(store, "timer", npc_id)


def resume(store: Store, npc_id: int) -> None:
    for kind, generation, remaining in store.conn.execute(
            "SELECT kind, generation, remaining FROM process"
            " WHERE npc_id = ? AND remaining IS NOT NULL ORDER BY kind", (npc_id,)).fetchall():
        due = store.sim_time + max(1, remaining)
        store.conn.execute(
            "UPDATE process SET next_due = ?, remaining = NULL, generation = ?"
            " WHERE npc_id = ? AND kind = ?", (due, generation + 1, npc_id, kind))
        _queue(store, npc_id, kind, generation + 1, due)


def fire(store: Store, config: Config, npc_id: int, kind: str, generation: int, due: int) -> None:
    """Outdated or repeated work matches no live timer and does nothing."""
    row = store.conn.execute(
        "SELECT occurrence FROM process WHERE npc_id = ? AND kind = ? AND generation = ?"
        " AND next_due = ?", (npc_id, kind, generation, due)).fetchone()
    if row is None:
        return
    occurrence = row[0]
    if config.timer_event_log:
        record_event(store, sim_time=due, kind=PLACEHOLDER + kind,
                     payload={"occurrence": occurrence}, participants=[(npc_id, "subject")])
    following = due + wait(store.seed, npc_id, kind, occurrence + 1, _mean(config, kind))
    store.conn.execute(
        "UPDATE process SET occurrence = ?, next_due = ? WHERE npc_id = ? AND kind = ?",
        (occurrence + 1, following, npc_id, kind))
    _queue(store, npc_id, kind, generation, following)
    # A labelled stand-in for consequential events, so level changes are exercised.
    if (kind == "chance" and draw(store.seed, npc_id, "placeholder:raise", occurrence)
            < config.p_chance_escalate):
        level = store.conn.execute("SELECT level FROM npc WHERE id = ?", (npc_id,)).fetchone()[0]
        if level == "background":
            levels.escalate(store, config, npc_id, "active", "placeholder_chance")
