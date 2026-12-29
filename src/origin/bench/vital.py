"""Births and deaths added to a world by command, for tests and measurements.

No ordinary world has any yet. Who dies and who has a child is drawn at random: it is a load, and
says nothing about how families will work.
"""
import random

from origin.engine import lifecycle, scheduler
from origin.engine.clock import YEAR
from origin.store.db import Store


def schedule(store: Store, *, births: int, deaths: int, until: int, seed: int = 1,
             reversible: int = 0) -> None:
    """So many single deaths and births at random moments from now to `until`, each on its own.
    The first `reversible` deaths hold a place for a day, which then ends."""
    chance, now = random.Random(seed), store.sim_time
    living = [row[0] for row in store.conn.execute(
        "SELECT id FROM npc WHERE death_time IS NULL ORDER BY id")]
    adults = [row[0] for row in store.conn.execute(
        "SELECT id FROM npc WHERE death_time IS NULL AND birth_time BETWEEN ? AND ? ORDER BY id",
        (now - 40 * YEAR, now - 20 * YEAR))]
    with store.transaction():
        for number, npc_id in enumerate(chance.sample(living, deaths)):
            scheduler.schedule(store, due_time=chance.randrange(now + 1, until), kind="death",
                               priority=scheduler.DEMOGRAPHIC, subject_id=npc_id,
                               payload={"reversible": number < reversible})
        parents = chance.sample(adults, 2 * births)
        for number in range(births):
            done = lifecycle.conceive(
                store, command_key=f"measure:{now}:{number}", gestating_id=parents[2 * number],
                other_id=parents[2 * number + 1], expected=1,
                due_time=chance.randrange(now + 1, until))
            if not done.entity_ids:
                raise ValueError(done.reason)
