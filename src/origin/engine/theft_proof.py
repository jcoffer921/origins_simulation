"""Whether a theft can be proven: from what a player could learn by asking, and from nothing else (J2a.2a).

It adds and changes nothing. One question is one person asked about that hour. They say where they were in each quarter and
who was there with them, and it is true except for the thief's one lie. Some say nothing. Whoever saw the thing hidden says
so too. Whoever saw it later with the person who bought it names them, and asking that person takes one question more.

The player also knows when the thing was last seen, when it was first missed, and that whoever took it was alone with it.

A theft can be proven if the story breaks (somebody was where the thief claims to have been, or saw them elsewhere) and
nobody else could be the one who lied, whatever those who said nothing may have done.

In worlds with harmless lies (step K1) one innocent person may have lied about one quarter too. They were outside then, and if
that was a quarter in which the thing could have been taken, somebody who talks was outside with them and says so, or the case is
none. So for each person the checker asks whether they could be the thief, with or without one other harmless liar. A player can
also hold one statement against another. Whoever gives in did lie, and says that they were outside. If the thing came back,
everybody can be asked about that hour, and nobody lies about it, though some leave it out: the thief was there and alone with its
place. Seeing somebody put something away proves nothing, and the word of the buyer alone is enough.
"""
import itertools
import typing

from origin.engine.theft import OUTSIDE, PARTS, SOLD

QUESTIONS = 8  # of twelve, so that a few wrong turns do not lose the case
MOST = 12  # in worlds with harmless lies, with every follow-up
GIVES_IN = 2  # questions: that somebody says something else, and why they didn't say so


class Story(typing.NamedTuple):
    """What a liar says, at first and then."""
    quarter: int
    claimed: int
    admits: bool
    then: tuple[int, frozenset] | None  # where they say they were once they give in, and with whom


class Return(typing.NamedTuple):
    window: tuple[int, int]  # the place was still empty in the first quarter, and the thing was there in the second
    paths: dict[int, tuple[int, ...]]  # everybody on duty in that hour
    quiet: frozenset  # whoever does not tell where they were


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
    stories: dict[int, Story] | None = None  # every liar. None: a world without harmless lies
    back: Return | None = None


class Verdict(typing.NamedTuple):
    proven: bool
    breaks: bool  # whether somebody who talks contradicts the thief
    fits: tuple[int, ...]  # everybody who could be the one who lied, from the accounts alone
    traced: bool  # whether the thing itself points to the thief
    questions: int  # that this used
    broken: tuple[int, ...] = ()  # everybody whose story somebody contradicts. Only worlds with harmless lies say who
    used: tuple[tuple[str, int], ...] = ()  # what settles it beside everybody's first answer: what, and who is asked. The same worlds only


def load(conn, theft: int) -> Case:
    thief, kept, taken, hour, seen, missed = conn.execute(
        "SELECT thief_id, kept, taken, hour, seen_at, missed_at FROM theft WHERE id = ?", (theft,)).fetchone()
    rows = conn.execute("SELECT * FROM theft_there WHERE theft_id = ? ORDER BY npc_id", (theft,)).fetchall()
    told = next(((witness, int(what == SOLD)) for what, witness in conn.execute(
        "SELECT what, witness_id FROM theft_fate WHERE theft_id = ? AND witness_id IS NOT NULL", (theft,))), None)
    stories, back = _more(conn, theft, {row[1]: row[2:6] for row in rows}, hour)
    return Case(theft, thief, kept, taken, next(row[6] for row in rows if row[1] == thief), (seen - hour, missed - hour),
                {row[1]: row[2:6] for row in rows}, frozenset(row[1] for row in rows if row[7]), told,
                {row[1]: row[8] for row in rows}, stories, back)


def _more(conn, theft: int, paths: dict, hour: int) -> tuple[dict | None, Return | None]:
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'theft_story'").fetchone():
        return None, None
    stories = {}
    for who, quarter, claimed, hides, admits, named in conn.execute(
            "SELECT npc_id, quarter, claimed, hides, admits, said_with FROM theft_story WHERE theft_id = ?", (theft,)):
        others = frozenset(other for other, path in paths.items() if other != who and path[quarter] == OUTSIDE) if hides is not None else (
            frozenset() if named is None else frozenset({named}))
        stories[who] = Story(quarter, claimed, bool(admits), (OUTSIDE, others))
    row = conn.execute("SELECT hour, gone_at, back_at FROM theft_return WHERE theft_id = ?", (theft,)).fetchone()
    if row is None:
        return stories or None, None
    there = conn.execute("SELECT * FROM theft_return_there WHERE theft_id = ? ORDER BY npc_id", (theft,)).fetchall()
    return stories or None, Return((row[1] - row[0], row[2] - row[0]), {one[1]: one[2:6] for one in there}, frozenset(one[1] for one in there if one[6]))


def accounts(case: Case) -> dict[int, list[tuple[int, frozenset]]]:
    """What everybody who talks says: for each quarter the part they name and who was in it with them."""
    found = {}
    for who, path in case.paths.items():
        if who not in case.silent:
            found[who] = [(part, frozenset(other for other, its in case.paths.items() if other != who and its[quarter] == part))
                          for quarter, part in enumerate(path)]
    found[case.thief][case.taken] = case.claimed, frozenset()  # they saw nobody, and that is true
    for who, story in (case.stories or {}).items():
        if who in found:
            found[who][story.quarter] = story.claimed, frozenset()
    return found


def _holds(said: dict, everybody, quarter: int, liar: int | None, kept: int) -> bool:
    """Whether all that was said about a quarter can be true, except that `liar`, if there is one, was alone where the
    thing is kept."""
    known = {who: heard[quarter] for who, heard in said.items() if who != liar}
    at = {who: part for who, (part, _) in known.items()}
    if liar is not None:
        if liar in said and said[liar][quarter][0] == kept:
            return False
        at[liar] = kept
    return _stands(known, at, everybody, kept if liar is not None else None)


def _stands(known: dict, at: dict, everybody, alone: int | None) -> bool:
    """Whether people can have stood like that in one quarter. `known`: what is true of what was said. `at`: who was where, for
    certain. `alone`: a part in which only one person was."""
    if alone is not None and list(at.values()).count(alone) > 1:
        return False
    for who in everybody:
        saw = {part for part, those in known.values() if who in those}
        if who in at:
            can = {at[who]}
        else:
            can = set(range(len(PARTS))) - {alone}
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


def judge(case: Case, most: int | None = None) -> Verdict:
    if case.stories is not None:
        return _with_two(case, MOST if most is None else most)
    most = QUESTIONS if most is None else most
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


# With one harmless lie beside the thief's

def _broken(case: Case, said: dict) -> tuple[int, ...]:
    """The liars whom somebody else contradicts."""
    found = []
    for who in case.paths:
        if who in case.stories and who in said:
            quarter = case.stories[who].quarter
            part, _ = said[who][quarter]
            if any(heard[quarter][0] == part and who not in heard[quarter][1] or heard[quarter][0] != part and who in heard[quarter][1]
                   for other, heard in said.items() if other != who):
                found.append(who)
    return tuple(found)


def _ways(case: Case, said: dict) -> set[tuple]:
    """Every (thief, when, harmless liar, when) that fits what everybody says at first. Without a second liar, the last two are
    None."""
    first, last = max(0, case.window[0] + 1), min(4, case.window[1])
    found, holds = set(), {}

    def fits(quarter: int, thief: int | None, other: int | None) -> bool:
        key = quarter, thief, other
        if key not in holds:
            known = {who: heard[quarter] for who, heard in said.items() if who not in (thief, other)}
            at = {who: part for who, (part, _) in known.items()} | ({thief: case.kept} if thief else {}) | ({other: OUTSIDE} if other else {})
            holds[key] = not (thief in said and said[thief][quarter][0] == case.kept) and _stands(known, at, case.paths, case.kept if thief else None)
        return holds[key]

    for thief in case.paths:
        for when in range(first, last):
            for other, then in [(None, None), *((who, quarter) for who in said if who != thief for quarter in range(4))]:
                # If they could have taken it then, somebody who talks was outside with them.
                if other and first <= then < last and not any(
                        heard[then][0] == OUTSIDE and other in heard[then][1] for who, heard in said.items()
                        if who != other and (who, then) != (thief, when)):
                    continue
                if all(fits(quarter, thief if quarter == when else None, other if quarter == then else None) for quarter in range(4)):
                    found.add((thief, when, other, then))
    return found


def _givers(case: Case, said: dict, ways: set, broken: tuple) -> list[tuple[int, int, set]]:
    """What is ruled out if somebody gives in: (questions, who, ways) for each."""
    found = []
    for who in broken:
        story = case.stories[who]
        if not story.admits:
            continue
        out = set()
        for way in ways:
            thief, when, other, then = way
            if (thief, when) == (who, story.quarter):
                continue
            if (other, then) == (who, story.quarter):  # then all they say now is true
                known = {one: heard[then] for one, heard in said.items() if one != who and (one, then) != (thief, when)} | {who: story.then}
                at = {one: part for one, (part, _) in known.items()} | ({thief: case.kept} if then == when else {})
                if _stands(known, at, case.paths, case.kept if then == when else None):
                    continue
            out.add(way)
        if out:
            found.append((GIVES_IN, who, out))
    return found


def _returners(case: Case) -> tuple[set, list[tuple[int, int, set]]]:
    """Every (who, when) who could have brought it back, and what each answer about that hour rules out."""
    if case.back is None:
        return {(who, 0) for who in case.paths}, []
    back, found = case.back, []
    every = {(who, quarter) for who in case.paths for quarter in range(max(0, back.window[0] + 1), min(4, back.window[1]))}
    for one in sorted({*case.paths, *back.paths}):
        if one not in back.paths:
            out = set() if one in case.silent else {way for way in every if way[0] == one}  # they were off
        elif one in back.quiet:
            out = set()
        else:
            path, out = back.paths[one], set()
            for who, quarter in every:
                beside = path[quarter] == case.kept
                sees = one != who and who in back.paths and back.paths[who][quarter] == path[quarter]
                if one == who and not beside or one == who and any(
                        its[quarter] == case.kept for other, its in back.paths.items() if other != who) or one != who and (beside or sees):
                    out.add((who, quarter))
        if out:
            found.append((1, one, out))
    return every, found


def at_first(case: Case) -> tuple[int, ...]:
    """Who could be the thief once everybody has been asked about the hour of the theft, and nothing else."""
    could = {way[0] for way in _ways(case, accounts(case))}
    return tuple(who for who in case.paths if who in could)


def _with_two(case: Case, most: int) -> Verdict:
    said = accounts(case)
    broken, ways = _broken(case, said), _ways(case, said)
    traced = case.told is not None and case.told[1] > 0 and case.told[0] in said  # only the buyer knows what it was
    times, answers = _returners(case)
    follows = [(cost, 0, out, ("gives in", who)) for cost, who, out in _givers(case, said, ways, broken)] + [
        (cost, 1, out, ("return", who)) for cost, who, out in answers]

    def left(those) -> tuple[int, ...]:
        """Who could be the thief after those follow-ups."""
        now = ways.difference(*(out for _, which, out, _ in those if which == 0)), times.difference(*(out for _, which, out, _ in those if which == 1))
        could = [{way[0] for way in one} for one in now]
        return tuple(who for who in case.paths if who in could[0] and who in could[1])

    fits, breaks = left(follows), case.thief in broken
    # If nobody can place the innocent liar, not even the truth fits, and the case is none.
    if traced and case.thief in fits and case.told[1] + 1 <= most:
        return Verdict(True, breaks, fits, True, case.told[1] + 1, broken, (("buyer", case.told[0]),))
    if breaks and fits == (case.thief,):  # everybody is asked first. Only then can nobody be left who could place somebody
        for some in range(len(follows) + 1):
            costs = [(sum(one[0] for one in those), tuple(one[3] for one in those)) for those in itertools.combinations(follows, some) if left(those) == fits
                     and len(case.paths) + sum(one[0] for one in those) <= most]
            if costs:
                return Verdict(True, True, fits, False, len(case.paths) + min(costs)[0], broken, min(costs)[1])
    return Verdict(False, breaks, fits, traced, 0, broken)
