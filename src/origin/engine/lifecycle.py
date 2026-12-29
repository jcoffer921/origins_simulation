"""Every change to who is alive. Each command is one transaction and idempotent."""
import dataclasses

from origin.config import Config, default_config
from origin.engine import changed, hiring, population, processes, scheduler
from origin.engine.population import RestorationPolicy
from origin.engine.results import Result, accepted, once, rejected
from origin.engine.rng import draw_int
from origin.store import journal, people
from origin.store.db import Store
from origin.store.events import record_event
from origin.store.policy import effective_config


@dataclasses.dataclass(frozen=True)
class NewChild:
    sex: str
    traits: tuple[int, int, int]


def _event(store: Store, kind: str, payload: dict, participants, cause: int | None = None) -> int:
    return record_event(store, sim_time=store.sim_time, kind=kind, payload=payload,
                        participants=participants, cause_event_id=cause)


def _person(store: Store, npc_id: int):
    return store.conn.execute(
        "SELECT death_time, region_id, household_id, level FROM npc WHERE id = ?",
        (npc_id,)).fetchone()


def _within_reach_of(store: Store, region_id: int) -> int:
    """The towns whose notices people there see count as one place, named by the region over them."""
    return store.conn.execute("SELECT COALESCE(parent_id, id) FROM region WHERE id = ?",
                              (region_id,)).fetchone()[0]


def _alive(store: Store, npc_id: int) -> bool:
    row = _person(store, npc_id)
    return row is not None and row[0] is None


def _queue_review(store: Store, config: Config, npc_id: int, level: str) -> None:
    if store.scheduling == "event" and level == "background":
        return
    interval = config.review_interval_seconds[level]
    offset = draw_int(store.seed, npc_id, "first_review", store.sim_time, interval)
    scheduler.schedule(store, due_time=store.sim_time + 1 + offset, priority=scheduler.ROUTINE,
                       kind="routine", subject_id=npc_id)


def _add_child_or_adult(store: Store, config: Config, *, birth_time: int, sex: str,
                        region_id: int, household_id: int, traits) -> int:
    npc_id = people.insert_person(store, birth_time=birth_time, sex=sex, region_id=region_id,
                                  household_id=household_id, traits=traits)
    store.conn.execute(
        "INSERT INTO needs VALUES (?, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, ?)", (npc_id, store.sim_time))
    _queue_review(store, config, npc_id, "background")
    if store.scheduling == "event":
        processes.start(store, effective_config(store, config), npc_id)
    return npc_id


def create_person(store: Store, *, command_key: str, birth_time: int, sex: str, region_id: int,
                  household_id: int, traits: tuple[int, int, int],
                  config: Config | None = None) -> Result:
    def action():
        if population.counts(store).free < 1:
            return rejected("the living population cap has no free place", "W-006")
        npc_id = _add_child_or_adult(
            store, config or default_config(), birth_time=birth_time, sex=sex,
            region_id=region_id, household_id=household_id, traits=traits)
        population.move(store, living=1)
        return accepted(_event(store, "birth", {}, [(npc_id, "born")]), npc_id)

    return once(store, command_key, action)


def conceive(store: Store, *, command_key: str, gestating_id: int, other_id: int,
             expected: int, due_time: int) -> Result:
    def action():
        if gestating_id == other_id or not (_alive(store, gestating_id) and _alive(store, other_id)):
            return rejected("conception needs two different living people")
        if expected < 1 or due_time <= store.sim_time:
            return rejected("a pregnancy needs at least one child and a future due time")
        if population.counts(store).free < expected:
            return rejected("not enough free places for every expected child", "W-006")
        pregnancy_id = store.conn.execute(
            "INSERT INTO pregnancy (gestating_id, other_id, expected, due_time, status)"
            " VALUES (?, ?, ?, ?, 'active')",
            (gestating_id, other_id, expected, due_time)).lastrowid
        population.move(store, pregnancy=expected)
        scheduler.schedule(store, due_time=due_time, priority=scheduler.DEMOGRAPHIC,
                           kind="delivery", subject_id=pregnancy_id)
        event = _event(store, "conception", {"expected": expected},
                       [(gestating_id, "gestating"), (other_id, "other_parent")])
        return accepted(event, pregnancy_id)

    return once(store, command_key, action)


def deliver(store: Store, *, command_key: str, pregnancy_id: int, children: list[NewChild],
            config: Config | None = None) -> Result:
    def action():
        row = store.conn.execute(
            "SELECT gestating_id, other_id, expected, status FROM pregnancy WHERE id = ?",
            (pregnancy_id,)).fetchone()
        if row is None or row[3] != "active":
            return rejected("there is no active pregnancy to deliver")
        gestating_id, other_id, expected, _ = row
        if len(children) != expected:
            return rejected("the number of children must match the places reserved", "W-006")
        _, region_id, household_id, _ = _person(store, gestating_id)
        ids = []
        for child in children:
            child_id = _add_child_or_adult(
                store, config or default_config(), birth_time=store.sim_time, sex=child.sex,
                region_id=region_id, household_id=household_id, traits=child.traits)
            for parent_id in (gestating_id, other_id):
                people.add_family_edge(store, parent_id, child_id, "biological", store.sim_time)
            ids.append(child_id)
        store.conn.execute("UPDATE pregnancy SET status = 'delivered' WHERE id = ?",
                           (pregnancy_id,))
        population.move(store, living=expected, pregnancy=-expected)
        scheduler.cancel(store, "delivery", pregnancy_id)
        event = _event(store, "birth", {"pregnancy": pregnancy_id},
                       [(child_id, "born") for child_id in ids]
                       + [(gestating_id, "gestating"), (other_id, "other_parent")])
        reach = _within_reach_of(store, region_id)
        changed.tell(store, changed.Changed(
            born=tuple((child_id, store.sim_time, reach) for child_id in ids)))
        return accepted(event, *ids)

    return once(store, command_key, action)


def record_death(store: Store, *, command_key: str, npc_id: int, reversible: bool,
                 cause_event_id: int | None = None,
                 policy: RestorationPolicy = RestorationPolicy(),
                 config: Config | None = None) -> Result:
    def action():
        if not _alive(store, npc_id):
            return rejected("only a living person can die")
        now, settings = store.sim_time, config or default_config()
        if settings.journal_enabled:
            journal.record(store, "npc", npc_id, {"death_time": None})
        work = store.scheduling == "event" and hiring.WorkingLife(
            store, effective_config(store, settings).work, npc_id)
        store.conn.execute("UPDATE npc SET death_time = ? WHERE id = ?", (now, npc_id))
        scheduler.cancel(store, "routine", npc_id)
        if store.scheduling == "event":
            processes.pause(store, npc_id)
        event = _event(store, "death", {"reversible": reversible}, [(npc_id, "died")],
                       cause_event_id)
        vacancies, posts = work.end(event) if work else ((), ())
        born, region_id = store.conn.execute(
            "SELECT birth_time, region_id FROM npc WHERE id = ?", (npc_id,)).fetchone()
        changed.tell(store, changed.Changed(
            died=((npc_id, born, _within_reach_of(store, region_id)),),
            vacancies=tuple(vacancies), posts=tuple(posts)))
        catastrophe = store.conn.execute(
            "SELECT 1 FROM catastrophe WHERE event_id = ?", (cause_event_id,)).fetchone()
        window = policy.window(reversible=reversible, catastrophe=catastrophe is not None)
        if window:
            store.conn.execute("INSERT INTO restoration_hold VALUES (?, ?, ?, ?)",
                               (npc_id, event, now, now + window))
            # The hold is valid through now + window, so it expires just after.
            scheduler.schedule(store, due_time=now + window + 1, priority=scheduler.EXPIRY,
                               kind="hold_expiry", subject_id=npc_id)
        population.move(store, living=-1, restoration=1 if window else 0)
        status = "parent_dead" if window else "needs_canon_review"
        store.conn.execute(
            "UPDATE pregnancy SET status = ? WHERE gestating_id = ? AND status = 'active'",
            (status, npc_id))
        return accepted(event, npc_id)

    return once(store, command_key, action)


def mark_catastrophe(store: Store, *, command_key: str, event_id: int,
                     policy: RestorationPolicy = RestorationPolicy()) -> Result:
    """Set by the Engine from what happened, never from what anyone has learned."""
    def action():
        store.conn.execute("INSERT OR IGNORE INTO catastrophe VALUES (?, ?)",
                           (event_id, store.sim_time))
        holds = store.conn.execute(
            "SELECT h.npc_id, h.death_time FROM restoration_hold h"
            " JOIN event e ON e.id = h.death_event_id"
            " WHERE e.cause_event_id = ? AND h.expires_at >= ? ORDER BY h.npc_id",
            (event_id, store.sim_time)).fetchall()
        for npc_id, death_time in holds:
            expires_at = death_time + policy.catastrophe_seconds
            if expires_at <= store.sim_time:
                continue
            store.conn.execute("UPDATE restoration_hold SET expires_at = ? WHERE npc_id = ?",
                               (expires_at, npc_id))
            scheduler.cancel(store, "hold_expiry", npc_id)
            scheduler.schedule(store, due_time=expires_at + 1, priority=scheduler.EXPIRY,
                               kind="hold_expiry", subject_id=npc_id)
        return accepted(_event(store, "catastrophe_marked", {"event": event_id}, []))

    return once(store, command_key, action)


def restore_death(store: Store, *, command_key: str, npc_id: int,
                  config: Config | None = None) -> Result:
    """Slot and lifecycle only. Which powers may do this is checked in Stage 2."""
    def action():
        hold = store.conn.execute(
            "SELECT expires_at FROM restoration_hold WHERE npc_id = ?", (npc_id,)).fetchone()
        if hold is None or store.sim_time > hold[0]:
            return rejected("no place is held for restoring this person", "W-006")
        settings = config or default_config()
        death_time, _, _, level = _person(store, npc_id)
        level_since, updated_at = store.conn.execute(
            "SELECT n.level_since, needs.updated_at FROM npc n"
            " JOIN needs ON needs.npc_id = n.id WHERE n.id = ?", (npc_id,)).fetchone()
        if settings.journal_enabled:
            journal.record(store, "npc", npc_id,
                           {"death_time": death_time, "level_since": level_since})
            journal.record(store, "needs", npc_id, {"updated_at": updated_at})
        # Time spent dead is not time lived: move both clocks past it.
        dead = store.sim_time - death_time
        store.conn.execute(
            "UPDATE npc SET death_time = NULL, level_since = level_since + ? WHERE id = ?",
            (dead, npc_id))
        store.conn.execute(
            "UPDATE needs SET updated_at = updated_at + ? WHERE npc_id = ?", (dead, npc_id))
        store.conn.execute("DELETE FROM restoration_hold WHERE npc_id = ?", (npc_id,))
        scheduler.cancel(store, "hold_expiry", npc_id)
        population.move(store, living=1, restoration=-1)
        _queue_review(store, effective_config(store, settings), npc_id, level)
        if store.scheduling == "event":
            processes.resume(store, effective_config(store, settings), npc_id)
        for pregnancy_id, due_time in store.conn.execute(
                "SELECT id, due_time FROM pregnancy"
                " WHERE gestating_id = ? AND status = 'parent_dead'", (npc_id,)).fetchall():
            store.conn.execute("UPDATE pregnancy SET status = 'active' WHERE id = ?",
                               (pregnancy_id,))
            scheduler.cancel(store, "delivery", pregnancy_id)
            scheduler.schedule(store, due_time=max(due_time, store.sim_time + 1),
                               priority=scheduler.DEMOGRAPHIC, kind="delivery",
                               subject_id=pregnancy_id)
        return accepted(_event(store, "restoration", {}, [(npc_id, "restored")]), npc_id)

    return once(store, command_key, action)


def migrate(store: Store, *, command_key: str, npc_id: int, region_id: int) -> Result:
    def action():
        if not _alive(store, npc_id):
            return rejected("only a living person can move")
        store.conn.execute("UPDATE npc SET region_id = ? WHERE id = ?", (region_id, npc_id))
        event = _event(store, "migration", {"region": region_id}, [(npc_id, "migrant")])
        return accepted(event, npc_id)

    return once(store, command_key, action)
