"""The load for measuring hiring, and what hiring did with it.

In the first step nobody loses, leaves or retires from a job by themselves. The benchmark
schedules departures in the shares of the approved rates and labels each one as a load.
Whoever leaves is then treated by the ordinary rules: 80% of people who lose a job and 35%
of those who leave look at once, less often from 45, and everyone else only when their own
initiative says so. Nobody is made to look, apply or accept.

School does not run yet either, so a second labelled load brings in the people whose school
or training would end in the year, with 80% looking at once.
"""
import collections
import json
import math

from origin.engine import scheduler
from origin.engine.clock import DAY, YEAR
from origin.engine.hiring import LEAVING
from origin.engine.job_rules import by_age
from origin.engine.occupations import OCCUPATIONS
from origin.engine.rng import draw
from origin.store.db import Store
from origin.store.work import LOOKING, OUT, RETIRED, WORKING
from origin.world import lives

STANDARD, CAUTIOUS = 0.036, 0.060  # departures a year for each living person
WORKING_AGE = (18, 65)


def leaving_rates(rules: dict, age: float) -> dict[str, float]:
    """A year, for one employed person. A loss followed at once by a new job is left out: it
    puts nobody out of work, and this load has no job to give them."""
    return {"lost": rules["lose"] * (1 - rules["lost_no_gap"]),
            "left": by_age(age, rules["leave"]), "retired": by_age(age, rules["retire"])}


def schedule_departures(store: Store, rules: dict, count: int) -> collections.Counter:
    """Exactly `count` people of working age now in work, each once, spread over the coming
    year. The approved table counted ages 18 to 64, so the few who work before or after that
    leave as well, at their own approved rates in the same proportion."""
    now, ranked, chosen = store.sim_time, [], []
    heavier = count / (STANDARD * store.conn.execute(
        "SELECT COUNT(*) FROM npc WHERE death_time IS NULL").fetchone()[0])
    for npc_id, born in store.conn.execute(
            "SELECT w.npc_id, n.birth_time FROM worker w JOIN npc n ON n.id = w.npc_id"
            " WHERE w.state = ? ORDER BY w.npc_id", (WORKING,)):
        age = (now - born) / YEAR
        rates = leaving_rates(rules, age)
        if not WORKING_AGE[0] <= age < WORKING_AGE[1]:
            if draw(store.seed, npc_id, "load:who", now) < (
                    -math.expm1(-heavier * sum(rates.values()))):
                chosen.append((npc_id, rates))
            continue
        # The usual way to draw without replacement by weight, with keyed draws.
        ranked.append((-math.log1p(-draw(store.seed, npc_id, "load:who", now))
                       / sum(rates.values()), npc_id, rates))
    ranked.sort(key=lambda row: row[:2])
    causes: collections.Counter = collections.Counter()
    with store.transaction():
        for npc_id, rates in sorted(chosen + [row[1:] for row in ranked[:count]],
                                    key=lambda row: row[0]):
            left = draw(store.seed, npc_id, "load:why", now) * sum(rates.values())
            for why, rate in rates.items():
                left -= rate
                if left < 0:
                    break
            causes[why] += 1
            scheduler.schedule(
                store, due_time=now + 1 + int(draw(store.seed, npc_id, "load:when", now)
                                              * (YEAR - 1)),
                priority=LEAVING, kind="job_end", subject_id=npc_id,
                payload={"why": why, "load": "benchmark"})
    return causes


def _places(store: Store) -> lives.Places:
    """Which kinds of work are found where, as the starting world had them."""
    homes = dict(store.conn.execute("SELECT id, COALESCE(parent_id, id) FROM region"))
    reach = {home: [(other, 1) for other, group in homes.items() if group == homes[home]]
             for home in homes}
    trades: dict[tuple[int, int], list[int]] = {}
    for place, region, sector in store.conn.execute("SELECT id, region_id, sector FROM workplace"):
        for work in OCCUPATIONS.values():
            if work.sector == sector:
                trades.setdefault((region, work.id), []).append(place)
    return lives.Places(reach, trades)


def schedule_entry(store: Store, npc_id: int, after: int, *, education: list,
                   skill: list | None) -> None:
    """One person finishes school or training `after` seconds from now."""
    with store.transaction():
        scheduler.schedule(store, due_time=store.sim_time + after, priority=LEAVING,
                           kind="work_entry", subject_id=npc_id,
                           payload={"education": education, "skill": skill, "load": "benchmark"})


def schedule_entries(store: Store, rules: dict) -> int:
    """Everyone whose school or training ends in the coming year, on the day the generated past
    gives it. School itself does not run until step A, so without this load nobody new would
    ever look for work, and seekers would run out for a reason that is not hiring's."""
    now, places, found = store.sim_time, _places(store), []
    for npc_id, birth, home in store.conn.execute(
            "SELECT n.id, n.birth_time, n.region_id FROM npc n WHERE n.death_time IS NULL"
            " AND n.birth_time < ? AND NOT EXISTS (SELECT 1 FROM worker w WHERE w.npc_id = n.id)"
            " AND NOT EXISTS (SELECT 1 FROM queue q WHERE q.kind = 'work_entry'"
            " AND q.subject_id = n.id) ORDER BY n.id", (now - 15 * YEAR,)).fetchall():
        life, day, _ = lives.education(store.seed, npc_id, birth // DAY, home, places, rules)
        if not 0 < day * DAY - now <= YEAR:
            continue
        rows, skill = [[life.school_start * DAY, 0, life.school_end * DAY, 1]], None
        if life.training:
            occupation, start, end, completed = life.training
            rows.append([start * DAY, occupation, end * DAY, int(completed)])
            skill = [occupation, lives.taught(life), 0, int(completed)]
        found.append((npc_id, day * DAY - now, rows, skill))
    with store.transaction():
        for npc_id, after, rows, skill in found:
            schedule_entry(store, npc_id, after, education=rows, skill=skill)
    return len(found)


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
