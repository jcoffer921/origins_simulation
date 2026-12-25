"""The well-informed neighbour (Stage 1A design 6.2).

Everything a player page shows is built here, from allow-lists. A kind without a rule
is invisible, payloads are never passed through, and event ids never leave, in any form:
their gaps would show that hidden events exist. An event's key is made only from what the
page already shows. This is the Stage 1A observer only. Origin's own
knowledge will be a different viewer.
"""
import hashlib
import json
import pathlib
import sqlite3

from origin.engine import calendar
from origin.store.db import check_current

UNKNOWN = "Reason unknown"
NOT_MODELLED = "Not yet modelled"
NOT_RECORDED = "Not recorded for past dates"
AGE_GROUPS = {"child": (0, 17), "adult": (18, 64), "older": (65, 200)}
DEATH_CAUSES = ("old age", "illness", "injury", "unknown")
# kind -> what may explain it: None (never), "public" (any public earlier event),
# "death" (only a death), "itself" (the illness or injury), "cause" (broad death cause).
RULES = {
    "birth": None, "partnership": None, "partnership_end": None, "restoration": None,
    "death": "cause",
    "school_start": "public", "school_finish": "public", "school_leave": "public",
    "training": "public", "hiring": "public", "job_change": "public", "retirement": "public",
    "job_loss": "public", "move": "public", "migration": "public",
    "illness": "itself", "injury": "itself",
    "adoption": "death", "carer_change": "death",
}
_ROLES = {"born": "child", "parent": "parent", "gestating": "parent", "other_parent": "parent",
          "died": "died", "partner": "partner", "adopted": "child", "carer": "carer",
          "migrant": "mover", "restored": "restored", "subject": "subject"}


def open_read(path: pathlib.Path) -> sqlite3.Connection:
    """Read-only and one snapshot, so looking can never change or half-see the world."""
    check_current(path)
    conn = sqlite3.connect(f"{pathlib.Path(path).resolve().as_uri()}?mode=ro", uri=True,
                           isolation_level=None)
    conn.execute("BEGIN")
    return conn


class PlayerView:
    def __init__(self, conn: sqlite3.Connection, as_of: int | None = None):
        self.conn = conn
        self.seed, self.now = conn.execute("SELECT seed, sim_time FROM world").fetchone()
        self.as_of = self.now if as_of is None else min(as_of, self.now)

    # Events

    def _public_from(self, event_id: int, kind: str, sim_time: int) -> int | None:
        """When the neighbour could first know of this event, or None if not yet."""
        if kind not in RULES:
            return None
        if RULES[kind] == "itself":
            row = self.conn.execute(
                "SELECT public_from FROM disclosure WHERE event_id = ? AND fact = 'event'",
                (event_id,)).fetchone()
            sim_time = None if row is None else row[0]
        return sim_time if sim_time is not None and sim_time <= self.as_of else None

    def _people(self, event_id: int) -> list[tuple[int, str]]:
        """Who the event names publicly, as the page shows them."""
        return sorted((npc_id, _ROLES.get(role, "involved")) for npc_id, role in self.conn.execute(
            "SELECT npc_id, role FROM event_participant WHERE event_id = ?", (event_id,)))

    def _key(self, event_id: int, kind: str, when: int) -> str:
        """Built from public content alone, so hidden events cannot show through it.
        Identical public events are numbered among themselves, in the order they became
        public, so publishing another never changes a key already given out."""
        people = self._people(event_id)
        order = self._order(event_id, kind)
        twins = self.conn.execute(
            "SELECT DISTINCT e.id, e.sim_time FROM event_participant p JOIN event e"
            " ON e.id = p.event_id WHERE p.npc_id = ? AND e.kind = ? AND e.id != ?",
            (people[0][0] if people else None, kind, event_id)).fetchall()
        number = sum(self._public_from(other, kind, at) == when
                     and self._order(other, kind) < order and self._people(other) == people
                     for other, at in twins)
        content = json.dumps([kind, when, people, number])
        return hashlib.blake2b(content.encode(), digest_size=8).hexdigest()

    def _order(self, event_id: int, kind: str) -> int:
        """Where a public event stands in the order of publication."""
        if RULES[kind] != "itself":  # public from the moment it was recorded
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
        """(public date, key, kind, payload) of causes the viewer may connect to an effect.
        One already public by the effect's date may be. One published later shows that
        something still private already existed then, so the connection itself must have
        been made public too."""
        found = []
        for cause_id, kind, sim_time, payload in self.conn.execute(
                "SELECT id, kind, sim_time, payload FROM event WHERE id = ? OR id IN"
                " (SELECT cause_event_id FROM event_link WHERE event_id = ?)",
                (first, event_id)).fetchall():
            when = self._public_from(cause_id, kind, sim_time)
            if when is not None and (
                    when <= before or self._connection_public(event_id, cause_id)):
                found.append((when, self._key(cause_id, kind, when), kind, payload))
        return sorted(found)

    def _explain(self, event_id, kind, payload, first, when) -> tuple[str | None, str | None]:
        """(reason text, key of the public event that explains it)."""
        rule = RULES[kind]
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
            return UNKNOWN, None
        return None, None

    def timeline(self, npc_id: int) -> list[dict]:
        if not self._exists(npc_id):
            return []
        rows = self.conn.execute(
            "SELECT DISTINCT e.id, e.kind, e.sim_time, e.payload, e.cause_event_id"
            " FROM event_participant p JOIN event e ON e.id = p.event_id WHERE p.npc_id = ?",
            (npc_id,)).fetchall()
        shown = []
        for event_id, kind, sim_time, payload, first in rows:
            when = self._public_from(event_id, kind, sim_time)
            if when is None:
                continue
            payload = json.loads(payload)
            reason, cause = self._explain(event_id, kind, payload, first, when)
            people = self.conn.execute(
                "SELECT npc_id, role FROM event_participant WHERE event_id = ?", (event_id,))
            shown.append({
                "key": self._key(event_id, kind, when), "kind": kind,
                "date": calendar.to_date(when).isoformat(), "reason": reason, "cause": cause,
                "detail": payload.get("name") if RULES[kind] == "itself" else None,
                "people": sorted(
                    ({"id": i, "name": self._name(i), "role": _ROLES.get(role, "involved")}
                     for i, role in people), key=lambda p: (p["role"] != "child", p["id"]))})
        # Same-day order comes from public content too, never from creation order.
        return sorted(shown, key=lambda item: (item["date"], item["kind"], item["key"]))

    # People

    def _exists(self, npc_id: int) -> bool:
        return self.conn.execute("SELECT 1 FROM npc WHERE id = ? AND birth_time <= ?",
                                 (npc_id, self.as_of)).fetchone() is not None

    def _name(self, npc_id: int) -> str:
        row = self.conn.execute(
            "SELECT given, family FROM person_name WHERE npc_id = ? AND since <= ?"
            " ORDER BY since DESC LIMIT 1", (npc_id, self.as_of)).fetchone()
        return " ".join(row) if row else f"Person {npc_id}"

    def _summary(self, npc_id: int, born: int, died: int | None, settlement: str) -> dict:
        dead = died is not None and died <= self.as_of
        return {"id": npc_id, "name": self._name(npc_id), "alive": not dead,
                "age": calendar.age(born, died if dead else self.as_of),
                "settlement": settlement}

    def _relatives(self, npc_id: int) -> list[dict]:
        found = []
        for other, kind, older in self.conn.execute(
                "SELECT from_id, kind, 1 FROM family_edge WHERE to_id = ? AND since <= ?"
                " UNION ALL SELECT to_id, kind, 0 FROM family_edge WHERE from_id = ?"
                " AND since <= ?", (npc_id, self.as_of, npc_id, self.as_of)).fetchall():
            if kind == "partner":
                relation = "partner"
            elif kind == "guardian":
                relation = "guardian" if older else "ward"
            else:
                relation = f"{kind} {'parent' if older else 'child'}"
            found.append({"id": other, "name": self._name(other), "relation": relation})
        return sorted(found, key=lambda r: (r["relation"], r["id"]))

    def profile(self, npc_id: int) -> dict | None:
        row = self.conn.execute(
            "SELECT n.birth_time, n.death_time, r.name, n.household_id FROM npc n"
            " JOIN region r ON r.id = n.region_id WHERE n.id = ? AND n.birth_time <= ?",
            (npc_id, self.as_of)).fetchone()
        if row is None:
            return None
        born, died, settlement, household = row
        current = self.as_of == self.now
        members = [{"id": i, "name": self._name(i)} for (i,) in self.conn.execute(
            "SELECT id FROM npc WHERE household_id = ? AND id != ? AND death_time IS NULL"
            " ORDER BY id", (household, npc_id)).fetchall()] if current else None
        # Moves are not replayed in M1, so a past date cannot claim where someone lived.
        return {**self._summary(npc_id, born, died,
                                settlement if current else NOT_RECORDED),
                "household": members if current else NOT_RECORDED,
                "relatives": self._relatives(npc_id),
                "school": NOT_MODELLED, "job": NOT_MODELLED}

    def people(self, query: str = "", settlement: str | None = None, after: int = 0,
               limit: int = 50, ages: str | None = None) -> dict:
        found, wanted = [], query.strip().lower()
        youngest, oldest = AGE_GROUPS.get(ages, (0, 10_000))
        rows = self.conn.execute(
            "SELECT n.id, n.birth_time, n.death_time, r.name FROM npc n"
            " JOIN region r ON r.id = n.region_id WHERE n.id > ? AND n.birth_time <= ?"
            " ORDER BY n.id", (after, self.as_of))
        for npc_id, born, died, place in rows:
            if self.as_of != self.now:
                place = NOT_RECORDED  # today's place would show a later move
            if settlement and place != settlement:
                continue
            if wanted and wanted not in self._name(npc_id).lower():
                continue
            person = self._summary(npc_id, born, died, place)
            if not youngest <= person["age"] <= oldest:
                continue
            if len(found) == limit:
                return {"people": found, "next": found[-1]["id"]}
            found.append(person)
        return {"people": found, "next": None}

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
                "births": since_start.get("birth", 0), "deaths": since_start.get("death", 0)}
