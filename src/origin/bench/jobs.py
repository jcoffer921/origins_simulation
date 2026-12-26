"""Counts of who works and looks, and a labelled load of job losses for the tests.

School, training, leaving and retiring happen by the world's own rules. Losing a job does not
yet, so the tests add losses to reach the rules for whoever loses one: 80% look at once, less
often from 45, and everyone else only when their own initiative says so.
"""
import collections
import json

from origin.engine import scheduler
from origin.engine.clock import YEAR
from origin.engine.hiring import LEAVING
from origin.engine.rng import draw
from origin.store.db import Store
from origin.store.work import LOOKING, OUT, RETIRED, WORKING

WORKING_AGE = (18, 65)


def schedule_losses(store: Store, count: int) -> None:
    """`count` people now in work lose their job, each once, spread over the coming year."""
    now = store.sim_time
    workers = [row[0] for row in store.conn.execute(
        "SELECT npc_id FROM worker WHERE state = ? ORDER BY npc_id", (WORKING,))]
    workers.sort(key=lambda npc_id: draw(store.seed, npc_id, "load:who", now))
    with store.transaction():
        for npc_id in sorted(workers[:count]):
            scheduler.schedule(
                store, due_time=now + 1 + int(draw(store.seed, npc_id, "load:when", now)
                                              * (YEAR - 1)),
                priority=LEAVING, kind="job_end", subject_id=npc_id,
                payload={"why": "lost", "load": "benchmark"})


def standing(store: Store) -> dict:
    """Everyone aged 18 to 64 today, and seekers against people working or looking."""
    now, low, high = store.sim_time, *WORKING_AGE
    found = collections.Counter(dict(store.conn.execute(
        "SELECT COALESCE(w.state, 0), COUNT(*) FROM npc n LEFT JOIN worker w ON w.npc_id = n.id"
        " WHERE n.death_time IS NULL AND n.birth_time <= ? AND n.birth_time > ? GROUP BY 1",
        (now - low * YEAR, now - high * YEAR))))
    everyone = dict(store.conn.execute("SELECT state, COUNT(*) FROM worker GROUP BY state"))
    return {"working": found[WORKING], "looking": found[LOOKING],
            "neither": sum(found[state] for state in (0, OUT, RETIRED)),
            "seekers_percent": round(100 * found[LOOKING]
                                     / max(1, found[LOOKING] + found[WORKING]), 2),
            "working_any_age": everyone.get(WORKING, 0),
            "looking_any_age": everyone.get(LOOKING, 0),
            "empty_posts": store.conn.execute("SELECT COUNT(*) FROM post WHERE holder_id IS NULL"
                                              " AND cut_at IS NULL").fetchone()[0]}


def since(store: Store, start: int) -> dict:
    """What people did from `start` on, from the save. Generated history never counts, so
    it cannot pass for autonomy."""
    start = max(0, start)
    one = lambda sql: store.conn.execute(sql, (start,)).fetchone()[0]  # noqa: E731
    return {"jobs_started": one("SELECT COUNT(*) FROM job WHERE started > ?"),
            "jobs_ended": one("SELECT COUNT(*) FROM job WHERE ended > ?"),
            "searches_started": one("SELECT COUNT(*) FROM search WHERE started > ?"),
            "applications_over": one("SELECT COUNT(*) FROM refusal WHERE applied_at > ?"),
            "events": one("SELECT COUNT(*) FROM event WHERE sim_time > ?"
                          " AND kind NOT LIKE 'placeholder%'")}


def change_rules(store: Store, **changes) -> None:
    """Another setting of a work rule in a copied benchmark world."""
    settings = json.loads(store.conn.execute("SELECT settings FROM world_policy").fetchone()[0])
    settings["work"] |= changes
    store.conn.execute("UPDATE world_policy SET settings = ?",
                       (json.dumps(settings, sort_keys=True),))


def scaled_looks(rules: dict, factor: float) -> list:
    return [[age, rate * factor] for age, rate in rules["look"]]
