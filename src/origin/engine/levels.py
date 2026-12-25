"""Processing levels (SIM-006). A level sets attention, never worth or ability."""
from origin.config import Config
from origin.engine import scheduler
from origin.engine.results import Result, accepted, once, rejected
from origin.store.db import Store
from origin.store.events import record_event
from origin.store.policy import effective_config

LEVELS = ("background", "active", "high_impact")


def interval(store: Store, config: Config, level: str, demand_scale: int | None = None) -> int:
    seconds = config.review_interval_seconds[level]
    if level != "background":
        return seconds
    if demand_scale is None:
        demand_scale = store.conn.execute("SELECT demand_scale FROM world").fetchone()[0]
    return seconds * demand_scale


def set_level(store: Store, npc_id: int, level: str, reason: str) -> None:
    if store.page:
        store.page.set_level(npc_id, level, store.sim_time)
    else:
        store.conn.execute("UPDATE npc SET level = ?, level_since = ? WHERE id = ?",
                           (level, store.sim_time, npc_id))
    record_event(store, sim_time=store.sim_time, kind="level_change",
                 payload={"level": level, "reason": reason}, participants=[(npc_id, "subject")])


def escalate(store: Store, config: Config, npc_id: int, level: str, reason: str) -> None:
    if level not in LEVELS:
        raise ValueError(f"unknown level: {level}")
    with store.transaction():
        alive = store.conn.execute(
            "SELECT 1 FROM npc WHERE id = ? AND death_time IS NULL", (npc_id,)).fetchone()
        if not alive:
            raise ValueError("only a living person has a processing level")
        set_level(store, npc_id, level, reason)
        scheduler.cancel(store, "routine", npc_id)
        if store.scheduling == "event":
            config = effective_config(store, config)
            if level == "background":
                return  # quiet people have only their own timers
        scheduler.schedule(store, due_time=store.sim_time + interval(store, config, level),
                           priority=scheduler.ROUTINE, kind="routine", subject_id=npc_id)


def set_demand_scale(store: Store, *, command_key: str, scale: int) -> Result:
    """A recorded setting, never read from the computer's speed, so replays match."""
    def action():
        if scale < 1:
            return rejected("the scale must be at least 1")
        store.conn.execute("UPDATE world SET demand_scale = ?", (scale,))
        return accepted(record_event(store, sim_time=store.sim_time, kind="demand_scale",
                                     payload={"scale": scale}))

    return once(store, command_key, action)
