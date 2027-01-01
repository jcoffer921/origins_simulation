"""Whether a theft can be proven: from what a player could learn by asking, and from nothing else (J2a.2a).

It adds and changes nothing. One question is one person asked about that hour. They say where they were in each quarter and
who was there with them, and it is true except for the thief's one lie. Some say nothing. Whoever saw the thing hidden says
so too. Whoever saw it later with the person who bought it names them, and asking that person takes one question more.

The player also knows when the thing was last seen, when it was first missed, and that whoever took it was alone with it.

A theft can be proven if the story breaks (somebody was where the thief claims to have been, or saw them elsewhere) and
nobody else could be the one who lied, whatever those who said nothing may have done.
"""
import itertools
import typing

from origin.engine.theft import PARTS, SOLD

QUESTIONS = 8  # of twelve, so that a few wrong turns do not lose the case


class Case(typing.NamedTuple):
    id: int
    thief: int
    kept: int  # the part the thing was in
    taken: int  # the quarter
    claimed: int  # where the thief says they were then
    window: tuple[int, int]  # it was there in the first quarter and gone in the second. -1 and 4 are outside the hour
    paths: dict[int, tuple[int, ...]]  # everybody who counts, whatever their role, with the part they were in for each quarter
    silent: frozenset
    told: tuple[int, int] | None  # who can tell of the thing itself, and how many questions more that takes
    roles: dict[int, int] = {}  # why each of them was there. Nothing here treats one role unlike another


class Verdict(typing.NamedTuple):
    proven: bool
    breaks: bool  # whether somebody who talks contradicts the thief
    fits: tuple[int, ...]  # everybody who could be the one who lied, from the accounts alone
    traced: bool  # whether the thing itself points to the thief
    questions: int  # that this used


def load(conn, theft: int) -> Case:
    thief, kept, taken, hour, seen, missed = conn.execute(
        "SELECT thief_id, kept, taken, hour, seen_at, missed_at FROM theft WHERE id = ?", (theft,)).fetchone()
    rows = conn.execute("SELECT * FROM theft_there WHERE theft_id = ? ORDER BY npc_id", (theft,)).fetchall()
    told = next(((witness, int(what == SOLD)) for what, witness in conn.execute(
        "SELECT what, witness_id FROM theft_fate WHERE theft_id = ? AND witness_id IS NOT NULL", (theft,))), None)
    return Case(theft, thief, kept, taken, next(row[6] for row in rows if row[1] == thief), (seen - hour, missed - hour),
                {row[1]: row[2:6] for row in rows}, frozenset(row[1] for row in rows if row[7]), told,
                {row[1]: row[8] for row in rows})


def accounts(case: Case) -> dict[int, list[tuple[int, frozenset]]]:
    """What everybody who talks says: for each quarter the part they name and who was in it with them."""
    found = {}
    for who, path in case.paths.items():
        if who not in case.silent:
            found[who] = [(part, frozenset(other for other, its in case.paths.items() if other != who and its[quarter] == part))
                          for quarter, part in enumerate(path)]
    found[case.thief][case.taken] = case.claimed, frozenset()  # they saw nobody, and that is true
    return found


def _holds(said: dict, everybody, quarter: int, liar: int | None, kept: int) -> bool:
    """Whether all that was said about a quarter can be true, except that `liar`, if there is one, was alone where the
    thing is kept."""
    known = {who: heard[quarter] for who, heard in said.items() if who != liar}
    at = {who: part for who, (part, _) in known.items()}
    if liar is not None:
        if kept in at.values() or liar in said and said[liar][quarter][0] == kept:
            return False
        at[liar] = kept
    for who in everybody:
        saw = {part for part, those in known.values() if who in those}
        if who in at:
            can = {at[who]}
        else:
            can = set(range(len(PARTS))) - ({kept} if liar is not None else set())
        if saw:
            can &= saw if len(saw) == 1 else set()
        # Nobody who was in the same part would have missed them.
        can -= {part for one, (part, those) in known.items() if one != who and who not in those}
        if not can:
            return False
    return True


def _fits(case: Case, said: dict) -> tuple[int, ...]:
    first, last = max(0, case.window[0] + 1), min(4, case.window[1])
    true = [_holds(said, case.paths, quarter, None, case.kept) for quarter in range(4)]
    return tuple(who for who in case.paths if any(
        all(true[other] for other in range(4) if other != quarter) and _holds(said, case.paths, quarter, who, case.kept)
        for quarter in range(first, last)))


def judge(case: Case, most: int = QUESTIONS) -> Verdict:
    said = accounts(case)
    # Nobody saw the thief in that quarter, for they were alone. So whoever breaks the story was where they claim to have been.
    breaks = any(heard[case.taken][0] == case.claimed for who, heard in said.items() if who != case.thief)
    fits, more = _fits(case, said), 0
    traced = case.told is not None and case.told[0] in said
    if traced:
        more = case.told[1]

    def proves(those) -> bool:
        heard = {who: said[who] for who in those}
        if not any(heard[who][case.taken][0] == case.claimed for who in those if who != case.thief):
            return False
        return traced and case.told[0] in those or _fits(case, heard) == (case.thief,)

    if not breaks or not proves(said):
        return Verdict(False, breaks, fits, traced, 0)
    # Fewer accounts never prove more, so only the largest sets that the questions allow need a look.
    used = min(len(said), most - more)
    ways = itertools.combinations([who for who in said if who != case.thief], used - 1) if used > 0 else ()
    if any(proves((case.thief, *those)) for those in ways):
        return Verdict(True, True, fits, traced, used + more)
    if traced and most > 0 and len(said) <= most and _fits(case, said) == (case.thief,):
        return Verdict(True, True, fits, traced, len(said))
    return Verdict(False, True, fits, traced, 0)
