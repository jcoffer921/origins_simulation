"""Beliefs start at 13 (N-013: five topics, each with a position and a conviction).

The values are keyed to the person alone, so they are the same whenever they are written.
A generated person who was 13 or older also carries what their generated past did to them.
Experience does not move anybody's beliefs during the simulation until step B.
"""
import hashlib

from origin.engine import calendar
from origin.store.db import Store

FROM_AGE = 13
FORM = "beliefs"  # queued for the thirteenth birthday of everyone younger when the world began
PUT = f"INSERT OR IGNORE INTO belief VALUES ({', '.join('?' * 11)})"


def drawn(seed: int, npc_id: int) -> list[int]:
    """Drawn for the individual. Never inferred from identity, family or settlement."""
    return [value * 101 // 256 for value in hashlib.shake_128(
        f"{seed}:{npc_id}:beliefs".encode()).digest(10)]


def form(store: Store, npc_id: int) -> None:
    """Give someone living their beliefs, once. Whoever has some keeps them."""
    if store.conn.execute("SELECT 1 FROM npc WHERE id = ? AND death_time IS NULL",
                          (npc_id,)).fetchone():
        store.conn.execute(PUT, (npc_id, *drawn(store.seed, npc_id)))


def catch_up(store: Store, npc_id: int, birth_time: int) -> None:
    """For someone restored after a thirteenth birthday they did not live to see."""
    if (calendar.age(birth_time, store.sim_time) >= FROM_AGE
            and store.conn.execute("SELECT 1 FROM workplace LIMIT 1").fetchone()):
        form(store, npc_id)
