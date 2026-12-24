"""Batched routine reviews. PROTOTYPE workload, not NPC behaviour."""
from origin.config import Config
from origin.engine import levels, scheduler
from origin.engine.rng import draw
from origin.store import journal
from origin.store.db import Store
from origin.store.events import record_event

NEEDS = ("physical", "safety", "social", "psychological", "developmental", "supernatural")
_LOWER = {"high_impact": "active", "active": "background"}


def review_batch(store: Store, config: Config, items: list[tuple]) -> None:
    ids = [item[2] for item in items]
    marks = ", ".join("?" * len(ids))
    people = {row[0]: row[1:] for row in store.conn.execute(
        f"SELECT id, level, level_since FROM npc WHERE id IN ({marks})", ids)}
    needs = {row[0]: row[1:] for row in store.conn.execute(
        f"SELECT npc_id, {', '.join(NEEDS)}, updated_at FROM needs"
        f" WHERE npc_id IN ({marks})", ids)}
    demand_scale = store.conn.execute("SELECT demand_scale FROM world").fetchone()[0]
    updates, changes = [], []
    for item in items:
        due, npc_id = item[0], item[2]
        store.set_item_time(due)
        level, level_since = people[npc_id]
        old = needs[npc_id]
        updates.append(tuple(
            (value + draw(store.seed, npc_id, f"need:{name}", due)) / 2
            for name, value in zip(NEEDS, old)) + (due, npc_id))
        if config.journal_enabled:
            changes.append((due, "needs", npc_id, dict(zip(NEEDS + ("updated_at",), old))))
        if draw(store.seed, npc_id, "milestone", due) < config.p_milestone:
            record_event(store, sim_time=due, kind="milestone", payload={},
                         participants=[(npc_id, "subject")])
        if level == "background" and draw(store.seed, npc_id, "escalate", due) < config.p_escalate:
            level = "active"
            levels.set_level(store, npc_id, level, "routine_significance")
        elif level != "background" and due - level_since >= config.quiet_decay_seconds:
            level = _LOWER[level]
            levels.set_level(store, npc_id, level, "quiet")
        scheduler.schedule(
            store, due_time=due + levels.interval(store, config, level, demand_scale),
            priority=scheduler.ROUTINE, kind="routine", subject_id=npc_id)
    store.conn.executemany(
        f"UPDATE needs SET {', '.join(name + ' = ?' for name in NEEDS)}, updated_at = ?"
        " WHERE npc_id = ?", updates)
    if changes:
        journal.record_many(store, changes)
