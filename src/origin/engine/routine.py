"""Batched routine reviews. PROTOTYPE workload, not NPC behaviour."""
from origin.config import Config
from origin.engine import levels, scheduler
from origin.engine.rng import draw_many
from origin.store import journal
from origin.store.db import Store
from origin.store.events import record_event

NEEDS = ("physical", "safety", "social", "psychological", "developmental", "supernatural")
_LOWER = {"high_impact": "active", "active": "background"}


def chance(p: float, elapsed: int, reference: int) -> float:
    """p is the chance per reference period; this is the chance over elapsed time."""
    return 1 - (1 - p) ** (elapsed / reference)


def drift(value: float, roll: float, elapsed: int, reference: int) -> float:
    """PROTOTYPE need change. The long-run average and spread do not depend on how often
    it runs, and over one reference period it is (value + roll) / 2."""
    kept = 0.5 ** (elapsed / reference)
    moved = 0.5 + (value - 0.5) * kept + (roll - 0.5) * ((1 - kept * kept) / 3) ** 0.5
    return min(1.0, max(0.0, moved))


def _review_levels(store: Store, config: Config, items: list[tuple]) -> None:
    """An event world's periodic review settles attention and touches nothing else."""
    for item in items:
        due, npc_id = item[0], item[2]
        store.set_item_time(due)
        level, level_since = store.conn.execute(
            "SELECT level, level_since FROM npc WHERE id = ?", (npc_id,)).fetchone()
        if level != "background" and due - level_since >= config.quiet_decay_seconds:
            level = _LOWER[level]
            levels.set_level(store, npc_id, level, "quiet")
        if level != "background":
            scheduler.schedule(store, due_time=due + config.review_interval_seconds[level],
                               priority=scheduler.ROUTINE, kind="routine", subject_id=npc_id)


def review_batch(store: Store, config: Config, items: list[tuple]) -> None:
    if store.scheduling == "event":
        _review_levels(store, config, items)
        return
    ids = [item[2] for item in items]
    marks = ", ".join("?" * len(ids))
    people = {row[0]: row[1:] for row in store.conn.execute(
        f"SELECT id, level, level_since FROM npc WHERE id IN ({marks})", ids)}
    needs = {row[0]: row[1:] for row in store.conn.execute(
        f"SELECT npc_id, {', '.join(NEEDS)}, updated_at FROM needs"
        f" WHERE npc_id IN ({marks})", ids)}
    demand_scale = store.conn.execute("SELECT demand_scale FROM world").fetchone()[0]
    updates, changes, following = [], [], []
    reference = config.reference_period_seconds
    for item in items:
        due, npc_id = item[0], item[2]
        store.set_item_time(due)
        level, level_since = people[npc_id]
        old = needs[npc_id]
        elapsed = due - old[-1]  # updated_at
        # One hash per review: the six needs, then milestone, then escalation.
        *rolls, milestone, escalation = draw_many(
            store.seed, npc_id, "review", due, len(NEEDS) + 2)
        updates.append(tuple(
            drift(value, roll, elapsed, reference)
            for value, roll in zip(old, rolls)) + (due, npc_id))
        if config.journal_enabled:
            changes.append((due, "needs", npc_id, dict(zip(NEEDS + ("updated_at",), old))))
        if milestone < chance(
                config.p_milestone, elapsed, reference):
            record_event(store, sim_time=due, kind="milestone", payload={},
                         participants=[(npc_id, "subject")])
        if level == "background" and escalation < chance(
                config.p_escalate, elapsed, reference):
            level = "active"
            levels.set_level(store, npc_id, level, "routine_significance")
        elif level != "background" and due - level_since >= config.quiet_decay_seconds:
            level = _LOWER[level]
            levels.set_level(store, npc_id, level, "quiet")
        following.append((due + levels.interval(store, config, level, demand_scale),
                          scheduler.ROUTINE, "routine", npc_id))
    scheduler.schedule_many(store, following)
    store.conn.executemany(
        f"UPDATE needs SET {', '.join(name + ' = ?' for name in NEEDS)}, updated_at = ?"
        " WHERE npc_id = ?", updates)
    if changes:
        journal.record_many(store, changes)
