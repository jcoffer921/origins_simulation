"""Each living person's own timers in an event-driven world.

The timers only mark that their time came, and each one's occurrence number counts how
often. With the diagnostic log on, every firing also writes a placeholder event: developer
evidence, never a character's history.

A wait is drawn once, keyed to the person and the occurrence. When circumstances change the
average, only the part not yet waited is rescaled, by exact integer arithmetic. So a change
never draws again, and nothing depends on when the engine looked.
"""
import math

from origin.config import Config
from origin.engine import beliefs, calendar, hiring, levels, scheduler
from origin.engine.job_rules import RETIRES_FROM
from origin.engine.page import TIMERS
from origin.engine.rng import draw
from origin.store.db import Store
from origin.store.events import record_event

KINDS = TIMERS
PLACEHOLDER = "placeholder_"
AGE_RATE = "age_rate"  # queued for the birthday on which someone's rates may change


def wait(seed: int, npc_id: int, kind: str, occurrence: int, mean: int) -> int:
    """An exponential wait, keyed to the person and the occurrence, never to when we looked."""
    u = draw(seed, npc_id, f"timer:{kind}:1", occurrence)
    return max(1, math.ceil(-math.log1p(-u) * mean))


def rescaled(left: int, old: int, new: int) -> int:
    """What is left of a wait once the average changes. Never rounds down to nothing."""
    return -(-left * new // old)


def mean(config: Config, kind: str, birth_time: int, now: int) -> int:
    """The average wait in someone's present circumstances. Only age counts so far."""
    initiative = kind == "initiative"
    average = config.initiative_mean_seconds if initiative else config.chance_mean_seconds
    if config.age_rates:
        age, factor = calendar.age(birth_time, now), 1
        for from_age, *factors in config.age_rates:
            if age >= from_age:
                factor = factors[0 if initiative else 1]
        average = max(1, round(average / factor))
    return min(average, config.initiative_longest_mean_seconds) if initiative else average


def _check_rates(config: Config) -> None:
    ages = [row[0] for row in config.age_rates]
    if (ages != sorted(set(ages)) or any(age < 0 for age in ages)
            or any(factor <= 0 for row in config.age_rates for factor in row[1:])):
        raise ValueError("age rates need rising ages from 0 and factors above 0")


def _born(store: Store, npc_id: int) -> int:
    return store.conn.execute("SELECT birth_time FROM npc WHERE id = ?", (npc_id,)).fetchone()[0]


def next_birthday(config: Config, birth_time: int, now: int) -> int | None:
    """The next one on which something changes: a rate, or that they may retire."""
    age = calendar.age(birth_time, now)
    ages = {row[0] for row in config.age_rates} | ({RETIRES_FROM} if config.work else set())
    following = min((found for found in ages if found > age), default=None)
    return None if following is None else calendar.add_years(birth_time, following)


def turns_sixty(config: Config, birth_time: int, now: int) -> bool:
    return bool(config.work) and calendar.age(birth_time, now) == RETIRES_FROM


def _queue_birthday(store: Store, config: Config, npc_id: int, birth_time: int) -> None:
    following = next_birthday(config, birth_time, store.sim_time)
    if following is not None:
        scheduler.schedule(store, due_time=following,
                           priority=scheduler.CIRCUMSTANCE, kind=AGE_RATE, subject_id=npc_id)


def _announce(store: Store, npc_id: int, kind: str, occurrence: int, average: int, place: int,
              due: int) -> None:
    """A timer set by a command in the middle of a page may be due on that page."""
    if store.on_scheduled:
        store.on_scheduled((due, scheduler.TIMER, npc_id, place, "timer", kind, occurrence,
                            average))


def start(store: Store, config: Config, npc_id: int) -> None:
    _check_rates(config)
    birth_time = _born(store, npc_id)
    for kind in KINDS:
        average = mean(config, kind, birth_time, store.sim_time)
        due = store.sim_time + wait(store.seed, npc_id, kind, 1, average)
        place = scheduler.next_place(store)
        store.conn.execute("INSERT INTO process VALUES (?, ?, 1, ?, ?, ?, NULL)",
                           (npc_id, kind, average, place, due))
        _announce(store, npc_id, kind, 1, average, place, due)
    _queue_birthday(store, config, npc_id, birth_time)


def pause(store: Store, npc_id: int) -> None:
    """Keep what is left of each wait; time spent dead does not count."""
    places = [row[0] for row in store.conn.execute(
        "SELECT place FROM process WHERE npc_id = ?", (npc_id,))]
    store.conn.execute(
        "UPDATE process SET remaining = next_due - ?, next_due = NULL"
        " WHERE npc_id = ? AND next_due IS NOT NULL", (store.sim_time, npc_id))
    if store.on_cancelled:
        store.on_cancelled(places)
    scheduler.cancel(store, AGE_RATE, npc_id)


def resume(store: Store, config: Config, npc_id: int) -> None:
    birth_time = _born(store, npc_id)
    for kind, occurrence, old, remaining in store.conn.execute(
            "SELECT kind, occurrence, mean, remaining FROM process"
            " WHERE npc_id = ? AND remaining IS NOT NULL ORDER BY kind", (npc_id,)).fetchall():
        average = mean(config, kind, birth_time, store.sim_time)
        due = store.sim_time + max(1, rescaled(remaining, old, average))
        place = scheduler.next_place(store)
        store.conn.execute(
            "UPDATE process SET mean = ?, place = ?, next_due = ?, remaining = NULL"
            " WHERE npc_id = ? AND kind = ?", (average, place, due, npc_id, kind))
        _announce(store, npc_id, kind, occurrence, average, place, due)
    _queue_birthday(store, config, npc_id, birth_time)
    beliefs.catch_up(store, npc_id, birth_time)


def reconsider(store: Store, config: Config, npc_id: int) -> None:
    """Circumstances changed: put both waits on the averages that now apply. Only while a
    page is open, since only the scheduler changes circumstances."""
    birth_time, page, now = _born(store, npc_id), store.page, store.sim_time
    for kind in sorted(KINDS):
        occurrence, old, place, due = page.timer(npc_id, kind) or store.conn.execute(
            "SELECT occurrence, mean, place, next_due FROM process WHERE npc_id = ?"
            " AND kind = ?", (npc_id, kind)).fetchone()
        average = mean(config, kind, birth_time, now)
        if average != old:
            page.gone.add(place)
            page.set_timer(npc_id, kind, occurrence, average, page.next_place(),
                           now + rescaled(due - now, old, average))


def age_rate(store: Store, config: Config, npc_id: int) -> None:
    reconsider(store, config, npc_id)
    born = _born(store, npc_id)
    _queue_birthday(store, config, npc_id, born)
    if turns_sixty(config, born, store.sim_time):
        hiring.on_sixtieth_birthday(store, config, npc_id)


def fire(store: Store, config: Config, item: tuple) -> None:
    due, _, npc_id, _, _, kind, occurrence, average = item
    if config.timer_event_log:
        record_event(store, sim_time=due, kind=PLACEHOLDER + kind,
                     payload={"occurrence": occurrence}, participants=[(npc_id, "subject")])
    page = store.page
    page.set_timer(npc_id, kind, occurrence + 1, average, page.next_place(),
                   due + wait(store.seed, npc_id, kind, occurrence + 1, average))
    if kind == "initiative":
        if not hiring.on_initiative(store, config, npc_id, occurrence, average):
            store.free.append((due, npc_id, occurrence))
        page = store.page
    # A labelled stand-in for consequential events, so level changes are exercised.
    if (kind == "chance" and draw(store.seed, npc_id, "placeholder:raise", occurrence)
            < config.p_chance_escalate and page.level(npc_id)[0] == "background"):
        levels.escalate(store, config, npc_id, "active", "placeholder_chance")
