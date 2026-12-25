"""The living cap (W-006): living + pregnancy slots + restoration holds <= cap."""
import dataclasses

from origin.engine.clock import DAY
from origin.store.db import Store


@dataclasses.dataclass(frozen=True)
class RestorationPolicy:
    """CONFIRMED initial windows (W-006); replaceable."""
    reversible_seconds: int = DAY
    catastrophe_seconds: int = 7 * DAY

    def window(self, *, reversible: bool, catastrophe: bool) -> int:
        if not reversible:
            return 0
        return self.catastrophe_seconds if catastrophe else self.reversible_seconds


@dataclasses.dataclass(frozen=True)
class Counts:
    living: int
    pregnancy_reserved: int
    restoration_reserved: int
    cap: int

    @property
    def free(self) -> int:
        return self.cap - self.living - self.pregnancy_reserved - self.restoration_reserved


def counts(store: Store) -> Counts:
    return Counts(*store.conn.execute(
        "SELECT living, pregnancy_reserved, restoration_reserved, cap FROM world").fetchone())


def move(store: Store, *, living: int = 0, pregnancy: int = 0, restoration: int = 0) -> None:
    """One statement, so the cap CHECK holds at every step."""
    store.conn.execute(
        "UPDATE world SET living = living + ?, pregnancy_reserved = pregnancy_reserved + ?,"
        " restoration_reserved = restoration_reserved + ?", (living, pregnancy, restoration))


def expire_hold(store: Store, npc_id: int) -> None:
    with store.transaction():
        removed = store.conn.execute(
            "DELETE FROM restoration_hold WHERE npc_id = ?", (npc_id,)).rowcount
        if not removed:
            return
        move(store, restoration=-1)
        # What becomes of this pregnancy is undecided: keep its slots and flag it.
        store.conn.execute(
            "UPDATE pregnancy SET status = 'needs_canon_review'"
            " WHERE gestating_id = ? AND status = 'parent_dead'", (npc_id,))


_CHECKS = {
    "living count differs from the living people": """
        SELECT 1 FROM world WHERE living != (SELECT COUNT(*) FROM npc WHERE death_time IS NULL)""",
    "pregnancy slots differ from undelivered pregnancies": """
        SELECT 1 FROM world WHERE pregnancy_reserved !=
            (SELECT COALESCE(SUM(expected), 0) FROM pregnancy WHERE status != 'delivered')""",
    "restoration slots differ from holds": """
        SELECT 1 FROM world WHERE restoration_reserved != (SELECT COUNT(*) FROM restoration_hold)""",
    "the cap is exceeded": """
        SELECT 1 FROM world
        WHERE living + pregnancy_reserved + restoration_reserved > cap""",
    "a person has more than one routine review": """
        SELECT 1 FROM queue WHERE kind = 'routine' GROUP BY subject_id HAVING COUNT(*) > 1""",
    "a dead person still has a routine review": """
        SELECT 1 FROM queue JOIN npc ON npc.id = queue.subject_id
        WHERE queue.kind = 'routine' AND npc.death_time IS NOT NULL""",
    "a person does not have three traits": """
        SELECT 1 FROM npc LEFT JOIN trait ON trait.npc_id = npc.id
        GROUP BY npc.id HAVING COUNT(trait.slot) != 3""",
    "a hold has no queued expiry": """
        SELECT 1 FROM restoration_hold h WHERE NOT EXISTS
            (SELECT 1 FROM queue WHERE kind = 'hold_expiry' AND subject_id = h.npc_id)""",
    "a hold belongs to a living person": """
        SELECT 1 FROM restoration_hold h JOIN npc ON npc.id = h.npc_id
        WHERE npc.death_time IS NULL""",
    "a biological parent is not older than their child": """
        SELECT 1 FROM family_edge e JOIN npc p ON p.id = e.from_id JOIN npc c ON c.id = e.to_id
        WHERE e.kind = 'biological' AND p.birth_time >= c.birth_time""",
}


_QUARTERLY = {
    "a living person has no routine review": """
        SELECT 1 FROM npc WHERE death_time IS NULL AND NOT EXISTS
            (SELECT 1 FROM queue WHERE kind = 'routine' AND subject_id = npc.id)""",
}
_EVENT_DRIVEN = {
    "a living person is missing a timer": """
        SELECT 1 FROM npc WHERE death_time IS NULL AND
            (SELECT COUNT(*) FROM process WHERE npc_id = npc.id AND next_due IS NOT NULL) != 2""",
    "a timer is overdue": """
        SELECT 1 FROM process JOIN world WHERE next_due < sim_time""",
    "a timer is stored in the queue as well": """
        SELECT 1 FROM queue WHERE kind = 'timer'""",
    "two timers hold one place in the order of work": """
        SELECT 1 FROM process WHERE next_due IS NOT NULL
        GROUP BY next_due, npc_id, place HAVING COUNT(*) > 1""",
    "a dead person has a running timer": """
        SELECT 1 FROM process p JOIN npc ON npc.id = p.npc_id
        WHERE p.next_due IS NOT NULL AND npc.death_time IS NOT NULL""",
    "a raised person has no periodic review": """
        SELECT 1 FROM npc WHERE death_time IS NULL AND level != 'background' AND NOT EXISTS
            (SELECT 1 FROM queue WHERE kind = 'routine' AND subject_id = npc.id)""",
    "a quiet person has a periodic review": """
        SELECT 1 FROM queue JOIN npc ON npc.id = queue.subject_id
        WHERE queue.kind = 'routine' AND npc.level = 'background'""",
}


def failed_checks(conn, scheduling: str) -> list[str]:
    checks = _CHECKS | (_EVENT_DRIVEN if scheduling == "event" else _QUARTERLY)
    return [problem for problem, query in checks.items()
            if conn.execute(query + " LIMIT 1").fetchone()]


def check_invariants(store: Store) -> list[str]:
    """Empty when the world is sound."""
    return failed_checks(store.conn, store.scheduling)
