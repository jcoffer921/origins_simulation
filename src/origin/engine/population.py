"""The living cap (W-006): living + pregnancy slots + restoration holds <= cap."""
import dataclasses

from origin.engine import changed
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
        changed.tell(store, changed.NOTHING)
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
# worker.state: 1 working, 2 looking. vacancy.state: 0 open, 1 choosing, 2 reserved.
# application.state: 1 offered, 3 accepted. See store/work.py.
_WORK = {
    "someone holds two posts": """
        SELECT 1 FROM post WHERE holder_id IS NOT NULL GROUP BY holder_id HAVING COUNT(*) > 1""",
    "a post and its holder's present job disagree": """
        SELECT 1 FROM post p LEFT JOIN job j ON j.npc_id = p.holder_id AND j.ended IS NULL
        WHERE p.holder_id IS NOT NULL AND (j.post_id IS NOT p.id
            OR j.workplace_id != p.workplace_id OR j.occupation != p.occupation)
        UNION ALL SELECT 1 FROM job j LEFT JOIN post p ON p.id = j.post_id
        WHERE j.ended IS NULL AND p.holder_id IS NOT j.npc_id""",
    "someone's standing and present job disagree": """
        SELECT 1 FROM worker w LEFT JOIN job j ON j.npc_id = w.npc_id AND j.ended IS NULL
        WHERE (w.state = 1) != (j.npc_id IS NOT NULL)
        UNION ALL SELECT 1 FROM job j LEFT JOIN worker w ON w.npc_id = j.npc_id
        WHERE j.ended IS NULL AND w.npc_id IS NULL""",
    "someone looks for work without a dated search, or the reverse": """
        SELECT 1 FROM worker w LEFT JOIN search s ON s.npc_id = w.npc_id AND s.ended IS NULL
        WHERE (w.state = 2) != (s.npc_id IS NOT NULL)""",
    "someone looking for work has no date to look again": """
        SELECT 1 FROM worker w WHERE w.state = 2 AND w.accepted IS NULL AND (SELECT COUNT(*)
            FROM queue WHERE kind = 'seek' AND subject_id = w.npc_id) != 1""",
    "an accepted job and its vacancy disagree": """
        SELECT 1 FROM worker w LEFT JOIN vacancy v ON v.id = w.accepted
        WHERE w.accepted IS NOT NULL AND (v.state IS NOT 2 OR v.holder_id IS NOT w.npc_id)
        UNION ALL SELECT 1 FROM vacancy v LEFT JOIN worker w ON w.npc_id = v.holder_id
        WHERE v.state = 2 AND w.accepted IS NOT v.id""",
    "a held or cut post is advertised, or a post is advertised twice": """
        SELECT 1 FROM vacancy v JOIN post p ON p.id = v.post_id WHERE v.state < 3
            AND (p.holder_id IS NOT NULL OR p.cut_at IS NOT NULL)
        UNION ALL SELECT 1 FROM vacancy WHERE state < 3 GROUP BY post_id HAVING COUNT(*) > 1""",
    "a vacancy has two offers out at once": """
        SELECT 1 FROM application WHERE state IN (1, 3) GROUP BY vacancy_id
        HAVING COUNT(*) > 1""",
    "applications outlive their round": """
        SELECT 1 FROM application a JOIN vacancy v ON v.id = a.vacancy_id WHERE v.state >= 3""",
    "someone at school or in training also stands in the job market": """
        SELECT 1 FROM education e JOIN worker w ON w.npc_id = e.npc_id WHERE e.ended IS NULL
        UNION ALL SELECT 1 FROM applicant a JOIN worker w ON w.npc_id = a.npc_id""",
    "someone retired before 60, or is retired without a date": """
        SELECT 1 FROM retirement r JOIN npc n ON n.id = r.npc_id
        WHERE r.retired_at < n.birth_time + 60 * 31557600 - 2 * 86400
        UNION ALL SELECT 1 FROM worker w WHERE w.state = 4
            AND NOT EXISTS (SELECT 1 FROM retirement r WHERE r.npc_id = w.npc_id)""",
    "a post outlives its end, or has one without a reason": """
        SELECT 1 FROM post JOIN world WHERE (holder_id IS NOT NULL AND cut_at <= sim_time)
            OR (cut_at IS NULL) != (cut_why IS NULL)""",
    "someone with notice has no dated end of the job": """
        SELECT 1 FROM post WHERE holder_id IS NOT NULL AND cut_at IS NOT NULL AND NOT EXISTS
            (SELECT 1 FROM queue WHERE kind = 'job_end' AND subject_id = holder_id)""",
    "a closing workplace has a post without an end": """
        SELECT 1 FROM post p JOIN workplace w ON w.id = p.workplace_id
        WHERE w.closing_at IS NOT NULL AND (p.cut_at IS NULL OR p.cut_at > w.closing_at)""",
    "an open workplace has no date for its next review, or a closing one has": """
        SELECT 1 FROM workplace w JOIN workplace_level l ON l.workplace_id = w.id
        WHERE (w.closing_at IS NULL) != ((SELECT COUNT(*) FROM queue
            WHERE kind = 'workplace_review' AND subject_id = w.id) = 1)""",
    "someone was hired without the requirements": """
        SELECT 1 FROM job j LEFT JOIN proficiency s ON s.npc_id = j.npc_id
            AND s.occupation = j.occupation JOIN post p ON p.id = j.post_id
        WHERE j.started >= 0 AND p.grade > 0
            AND COALESCE(s.worked, 0) < (CASE p.grade WHEN 1 THEN 2 ELSE 6 END) * 31557600""",
}


_HOURS = {
    "a post has no hours in a world that saves them": """
        SELECT 1 FROM post WHERE EXISTS (SELECT 1 FROM service)
            AND id NOT IN (SELECT post_id FROM post_shift)""",
}


def failed_checks(conn, scheduling: str) -> list[str]:
    checks = _CHECKS | (_EVENT_DRIVEN | _WORK if scheduling == "event" else _QUARTERLY)
    if conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'post_shift'").fetchone():
        checks |= _HOURS  # a save from before schema 12 has no place for them
    return [problem for problem, query in checks.items()
            if conn.execute(query + " LIMIT 1").fetchone()]


def check_invariants(store: Store) -> list[str]:
    """Empty when the world is sound."""
    return failed_checks(store.conn, store.scheduling)
