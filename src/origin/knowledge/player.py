"""The well-informed neighbour (Stage 1A design 6.2).

Everything a player page shows is built here, from allow-lists. A kind without a rule
is invisible, payloads are never passed through, and event ids never leave, in any form:
their gaps would show that hidden events exist. An event's key is made only from what the
page already shows. People and posts go by their public numbers (numbers.py). Everything here is
asked by the internal number, and no answer holds one. This is the Stage 1A observer only. Origin's own
knowledge will be a different viewer.
"""
import dataclasses
import hashlib
import json
import pathlib
import sqlite3

from origin.engine import calendar, shifts
from origin.engine.education import high_school_day
from origin.engine.occupations import GRADE_YEARS, GRADES, OCCUPATIONS, pay, studied, study
from origin.knowledge import asking
from origin.knowledge.looks import Looks
from origin.knowledge.numbers import Numbers
from origin.store import encounters
from origin.store.db import check_current
from origin.store.work import DIED, LOST, STOPPED
from origin.text import plain
from origin.world import lines

UNKNOWN = "Reason unknown"
NOT_MODELLED = "Not yet modelled"
NOT_RECORDED = "Not recorded for past dates"
# For anyone whose present job is not public. It never says that there is none.
NOT_KNOWN = "Not known"
CLOSED_NOTICES_DAYS = 30
PARENTS = ("biological", "adoptive")  # the links that make two children siblings
AGE_GROUPS = {"child": (0, 17), "adult": (18, 64), "older": (65, 200)}
DEATH_CAUSES = ("old age", "illness", "injury", "unknown")
# kind -> what may explain it: None (never), "public" (any public earlier event),
# "death" (only a death), "itself" (the illness or injury), "cause" (broad death cause).
RULES = {
    "birth": None, "partnership": None, "partnership_end": None, "restoration": None,
    "death": "cause",
    "school_start": "public", "high_school_start": "public", "school_finish": "public", "school_leave": "public",
    "training_start": "public", "training_finish": "public", "training_leave": "public",
    "hiring": "public", "grade": None, "left_job": "public", "job_loss": "public",
    "retirement": "public", "move": "public", "migration": "public",
    "illness": "itself", "injury": "itself",
    "adoption": "death", "carer_change": "death",
    "closure": None, "workplace_opened": None,
}
# Small moments, in the same form: read on a person's own page and in the summary of bookmarks,
# never in the news and never as the cause of anything. None exists yet (M3 brings them).
SMALL_MOMENTS: dict[str, str | None] = {}
# Of a workplace, not of a person. Whoever works there reads it too, but the event names nobody.
OF_A_WORKPLACE = {"closure", "workplace_opened"}
# CONFIRMED: only these say that the reason is unknown, because a reader would ask why. A public
# cause is linked for any kind, and a missing or private one is never told apart from the other.
SURPRISING = {"left_job", "job_loss", "school_leave", "training_leave", "move", "migration",
              "adoption", "carer_change"}
# kind -> {role as recorded: how the page puts it}. Anyone recorded in another role is not named,
# and their own page does not show the event.
_OWN, _RAISED = {"subject": "subject"}, {"adopted": "child", "carer": "carer"}
_COUPLE = {"partner": "partner"}
ROLES = {kind: _OWN for kind in RULES} | {
    "birth": {"born": "child", "parent": "parent", "gestating": "parent", "other_parent": "parent"},
    "adoption": _RAISED, "carer_change": _RAISED, "partnership": _COUPLE,
    "partnership_end": _COUPLE, "death": {"died": "died"}, "restoration": {"restored": "restored"},
    "migration": {"migrant": "mover"}, "closure": {}, "workplace_opened": {}}
_FIRST = ("left_job", "job_loss", "school_finish", "school_leave")  # before what begins on the same day


def open_read(path: pathlib.Path) -> sqlite3.Connection:
    """Read-only and one snapshot, so looking can never change or half-see the world."""
    check_current(path)
    conn = sqlite3.connect(f"{pathlib.Path(path).resolve().as_uri()}?mode=ro", uri=True,
                           isolation_level=None)
    conn.execute("BEGIN")
    return conn


def made_before(path: pathlib.Path) -> str | None:
    """What a world was made without: "work", "school" in worlds of the first step of M2B, or
    "demand" in those of part 1 of step A. "closures": by an earlier rule for closed workplaces.
    "high school": before high school and promotions, in part 2 of step A. "college": when it
    was still open to people who had dropped out of high school.
    This also reads one that this version refuses to open. Nothing is written beside it."""
    try:
        conn = sqlite3.connect(
            f"{pathlib.Path(path).resolve().as_uri()}?mode=ro&immutable=1", uri=True)
        try:
            conn.execute("SELECT 1 FROM world").fetchone()  # an error here: not a world at all
            tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master")}
            if "workplace" not in tables or not conn.execute(
                    "SELECT 1 FROM workplace LIMIT 1").fetchone():
                return "work"
            rules, scheduling = conn.execute(
                "SELECT rules_version, scheduling FROM world_policy").fetchone()
            return {3: "school", 4: "demand", 5: "closures",
                    6: "high school", 7: "college"}.get(rules) if scheduling == "event" else None
        finally:
            conn.close()
    except sqlite3.DatabaseError:
        return None


def _rule(kind: str) -> str | None:
    return RULES[kind] if kind in RULES else SMALL_MOMENTS[kind]


_NEVER = 1 << 60  # later than any time


def _day(time: int) -> str:
    """All that a page ever tells of when something happened."""
    return calendar.to_date(time).isoformat()


def _address(*content) -> str:
    return hashlib.blake2b(json.dumps(content).encode(), digest_size=8).hexdigest()


class PlayerView:
    def __init__(self, conn: sqlite3.Connection, as_of: int | None = None):
        self.conn = conn
        self.seed, self.now = conn.execute("SELECT seed, sim_time FROM world").fetchone()
        self.as_of = self.now if as_of is None else min(as_of, self.now)
        # Worlds made before these words keep the ones they had (CONFIRMED, 2026-12-28).
        self._steps_down = conn.execute(
            "SELECT 1 FROM world_policy WHERE rules_version >= 10").fetchone() is not None
        # Which recipe made it: the pictures of its towns follow from that.
        self.preset, = conn.execute("SELECT preset_version FROM world_policy").fetchone()
        self.working_lives = conn.execute("SELECT 1 FROM workplace LIMIT 1").fetchone() is not None
        self.numbers = Numbers(conn.execute("SELECT save_id FROM save_identity").fetchone()[0])
        self._began = self._last_advance_began()
        self._named: dict[int, list[tuple[int, str]]] = {}
        self._looks = Looks(conn, self.seed)
        self.social_life, self.example = encounters.has_social_life(conn)
        # Whether anybody here spends time with others of their own accord (schema 16).
        self.has_meetings = conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'meeting'").fetchone() is not None
        # Whether arguments in this world have a subject: a rule saved when it was made.
        self.has_subjects = conn.execute("SELECT json_type(settings, '$.social.subjects')"
                                         " FROM world_policy").fetchone()[0] == "object"

    # Events

    def _public_from(self, event_id: int, kind: str, sim_time: int) -> int | None:
        """When the neighbour could first know of this event, or None if not yet."""
        if kind not in RULES and kind not in SMALL_MOMENTS:
            return None
        if _rule(kind) == "itself":
            row = self.conn.execute(
                "SELECT public_from FROM disclosure WHERE event_id = ? AND fact = 'event'",
                (event_id,)).fetchone()
            sim_time = None if row is None else row[0]
        return sim_time if sim_time is not None and sim_time <= self.as_of else None

    def _load(self, event_ids) -> None:
        """Read who took part in all these events, and in their causes, at once. The save has no
        index for that, so each reading goes through everyone's history."""
        ids = json.dumps(sorted(event_ids))
        causes = self.conn.execute(
            "SELECT cause_event_id FROM event WHERE id IN (SELECT value FROM json_each(?))"
            " AND cause_event_id IS NOT NULL UNION SELECT cause_event_id FROM event_link"
            " WHERE event_id IN (SELECT value FROM json_each(?))", (ids, ids)).fetchall()
        missing = {*event_ids, *(row[0] for row in causes)} - self._named.keys()
        if not missing:
            return
        self._named.update((event_id, []) for event_id in missing)
        ids = json.dumps(sorted(missing))
        kinds = dict(self.conn.execute(
            "SELECT id, kind FROM event WHERE id IN (SELECT value FROM json_each(?))", (ids,)))
        for event_id, npc_id, role in self.conn.execute(
                "SELECT event_id, npc_id, role FROM event_participant WHERE event_id IN"
                " (SELECT value FROM json_each(?))", (ids,)):
            if shown := ROLES.get(kinds[event_id], {}).get(role):
                self._named[event_id].append((npc_id, shown))

    def _people(self, event_id: int) -> list[tuple[int, str]]:
        """Who the event names publicly, as the page shows them."""
        self._load([event_id])
        return sorted(self._named[event_id])

    def _shown(self, event_id: int) -> list[tuple[int, str]]:
        """The same by their public numbers, as an address or an order may use them."""
        return sorted((self.numbers.person(npc_id), role) for npc_id, role in self._people(event_id))

    def _key(self, event_id: int, kind: str, when: int) -> str:
        """Built from public content alone, so hidden events cannot show through it, and from the
        date alone, so the time of day cannot either. Identical public events are numbered among themselves, in the order they became
        public, so publishing another never changes a key already given out."""
        if kind in OF_A_WORKPLACE:
            payload, = self.conn.execute("SELECT payload FROM event WHERE id = ?",
                                         (event_id,)).fetchone()
            return _address(kind, _day(when), self._of_workplace(json.loads(payload)))
        people = self._people(event_id)
        order = self._order(event_id, kind)
        twins = self.conn.execute(
            "SELECT DISTINCT e.id, e.sim_time FROM event_participant p JOIN event e"
            " ON e.id = p.event_id WHERE p.npc_id = ? AND e.kind = ? AND e.id != ?",
            (people[0][0] if people else None, kind, event_id)).fetchall()
        number = sum((since := self._public_from(other, kind, at)) is not None
                     and _day(since) == _day(when) and self._order(other, kind) < order and self._people(other) == people
                     for other, at in twins)
        return _address(kind, _day(when), self._shown(event_id), number)

    def _order(self, event_id: int, kind: str) -> int:
        """Where a public event stands in the order of publication."""
        if _rule(kind) != "itself":  # public from the moment it was recorded
            return event_id
        row = self.conn.execute("SELECT seq FROM disclosure_order WHERE event_id = ?"
                                " AND fact = 'event'", (event_id,)).fetchone()
        return row[0] if row else 0

    def _connection_public(self, event_id: int, cause_id: int) -> bool:
        """Whether it has been made public that this cause contributed to this event."""
        return self.conn.execute(
            "SELECT 1 FROM disclosure WHERE event_id = ? AND fact = ? AND public_from <= ?",
            (event_id, f"cause:{cause_id}", self.as_of)).fetchone() is not None

    def _causes(self, event_id: int, first: int | None, before: int) -> list[tuple]:
        """(public date, key, kind, payload) of causes the viewer may connect to an effect. A
        small moment is never one: the effect then reads as if it had no public cause.
        One already public by the effect's date may be. One published later shows that
        something still private already existed then, so the connection itself must have
        been made public too."""
        found = []
        for cause_id, kind, sim_time, payload in self.conn.execute(
                "SELECT id, kind, sim_time, payload FROM event WHERE id = ? OR id IN"
                " (SELECT cause_event_id FROM event_link WHERE event_id = ?)",
                (first, event_id)).fetchall():
            when = self._public_from(cause_id, kind, sim_time) if kind in RULES else None
            if when is not None and (
                    when <= before or self._connection_public(event_id, cause_id)):
                found.append((when, self._key(cause_id, kind, when), kind, payload))
        return sorted(found, key=lambda cause: (_day(cause[0]), cause[1]))

    def _explain(self, event_id, kind, payload, first, when) -> tuple[str | None, str | None]:
        """(reason text, key of the public event that explains it)."""
        rule = _rule(kind)
        if rule == "cause":
            cause = payload.get("cause")
            text = f"Cause: {cause if cause in DEATH_CAUSES else 'unknown'}"
            for since, key, other, details in self._causes(event_id, first, when):
                # Stage 1A design 6.2: a death names only an illness that was already public.
                if cause == "illness" and other == "illness" and since <= when:
                    return f"{text} ({json.loads(details).get('name')})", key
            return text, None
        if rule in ("public", "death"):
            for _, key, other, _details in self._causes(event_id, first, when):
                if rule == "public" or other == "death":
                    return None, key
            return UNKNOWN if kind in SURPRISING else None, None
        return None, None

    def _workplace(self, workplace_id: int) -> str:
        return self.conn.execute("SELECT name FROM workplace WHERE id = ?",
                                 (workplace_id,)).fetchone()[0]

    def _of_workplace(self, payload: dict) -> str:
        """Its name, and the day it closes if that has been announced."""
        closes = payload.get("closes")
        return self._workplace(payload["workplace"]) + (
            "" if closes is None else f", on {calendar.to_date(closes).isoformat()}")

    @staticmethod
    def _high_school(started: int) -> int:
        return high_school_day(calendar.to_date(started).year) * 86_400

    def _records(self, npc_id: int) -> list[tuple[int, str, str | None]]:
        """(date, kind, detail) of the public dates in the short rows of school, work and
        retirement, up to the viewed date. A job left for another reads exactly like one left
        for nothing: what followed, if anything, is a hiring of its own."""
        found = []
        for started, occupation, ended, completed in self.conn.execute(
                "SELECT started, occupation, ended, completed FROM education WHERE npc_id = ?",
                (npc_id,)):
            stage = "training" if occupation else "school"
            name = study(occupation) if occupation else None
            if not occupation:
                ninth = self._high_school(started)
                if ended is None or ended > ninth:
                    found.append((ninth, "high_school_start", None))
            found.append((started, f"{stage}_start", name))
            if ended is not None:
                found.append((ended, f"{stage}_{'finish' if completed else 'leave'}", name))
        retired = set()
        for started, place, occupation, grade, experienced, senior, ended, why in (
                self.conn.execute("SELECT started, workplace_id, occupation, grade,"
                                  " experienced_at, senior_at, ended, why FROM job"
                                  " WHERE npc_id = ?", (npc_id,)).fetchall()):
            place, work = self._workplace(place), OCCUPATIONS[occupation].name
            found.append((started, "hiring", f"{work} ({GRADES[grade]}), {place}"))
            found += [(at, "grade", f"{work} ({GRADES[number]}), {place}") for number, at in (
                (1, experienced), (2, senior)) if at is not None]
            if ended is not None:
                if why == DIED:
                    continue  # nobody left a job: their death says it
                kind = {LOST: "job_loss", STOPPED: "retirement"}.get(why, "left_job")
                if kind == "retirement":
                    retired.add(ended)
                found.append((ended, kind, place))
        found += [(at, "retirement", None) for at, in self.conn.execute(
            "SELECT retired_at FROM retirement WHERE npc_id = ?", (npc_id,)) if at not in retired]
        return [record for record in found if record[0] <= self.as_of]

    def _moves(self, npc_id: int) -> tuple[dict[int, tuple[str, str]], set[int]]:
        """({when a post began: (the kind of change, what to call it)}, {when the one before it
        ended}), for someone who left a post and began another on the same day. At the same
        workplace that is one change to a reader. Elsewhere only a step down is named: a lower
        grade than they had reached in the same occupation. Only a job shown as left counts, never
        one lost or retired from, and whether the next was arranged first is not told."""
        began, ended = {}, set()
        rows = self.conn.execute(
            "SELECT started, workplace_id, occupation, grade, ended, why, experienced_at, senior_at"
            " FROM job WHERE npc_id = ? AND started <= ? ORDER BY started",
            (npc_id, self.as_of)).fetchall()
        for (_, place, work, hired, left, why, experienced, senior), (
                start, following, new, grade, *_) in zip(rows, rows[1:]):
            reached = max(hired, 0 if experienced is None else 1, 0 if senior is None else 2)
            down = self._steps_down and new == work and grade < reached
            if ((place == following or down) and why not in (LOST, STOPPED)
                    and calendar.to_date(left) == calendar.to_date(start)):
                post = f"{'an' if GRADES[grade][0] in 'aeiou' else 'a'} {GRADES[grade]} post"
                if new != work:
                    post += f" as {OCCUPATIONS[new].name.lower()}"
                began[start] = ("step_down" if down else "new_post",
                                f"{post} at {self._workplace(following)}")
                if place == following:
                    ended.add(left)
        return began, ended

    def _item(self, event_id: int, kind: str, when: int, payload: str, first: int | None,
              detail: str | None, moved: tuple[str, str] | None = None) -> dict:
        payload = json.loads(payload)
        reason, cause = self._explain(event_id, kind, payload, first, when)
        if moved:
            detail = moved[1]
        if kind in OF_A_WORKPLACE:
            detail = self._of_workplace(payload)
        return {"key": self._key(event_id, kind, when), "kind": moved[0] if moved else kind,
                "date": calendar.to_date(when).isoformat(), "reason": reason, "cause": cause,
                "detail": payload.get("name") if _rule(kind) == "itself" else detail,
                "people": sorted(
                    ({"id": self.numbers.person(i), "name": self._name(i), "role": role}
                     for i, role in self._people(event_id)),
                    key=lambda p: (p["role"] != "child", p["name"], p["id"]))}

    def timeline(self, npc_id: int, after: int | None = None) -> list[dict]:
        """Oldest first. With `after`, only what became public later than that moment."""
        born = self.conn.execute("SELECT birth_time FROM npc WHERE id = ? AND birth_time <= ?",
                                 (npc_id, self.as_of)).fetchone()
        if born is None:
            return []
        began, ended = self._moves(npc_id)
        records = {(at, kind): detail for at, kind, detail in self._records(npc_id)
                   if not (kind == "left_job" and at in ended)}
        rows = self.conn.execute(
            "SELECT DISTINCT e.id, e.kind, e.sim_time, e.payload, e.cause_event_id, p.role"
            " FROM event_participant p JOIN event e ON e.id = p.event_id WHERE p.npc_id = ?",
            (npc_id,)).fetchall()
        # Each event once, whatever part they had in it, if it is one that a page may tell.
        rows = {row[0]: row[:5] for row in rows if row[5] in ROLES.get(row[1], ())
                or (row[5] == "staff" and row[1] in OF_A_WORKPLACE)}.values()
        public = [(row, when) for row in rows
                  if (when := self._public_from(row[0], row[1], row[2])) is not None
                  and not (row[1] == "left_job" and row[2] in ended)]
        self._load([row[0] for row, when in public if after is None or when > after])
        shown = []
        for (event_id, kind, sim_time, payload, first), when in public:
            detail = records.pop((sim_time, kind), None)  # shown once, with its event
            if after is None or when > after:
                shown.append(self._item(event_id, kind, when, payload, first, detail,
                                        began.get(when) if kind == "hiring" else None)
                             | {"age": calendar.age(born[0], when)})
        for (at, kind), detail in records.items():
            if after is not None and at <= after:
                continue
            if kind == "hiring" and at in began:
                kind, detail = began[at]
            shown.append({
                "key": _address(kind, _day(at), [[self.numbers.person(npc_id), "subject"]], detail),
                "kind": kind, "date": _day(at),
                "reason": UNKNOWN if kind in SURPRISING else None, "cause": None,
                "detail": detail, "age": calendar.age(born[0], at),
                "people": [{"id": self.numbers.person(npc_id), "name": self._name(npc_id),
                            "role": "subject"}]})
        # Same-day order comes from public content too, never from creation order.
        return sorted(shown, key=lambda item: (item["date"], item["kind"] not in _FIRST,
                                               item["kind"], item["key"]))

    def _last_advance_began(self) -> int | None:
        """When the viewer's latest run began. Resuming one continues it, so it still counts
        from where it was first begun. None on a past date, and before any run."""
        row = self.conn.execute(
            "SELECT json_extract(result, '$.target') AS target FROM command_record"
            " WHERE target IS NOT NULL ORDER BY rowid DESC LIMIT 1").fetchone()
        if row is None or self.as_of != self.now:
            return None
        return self.conn.execute("SELECT MIN(json_extract(result, '$.from')) FROM command_record"
                                 " WHERE json_extract(result, '$.target') = ?", row).fetchone()[0]

    def last_advance(self) -> dict | None:
        return None if self._began is None else {
            "from": calendar.to_date(self._began).isoformat(),
            "to": calendar.to_date(self.now).isoformat()}

    def since_last_advance(self, npc_ids: list[int]) -> dict[int, list[dict]] | None:
        """What became public about each during the latest run, or None if there was none."""
        if self._began is None:
            return None
        self._load([event_id for npc_id in npc_ids for event_id, kind, sim_time in
                    self.conn.execute("SELECT DISTINCT e.id, e.kind, e.sim_time FROM"
                                      " event_participant p JOIN event e ON e.id = p.event_id"
                                      " WHERE p.npc_id = ?", (npc_id,)).fetchall()
                    if (self._public_from(event_id, kind, sim_time) or self._began) > self._began])
        return {npc_id: self.timeline(npc_id, self._began) for npc_id in npc_ids}

    def _first_after(self, time: int) -> int:
        """The id of the first event later than `time`, which is 0 or more. Everything before
        the start is recorded first and the rest in order, so halving finds it."""
        low, high = 1, (self.conn.execute("SELECT MAX(id) FROM event").fetchone()[0] or 0) + 1
        while low < high:
            middle = (low + high) // 2
            at = self.conn.execute("SELECT sim_time FROM event WHERE id >= ? ORDER BY id LIMIT 1",
                                   (middle,)).fetchone()[0]
            low, high = (low, middle) if at > time else (middle + 1, high)
        return low

    def recent(self, limit: int = 10) -> list[dict]:
        """The newest public events since the world began, newest first. No small moment is ever
        among them. Hidden events change
        neither the list nor its order."""
        if self.as_of <= 0:
            return []
        kinds = sorted(kind for kind, rule in RULES.items() if rule != "itself")
        found = [(calendar.to_date(when), *row, when) for *row, when in self.conn.execute(
            "SELECT e.id, e.kind, e.payload, e.cause_event_id, d.public_from FROM disclosure d"
            " JOIN event e ON e.id = d.event_id WHERE d.fact = 'event'"
            " AND d.public_from > 0 AND d.public_from <= ?", (self.as_of,))
            if RULES.get(row[1]) == "itself"]
        taken = 0
        for *row, when in self.conn.execute(
                "SELECT id, kind, payload, cause_event_id, sim_time FROM event"
                f" WHERE id >= ? AND id < ? AND kind IN ({', '.join('?' * len(kinds))})"
                " ORDER BY id DESC",
                (self._first_after(0), self._first_after(self.as_of), *kinds)):
            day = calendar.to_date(when)
            if taken >= limit and day != found[-1][0]:
                break  # the last day is read whole, so its order can be a public one
            found.append((day, *row, when))
            taken += row[1] != "left_job"  # it may turn out to be half of one change
        self._load([event[1] for event in found])
        moves = {npc_id: self._moves(npc_id) for npc_id in {
            npc_id for event in found if event[2] in ("left_job", "hiring")
            for npc_id, _ in self._people(event[1])}}
        found = [event for event in found if event[2] != "left_job" or not any(
            event[-1] in moves[npc_id][1] for npc_id, _ in self._people(event[1]))]
        # Twins with nothing public between them keep the order they were published in.
        found.sort(key=lambda e: (e[0], e[2] not in _FIRST, e[2], self._shown(e[1]),
                                  self._order(e[1], e[2])), reverse=True)
        shown = []
        for _, event_id, kind, payload, first, when in found[:limit]:
            details = {detail for npc_id, _ in self._people(event_id)
                       for at, what, detail in self._records(npc_id) if (at, what) == (when, kind)}
            moved = next((moves[npc_id][0].get(when) for npc_id, _ in self._people(event_id)),
                         None) if kind == "hiring" else None
            shown.append(self._item(event_id, kind, when, payload, first,
                                    min(details - {None}, default=None), moved))
        return shown

    def _school_and_job(self, npc_id: int) -> dict:
        if not self.working_lives:
            return {"school": NOT_MODELLED, "job": NOT_MODELLED}
        school, job = "Not started", NOT_KNOWN
        for started, occupation, ended, completed in self.conn.execute(
                "SELECT started, occupation, ended, completed FROM education WHERE npc_id = ?"
                " AND started <= ? ORDER BY started", (npc_id, self.as_of)):
            over = ended is not None and ended <= self.as_of
            if not occupation:
                school = (("Graduated high school" if completed else "Dropped out of high school")
                          if over else "In high school" if self._high_school(started) <= self.as_of
                          else "At school")
            else:
                what = study(occupation)
                school = studied(what, completed) if over else f"In {what}"
        row = self.conn.execute(
            "SELECT occupation, grade, experienced_at, senior_at, workplace_id FROM job"
            " WHERE npc_id = ? AND started <= ? AND (ended IS NULL OR ended > ?)",
            (npc_id, self.as_of, self.as_of)).fetchone()
        if row:
            occupation, grade, experienced, senior, place = row
            for number, at in ((1, experienced), (2, senior)):
                if at is not None and at <= self.as_of:
                    grade = number
            job = f"{OCCUPATIONS[occupation].name} ({GRADES[grade]}), {self._workplace(place)}"
        return {"school": school, "job": job}

    def notices(self, settlement: str | None = None, after: int = 0, limit: int = 50) -> dict:
        """Public vacancy notices, with those whose deadline was in the last 30 days. Only what
        was printed on them: never whether anyone applied, was offered the post or took it, and
        never that the post was cut. An announced closure is public, so it may be told."""
        today = self.as_of // 86_400
        self.conn.create_function("public_post", 1, self.numbers.post, deterministic=True)
        rows = self.conn.execute(
            "SELECT p.id, v.opening, w.name, r.name, p.occupation, p.grade, v.opened_at,"
            " v.closes_at, c.id IS NOT NULL FROM vacancy v"
            " JOIN post p ON p.id = v.post_id JOIN workplace w ON w.id = p.workplace_id"
            " JOIN region r ON r.id = w.region_id LEFT JOIN event c ON c.id = p.cut_event"
            " AND c.kind = 'closure' AND c.sim_time <= MIN(?, v.closes_at)"
            " WHERE v.opened_at <= ? AND v.closes_at >= ? AND (? IS NULL OR r.name = ?)"
            " ORDER BY v.closes_at / 86400 DESC, public_post(p.id), v.opening LIMIT ? OFFSET ?",
            (self.as_of, self.as_of, (today - CLOSED_NOTICES_DAYS + 1) * 86_400, settlement,
             settlement, limit + 1, after)).fetchall()
        found, schedules = [], shifts.read_rules(self.conn)
        for post, opening, place, town, occupation, grade, opened, closes, closing in rows[:limit]:
            work = OCCUPATIONS[occupation]
            needs = [f"qualified as {work.name.lower()}"] if work.training else []
            needs += [f"{GRADE_YEARS[grade]} years in the occupation"] if grade else []
            found.append({
                "number": f"{self.numbers.post(post)}-{opening}", "workplace": place, "settlement": town,
                "occupation": work.name, "grade": GRADES[grade],
                "requirements": " and ".join(needs) or "none",
                "pay": f"band {pay(occupation, grade)} of 5",
                "opened": _day(opened), "apply_by": _day(closes),
                "past": closes // 86_400 <= today,
                "note": "This workplace is closing" if closing else None}
                | (self._hours(schedules, occupation, post, opened) if schedules else {}))
        return {"notices": found, "next": after + limit if len(rows) > limit else None}

    def _hours(self, schedules: dict, occupation: int, post: int, opened: int) -> dict:
        """As printed on the notice: those the post had when it was advertised."""
        row = self.conn.execute(
            "SELECT pattern, turn, call_week FROM post_shift WHERE post_id = ? AND from_at <= ?"
            " ORDER BY from_at DESC LIMIT 1", (post, max(0, opened))).fetchone()
        return {"hours": shifts.words(schedules, occupation, *row)} if row else {}

    # Small moments: what two people did where others could see it. They are kept apart from events,
    # so nothing else here can read them, and they are never news, a count or a reason for anything.

    def small_moments(self, npc_id: int, after: int | None = None,
                      answered: frozenset = frozenset()) -> list[dict]:
        """Oldest first: the date, the line as others would tell it, and where. The same for both
        people, except that each goes by first name on their own page. Nothing says why, how they
        know each other, or that a line was chosen. `ask` is where an argument or apology can be
        asked about, whether it still can, and whether the player has an answer. `answered` are the
        moments of the player's file."""
        if not self.social_life:
            return []
        born, = self.conn.execute("SELECT birth_time FROM npc WHERE id = ?", (npc_id,)).fetchone()
        seen = self.seen(npc_id, after)
        talks = asking.talks(self, seen)
        found = []
        for one in seen:
            if after is not None and one.at <= after:
                continue
            item = {"date": _day(one.at), "age": calendar.age(born, one.at), **self.told(npc_id, one)}
            if talk := talks.get(one.encounter_id):
                item["ask"] = {"person": talk.person, "key": talk.address, "open": talk.open,
                               "answered": talk.key in answered}
            found.append(item)
        found += [{"date": _day(at), "age": calendar.age(born, at), "where": [], "pieces": self._ate(npc_id, other, place)}
                  for at, other, place in self._meals(npc_id) if after is None or at > after]
        # By what is shown alone, so that nothing tells which of two on one day came first. Only
        # identical ones are numbered as they happened (CONFIRMED, 2026-12-28).
        return sorted(found[::-1], key=lambda item: (item["date"], json.dumps(item["pieces"]),
                                                     json.dumps(item["where"])))

    def _meals(self, npc_id: int) -> list[tuple[int, int, str]]:
        """(when, with whom, where) of every first meeting at a place where others could see it. Who had asked whom, and
        that somebody declined, is never told."""
        if not (self.social_life and self.has_meetings):
            return []
        found = []
        for encounter_id, _ in encounters.of_person(self.conn, npc_id):
            row = self.conn.execute(
                "SELECT e.at, s.npc_id, w.name FROM meeting m JOIN encounter e ON e.id = m.encounter_id JOIN workplace w ON w.id = m.place"
                " JOIN encounter_side s ON s.encounter_id = e.id AND s.npc_id <> ? WHERE m.encounter_id = ?", (npc_id, encounter_id)).fetchone()
            if row and row[0] <= self.as_of:
                found.append(row)
        return found

    def _ate(self, own: int, other: int, place: str) -> list:
        """The approved plain fact (M3 design, section 1), with the two by name, so that nothing tells who asked."""
        one, two = sorted((self.person(own), self.person(other)), key=lambda person: (
            plain(person.family), plain(person.given), self.numbers.person(person.id)))
        own = own if one.given != two.given else None
        return [{"id": self.numbers.person(one.id), "name": one.called(own)}, " and ",
                {"id": self.numbers.person(two.id), "name": two.called(own)}, f" ate together at {place}."]

    def together(self, npc_id: int) -> list[dict]:
        """Whom this person is or was often seen with: regular meetings where others can see them, once they have lasted three
        months. By name. Never why one stopped, and nothing about meetings at home."""
        if not (self.social_life and self.has_meetings):
            return []
        routines: dict[int, list[tuple]] = {}
        for other, since, until in self.conn.execute(
                "SELECT b.npc_id, MAX(a.joined, b.joined), MIN(IFNULL(a.left_at, ?2), IFNULL(b.left_at, ?2)) FROM regular_member a JOIN"
                " regular_member b ON b.regular_id = a.regular_id AND b.npc_id <> a.npc_id JOIN regular r ON r.id = a.regular_id"
                " WHERE a.npc_id = ?1 AND r.place IS NOT NULL", (npc_id, _NEVER)):
            if since < until and calendar.add_months(since, 3) <= min(until, self.as_of):
                routines.setdefault(other, []).append((since, until))
        seen: dict[int, int] = {}  # the newest time they were recorded together
        if any(all(until <= self.as_of for _, until in those) for those in routines.values()):
            for at, other, _ in self._meals(npc_id):
                seen[other] = max(at, seen.get(other, at))
            for one in self.seen(npc_id):
                for other, in self.conn.execute("SELECT npc_id FROM encounter_side WHERE encounter_id = ? AND role < 2", (one.encounter_id,)):
                    seen[other] = max(one.at, seen.get(other, one.at))
        found = []
        for other, those in routines.items():
            over = all(until <= self.as_of for _, until in those)
            last = ""
            if over and not self._near(npc_id, other):
                year = _day(max(seen.get(other, -_NEVER), *(until for _, until in those)))[:4]
                last = f"Last recorded together in {year}"
            for since, until in sorted(those):
                begun, ended = _day(since)[:4], _day(until)[:4] if until <= self.as_of else None
                found.append({"person": {"id": self.numbers.person(other), "name": self._name(other)}, "last": last, "words": (
                    f"Often seen together since {begun}" if ended is None else f"Often seen together in {begun}" if begun == ended else
                    f"Often seen together, {begun} to {ended}")})
        return sorted(found, key=lambda row: (plain(row["person"]["name"]), row["person"]["id"], row["words"]))

    def _near(self, one: int, two: int) -> bool:
        """Whether two share a household or a workplace on the date being viewed."""
        return self.conn.execute(
            "SELECT 1 FROM npc a JOIN npc b ON b.household_id = a.household_id WHERE a.id = ?1 AND b.id = ?2 UNION ALL"
            " SELECT 1 FROM job a JOIN job b ON b.workplace_id = a.workplace_id WHERE a.npc_id = ?1 AND b.npc_id = ?2 AND a.started <= ?3"
            " AND b.started <= ?3 AND IFNULL(a.ended, ?4) > ?3 AND IFNULL(b.ended, ?4) > ?3", (one, two, self.as_of, _NEVER)).fetchone() is not None

    def seen(self, npc_id: int, after: int | None = None) -> list[asking.Seen]:
        """Every small moment on their page, newest first, from the whole day of `after` on."""
        found = []
        if not self.social_life:
            return found
        for encounter_id, role in encounters.of_person(self.conn, npc_id):
            at, act, place, inside, text, subject = self.conn.execute(
                "SELECT e.at, json_extract(l.line, '$.act'), w.name, e.inside,"
                " json_extract(l.line, '$.text'), json_extract(l.line, '$.subject') FROM encounter e"
                " LEFT JOIN workplace w ON w.id = e.place LEFT JOIN moment_line l"
                " ON l.number = e.line WHERE e.id = ?", (encounter_id,)).fetchone()
            if after is not None and _day(at) < _day(after):
                break
            # Whoever a sibling was protected from reads only the quarrel itself.
            if at <= self.as_of and place is not None and text is not None and role != "third":
                found.append(asking.Seen(encounter_id, at, act, f"{'at' if inside else 'outside'} {place}",
                                         text, subject or ""))
        return found

    def told(self, own: int | None, seen: asking.Seen) -> dict:
        """The line and where, as the page of the person `own` has them, or a page of nobody's."""
        first, other = (self.person(npc_id) for npc_id, in self.conn.execute(
            "SELECT npc_id FROM encounter_side WHERE encounter_id = ? AND role < 2 ORDER BY role",
            (seen.encounter_id,)))
        text, place = seen.text, seen.place
        pieces, unnamed = lines.fill(text, first, other, place, own)
        own = own if first.given != other.given else None
        where = [] if "{place}" in text else [place[0].upper() + place[1:]]
        for person in unnamed:  # the line speaks only their first name
            where += [", with " if where else "With ", {"id": self.numbers.person(person.id),
                                                        "name": person.called(own)}]
        return {"pieces": [piece if isinstance(piece, str) else
                           {"id": self.numbers.person(piece[0].id), "name": piece[1]} for piece in pieces],
                "where": where}

    def small_since_last_advance(self, npc_ids: list[int],
                                 answered: frozenset = frozenset()) -> dict[int, list[dict]]:
        return {} if self._began is None else {
            npc_id: self.small_moments(npc_id, self._began, answered) for npc_id in npc_ids}

    # People

    def person(self, npc_id: int) -> lines.Person:
        sex, = self.conn.execute("SELECT sex FROM npc WHERE id = ?", (npc_id,)).fetchone()
        return lines.Person(npc_id, *self._names(npc_id), sex)

    def stands(self, npc_id: int) -> dict:
        """Someone on the page of a moment."""
        return {"id": self.numbers.person(npc_id), "name": self._name(npc_id),
                "look": self._look(npc_id)}

    def _names(self, npc_id: int) -> tuple[str, str]:
        row = self.conn.execute(
            "SELECT given, family FROM person_name WHERE npc_id = ? AND since <= ?"
            " ORDER BY since DESC LIMIT 1", (npc_id, self.as_of)).fetchone()
        return row or (f"Person {self.numbers.person(npc_id)}", "")

    def _name(self, npc_id: int) -> str:
        return " ".join(self._names(npc_id)).strip()

    def _look(self, npc_id: int) -> dict:
        """What anyone who met them on the viewed date would see (N-014)."""
        return dataclasses.asdict(self._looks.at(npc_id, self.as_of))

    def _summary(self, npc_id: int, born: int, died: int | None, settlement: str) -> dict:
        dead = died is not None and died <= self.as_of
        return {"id": self.numbers.person(npc_id), "name": self._name(npc_id), "alive": not dead,
                "age": calendar.age(born, died if dead else self.as_of),
                "settlement": settlement}

    def _links(self, npc_id: int) -> list[tuple[int, str, bool]]:
        """(person, kind, whether they are the older side) of the family links that this page
        shows. Every page reads its links here, so one that must stay hidden is left out here."""
        return self.conn.execute(
            "SELECT from_id, kind, 1 FROM family_edge WHERE to_id = ? AND since <= ?"
            " UNION ALL SELECT to_id, kind, 0 FROM family_edge WHERE from_id = ?"
            " AND since <= ?", (npc_id, self.as_of, npc_id, self.as_of)).fetchall()

    def _siblings(self, npc_id: int) -> set[int]:
        """Everyone with a parent who is shown on both their pages. A parent shown on neither, or
        on only one, is never counted, so nothing here hints at them."""
        def linked(one: int, older: bool) -> set[int]:
            return {other for other, kind, above in self._links(one)
                    if above == older and kind in PARENTS}

        return {child for parent in linked(npc_id, True) for child in linked(parent, False)
                if parent in linked(child, True)} - {npc_id}

    def _relatives(self, npc_id: int) -> list[dict]:
        """Partner, parents, siblings, children, then anyone else, with the oldest first in each
        group."""
        found = []
        links = [(other, "partner" if kind == "partner" else
                  ("guardian" if older else "ward") if kind == "guardian" else
                  f"{kind} {'parent' if older else 'child'}")
                 for other, kind, older in self._links(npc_id)]
        for other, relation in links + [(one, "sibling") for one in self._siblings(npc_id)]:
            born, died = self.conn.execute(
                "SELECT birth_time, death_time FROM npc WHERE id = ?", (other,)).fetchone()
            person = self._summary(other, born, died, "")
            group = next((place for place, end in enumerate(("partner", "parent", "sibling", "child"))
                          if relation.endswith(end)), 4)
            # By the day of birth, never the hour, which is not public.
            found.append((group, born // 86_400, person["name"], person["id"],
                         {key: person[key] for key in ("id", "name", "age", "alive")}
                         | {"relation": relation, "look": self._look(other)}
                         | (self._school_and_job(other) if person["alive"] else
                            {"school": None, "job": None})))
        return [relative for *_, relative in sorted(found, key=lambda row: row[:4])]

    def profile(self, npc_id: int) -> dict | None:
        row = self.conn.execute(
            "SELECT n.birth_time, n.death_time, r.name, n.household_id, n.sex FROM npc n"
            " JOIN region r ON r.id = n.region_id WHERE n.id = ? AND n.birth_time <= ?",
            (npc_id, self.as_of)).fetchone()
        if row is None:
            return None
        born, died, settlement, household, sex = row
        current = self.as_of == self.now
        # The oldest first, by the day alone.
        members = [{"id": number, "name": name} for _, name, number in sorted(
            (day, self._name(i), self.numbers.person(i)) for i, day in self.conn.execute(
                "SELECT id, birth_time / 86400 FROM npc WHERE household_id = ? AND id != ?"
                " AND death_time IS NULL", (household, npc_id)).fetchall())] if current else None
        # Moves are not replayed in M1, so a past date cannot claim where someone lived.
        return {**self._summary(npc_id, born, died,
                                settlement if current else NOT_RECORDED),
                "gender": {"f": "Female", "m": "Male"}.get(sex, NOT_RECORDED),
                "look": self._look(npc_id),
                "household": members if current else NOT_RECORDED,
                "relatives": self._relatives(npc_id),
                "together": self.together(npc_id),
                **self._school_and_job(npc_id)}

    def people(self, query: str = "", settlement: str | None = None, after: int = 0,
               limit: int = 50, ages: str | None = None) -> dict:
        """By family name and then the first name. `after` is the number of the last person on the
        page before."""
        found, wanted = [], plain(query)
        youngest, oldest = AGE_GROUPS.get(ages, (0, 10_000))
        last, names = self.numbers.whose(after), {npc_id: name for npc_id, *name in self.conn.execute(
            "SELECT npc_id, given, family FROM person_name WHERE since <= ? ORDER BY since",
            (self.as_of,))}

        def place_in_list(npc_id: int) -> tuple:
            given, family = names.get(npc_id) or self._names(npc_id)
            return plain(family), plain(given), self.numbers.person(npc_id)

        rows = [row for row in self.conn.execute(
            "SELECT n.id, n.birth_time, n.death_time, r.name FROM npc n"
            " JOIN region r ON r.id = n.region_id WHERE n.birth_time <= ?", (self.as_of,))]
        rows.sort(key=lambda row: place_in_list(row[0]))
        if any(row[0] == last for row in rows):
            rows = rows[[row[0] for row in rows].index(last) + 1:]
        for npc_id, born, died, place in rows:
            if self.as_of != self.now:
                place = NOT_RECORDED  # today's place would show a later move
            if settlement and place != settlement:
                continue
            if wanted and wanted not in plain(self._name(npc_id)):
                continue
            person = self._summary(npc_id, born, died, place)
            if not youngest <= person["age"] <= oldest:
                continue
            if len(found) == limit:
                return {"people": found, "next": found[-1]["id"]}
            found.append(person | {"look": self._look(npc_id)})
        return {"people": found, "next": None}

    def settlements(self) -> list[str]:
        """The towns of this world. An older world keeps the names it was made with."""
        return [name for name, in self.conn.execute(
            "SELECT name FROM region WHERE parent_id IS NOT NULL ORDER BY id")]

    def overview(self) -> dict:
        settlements = self.conn.execute(
            "SELECT r.name, COUNT(*), COUNT(DISTINCT n.household_id) FROM npc n"
            " JOIN region r ON r.id = n.region_id WHERE n.birth_time <= ?"
            " AND (n.death_time IS NULL OR n.death_time > ?) GROUP BY r.id ORDER BY r.id",
            (self.as_of, self.as_of)).fetchall()
        since_start = dict(self.conn.execute(
            "SELECT kind, COUNT(*) FROM event WHERE kind IN ('birth', 'death')"
            " AND sim_time > 0 AND sim_time <= ? GROUP BY kind", (self.as_of,)))
        return {"date": calendar.to_date(self.as_of).isoformat(),
                "living": sum(row[1] for row in settlements),
                # Moves are not replayed in M1, so a past date has no counts by place.
                "settlements": [{"name": n, "living": people, "households": homes}
                                for n, people, homes in settlements
                                if self.as_of == self.now],
                # None recorded: births and deaths are not built, so 0 would claim too much.
                "births": since_start.get("birth"), "deaths": since_start.get("death"),
                "working_lives": self.working_lives, "social_life": self.social_life}
