"""Saving small moments between people (M3, part 1). engine/social.py decides what happens.

An encounter is one act between two people. Each of them has a side of their own, so what one felt
or meant is never saved with the other. If others could see it, it also has a place and a line.
"""
import dataclasses
import itertools
import sqlite3

from origin.store.db import Store
from origin.world.lines import (
    ACTS, ANSWERS, OUTCOMES, PRIVATE, SUBJECTS, Lines, copy_into)

SOCIAL_RULES = 1
# How the two came to meet. Private: that two people are neighbors is never shown or hinted at.
TIES = ("household", "family", "neighbors", "coworkers", "schoolmates", "former coworkers", "friends")
# In "protect", the first stood up for the other against the third.
ROLES = ("first", "other", "third")
# A side's `why` is the strongest reason of that person's own, and what they made of it.
OWN_FAULT, THEIR_FAULT = "thinks it was their own fault", "thinks it was the other's fault"
ACCEPTED, NOT_ACCEPTED = "accepted it", "did not accept it"
REASONS = ("", "Outgoing", "Reserved", "Compassionate", "Loyal", "Generous", "Forgiving", "Patient",
           "Impulsive", "Stubborn", "Diplomatic", "Selfish", "Vindictive", "empathy", "integrity",
           "aggression", "fond of them", "resentment", "the quarrel", "a mishap", "sociability",
           "misses them", "has enough company", "little in common")
# When somebody stood up for a brother or sister: for the first, for the other, and for the third.
WELCOME, MISREAD = "was welcome", "thinks they misread it"
GLAD, ALONE = "was glad of it", "would rather have handled it alone"
BACKED_DOWN, ANSWERED_BACK = "backed down", "answered back"
# Codes are saved, so new ones only go at the end.
STATES = ("", OWN_FAULT, THEIR_FAULT, ACCEPTED, NOT_ACCEPTED, WELCOME, MISREAD, GLAD, ALONE,
          BACKED_DOWN, ANSWERED_BACK)
_STATE = 100
_ROWS = 50


@dataclasses.dataclass(frozen=True)
class Side:
    npc_id: int
    why: int  # their own strongest reasons
    trust: int = 0  # how their feelings about the other changed
    affection: int = 0
    resentment: int = 0


def has_social_life(conn: sqlite3.Connection) -> tuple[bool, bool]:
    """(whether people in this world have small moments, whether those are a prepared example).
    A world of schema 9 has no table for it."""
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'social_life'").fetchone():
        return False, False
    row = conn.execute("SELECT example FROM social_life").fetchone()
    return row is not None, row is not None and bool(row[0])


def begin(store: Store, lines: Lines, *, example: bool = False) -> None:
    """Give a new world social life, with a copy of the lines it will always use."""
    with store.transaction():
        store.conn.execute("INSERT INTO social_life VALUES (1, ?, ?)", (SOCIAL_RULES, int(example)))
        copy_into(store.conn, lines)


def save(store: Store, *, at: int, act: str, answer: str, tie: str, sides: list[Side],
         place: int | None = None, inside: bool = False, line: str | None = None,
         follows: int | None = None, mishap: bool = False, subject: str = "") -> int:
    """One encounter and each person's side of it. `line` is the code of what others saw."""
    conn = store.conn

    def known(sql: str, value) -> tuple | None:
        return conn.execute(sql, (value,)).fetchone()

    people = [side.npc_id for side in sides]
    if act not in OUTCOMES or answer not in OUTCOMES[act] or tie not in TIES:
        raise ValueError(f"no such encounter: {act}, {answer}, {tie}")
    if len(people) != (3 if act == "protect" else 2) or len(set(people)) != len(people):
        raise ValueError(f"{act} is not between {len(people)} people")
    if act == "protect" and follows is None:
        raise ValueError("somebody is only protected in a quarrel that really happened")
    if mishap and act != "apologize":
        raise ValueError("only an apology is for a mishap")
    if subject not in SUBJECTS or subject and act != "argue":
        raise ValueError(f"no such subject of {act}: {subject}")
    if subject in PRIVATE and place is not None:
        raise ValueError(f"nobody else ever sees a quarrel about {subject}")
    if follows is not None and not known("SELECT 1 FROM encounter WHERE id = ?", follows):
        raise ValueError("it follows an encounter that never happened")
    if (place is None) != (line is None):
        raise ValueError("what others can see has a place and a line, and nothing else has either")
    number = None
    if line is not None:
        found = known("SELECT number, json_extract(line, '$.act'), json_extract(line, '$.answer')"
                      " FROM moment_line WHERE code = ?", line)
        if found is None or found[1:] != (act, answer):
            raise ValueError(f"{line} is not a line of this world for {act}, {answer}")
        number = found[0]
        if not known("SELECT 1 FROM workplace WHERE id = ?", place):
            raise ValueError("there is no such place")
    with store.transaction():
        encounter_id = conn.execute(
            "INSERT INTO encounter (at, act, answer, tie, place, inside, line, follows, mishap,"
            " subject) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (at, ACTS.index(act), ANSWERS.index(answer), TIES.index(tie), place,
             None if place is None else int(inside), number, follows, int(mishap),
             SUBJECTS.index(subject) or None)).lastrowid
        for role, side in enumerate(sides):
            before = known("SELECT encounter_id FROM last_encounter WHERE npc_id = ?", side.npc_id)
            conn.execute("INSERT INTO encounter_side VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                         (encounter_id, role, *dataclasses.astuple(side), before and before[0]))
            conn.execute("INSERT INTO last_encounter VALUES (?, ?) ON CONFLICT (npc_id)"
                         " DO UPDATE SET encounter_id = excluded.encounter_id",
                         (side.npc_id, encounter_id))
    return encounter_id


def why_code(reason: str, state: str = "") -> int:
    return REASONS.index(reason) + _STATE * STATES.index(state)


def why(code: int) -> tuple[str, str]:
    """(their strongest reason, what they made of it). Either may be empty."""
    state, reason = divmod(code, _STATE)
    return REASONS[reason], STATES[state]


def write(conn: sqlite3.Connection, moments: list, sides: list, feelings: list, newest: list,
          until: int, meetings: list) -> None:
    """What one stretch of time brought, in rows of the tables. Meetings up to `until` are over. The
    rows of a world whose arguments have no subject end before it."""
    columns = "id, at, act, answer, tie, place, inside, line, follows, mishap, subject".split(", ")
    if moments:
        _put(conn, f"INSERT INTO encounter ({', '.join(columns[:len(moments[0])])})", moments)
    _put(conn, "INSERT INTO encounter_side", sides)
    _put(conn, "INSERT OR REPLACE INTO feeling", feelings)
    _put(conn, "INSERT OR REPLACE INTO last_encounter", newest)
    conn.execute("DELETE FROM meeting_due WHERE at <= ?", (until,))
    _put(conn, "INSERT OR IGNORE INTO meeting_due", meetings)


def _put(conn: sqlite3.Connection, into: str, rows: list[tuple]) -> None:
    """Many rows in one statement, which is faster than one by one."""
    if not rows:
        return
    row = f"({', '.join('?' * len(rows[0]))})"
    whole = len(rows) // _ROWS * _ROWS
    conn.executemany(f"{into} VALUES {', '.join([row] * _ROWS)}", (
        tuple(itertools.chain.from_iterable(rows[first:first + _ROWS]))
        for first in range(0, whole, _ROWS)))
    conn.executemany(f"{into} VALUES {row}", rows[whole:])


def of_person(conn: sqlite3.Connection, npc_id: int):
    """(encounter id, their role) of everything they took part in, newest first."""
    row = conn.execute("SELECT encounter_id FROM last_encounter WHERE npc_id = ?",
                       (npc_id,)).fetchone()
    while row and row[0] is not None:
        encounter_id = row[0]
        role, before = conn.execute("SELECT role, before FROM encounter_side WHERE encounter_id = ?"
                                    " AND npc_id = ?", (encounter_id, npc_id)).fetchone()
        yield encounter_id, ROLES[role]
        row = (before,)
