"""Friends: invitations, regular meetings, groups, gatherings, and drifting apart (step 3 of
docs/superpowers/specs/2027-01-01-friends-partners-and-who-knows-what.md).

It is part of the step between people (social.py), which calls it. Nobody gets extra moments: part of the free
moments that somebody turns to others with go to friends instead. Starting or ending something takes such a
moment. What is agreed then goes on by itself, and nobody works it out day by day.

**When friends meet, one of them may help the other, or they argue** (Jay, 2027-01-02). Whether, and why, is decided by the
same rule as in any free moment (social_choice.py). It takes no free moment: an invitation and a gathering took one already
and give one such chance, and a regular meeting gives one a year on average. A world whose settings have no `at meetings`
goes on without.

**Friends may make up first** (Jay, 2027-01-02). After a quarrel, two who meet regularly see each other at their next
meeting. Either may apologize there, by the rule for any two who meet again. Only then does each decide whether to stop
coming. If they quarrel again instead, they decide at once. Without `make up first` they decide on the day of the quarrel.

**Friendship is each person's own view.** Somebody counts another as a friend from `counts` on, affection of
their own and how well the two know each other. It is saved nowhere, and no page ever says it. A group is no list
either: it is whoever keeps coming to the same regular meeting.

**Feelings that change slowly** are worked out from the last real change and the date (`later`). That is done only
when the two have to do with each other, or when one of two meetings begins or ends. Those are dates of the world
and never of whoever looks, so page length, stepping and reopening change nothing.

Each side keeps to itself: a choice reads the chooser's own feelings, and what the other visibly did. Nothing here
reads who somebody is, what a player looks at, or how quiet a life has been. All of it is Python. A world whose
settings have no `social.friends` goes on without.
"""
import bisect
import collections
import dataclasses
import functools
import typing

from origin.engine import calendar, social_rules
from origin.engine.clock import DAY, YEAR
from origin.engine.social_memory import ALWAYS, MARK, OPEN
from origin.engine.rng import UNIT, draw, draw_raw, stream
from origin.engine.social_rules import ACCEPTING, AGREEING, INVITING, KEEPING_ON, decide
from origin.store import encounters
from origin.store.db import Store
from origin.world import lines

MONTH = 30 * DAY
GROWN = 18
FROM_AGE = 13  # CONFIRMED: younger children keep their games, and have no full set of actions
MOST = 8  # CONFIRMED as a direction: a group is three to eight
# What may be due, in the order of one second.
GONE, MEET, ASK_AGAIN, MOVE, GATHER, AT_REGULAR, MAKE_UP = range(7)
NO_ANSWER, COMING, NOT_COMING = range(3)  # of a guest. Without an answer they may still come
_NEAR = ("coworkers", "schoolmates")  # who see each other anyway
_ALONE_FROM = {"tavern", "evening restaurant"}  # kinds of place where nobody under 18 meets
_ACT = {act: number for number, act in enumerate(lines.ACTS)}
_ANSWER = {answer: number for number, answer in enumerate(lines.ANSWERS)}
_TIE = {tie: number for number, tie in enumerate(encounters.TIES)}
_VALUES = (1 << 14) - 1  # trust and affection, within a feeling
_LONGEST = 1_200  # months. By then nothing changes any more


@functools.lru_cache(maxsize=None)
def _powers(rate: float) -> list[float]:
    """What is left after so many months. By multiplication alone, so that every computer gets the same."""
    found = [1.0]
    for _ in range(_LONGEST):
        found.append(found[-1] * (1 - rate))
    return found


class Stand(typing.NamedTuple):
    """How two people stand: how well they know each other, which is one fact for both, the most that ever was, and
    for each of the two their affection and the highest it ever was."""
    known: int
    most_known: int
    fond: tuple[int, int]
    highest: tuple[int, int]


def later(rules: dict, stand: Stand, near: int, apart: int, *, together: bool = False,
          aims: tuple[float, float] = (0, 0), hurt: tuple[bool, bool] = (False, False)) -> Stand:
    """The same two after `near` months in which they saw each other at work or school anyway, and then `apart`
    months in which they did not. `together`: they kept a regular meeting all that time, and `aims` is how fond
    each could become of the other. Whoever is `hurt` does not grow fonder through it."""
    slow = rules["slowly"]
    known, most, (one, two), (top, top_two) = stand
    if one > top:
        top = one
    if two > top_two:
        top_two = two
    # Each value closes the same part of the gap to where it is heading every month.
    if together:
        months = min(near + apart, _LONGEST)
        aimed = max(known, slow["known, together"])
        known = round(aimed + (known - aimed) * _powers(slow["get to know"])[months])
        left = _powers(slow["grow fond"])[months]
        if not hurt[0]:
            aimed = max(one, aims[0])
            one = round(aimed + (one - aimed) * left)
        if not hurt[1]:
            aimed = max(two, aims[1])
            two = round(aimed + (two - aimed) * left)
    else:
        if near:
            aimed = max(known, slow["known, near"])
            known = round(aimed + (known - aimed) * _powers(slow["get to know, near"])[min(near, _LONGEST)])
        if known > most:
            most = known
        if apart:
            months = min(apart, _LONGEST)
            aimed = min(known, most * slow["known, at least"])
            known = round(aimed + (known - aimed) * _powers(slow["forget"])[months])
            # CONFIRMED: affection fades without small acts, and never below half of its highest.
            left = _powers(slow["fade"])[months]
            if one > top / 2:
                one = round(top / 2 + (one - top / 2) * left)
            if two > top_two / 2:
                two = round(top_two / 2 + (two - top_two / 2) * left)
    return Stand(known, max(most, known), (one, two), (max(top, one), max(top_two, two)))


@functools.lru_cache(maxsize=100_000)
def _wanted(seed: int, npc_id: int, shares: tuple) -> int:
    which, number = draw_raw(seed, npc_id, "friends wanted", 0, 2)
    which, number = (which >> 11) * UNIT, (number >> 11) * UNIT
    for share, least, most in shares:
        which -= share
        if which < 0:
            return least + int(number * (most - least + 1))
    return most


def wanted(seed: int, npc_id: int, rules: dict) -> int:
    """With how many friends this person has enough company. It never forbids anything."""
    return _wanted(seed, npc_id, tuple(map(tuple, rules["wanted"])))


@functools.lru_cache(maxsize=100_000)
def _aim(seed: int, one: int, two: int, least: float, most: float) -> float:
    return least + (most - least) * draw(seed, one, f"friends aim:{two}", 0)


def aim(seed: int, one: int, two: int, rules: dict) -> float:
    """How fond `one` could become of `two` by seeing them regularly. Some never warm to each other."""
    return _aim(seed, one, two, *rules["slowly"]["fond, at most"])


def nth_chance(seed: int, regular: int, since: int, weekday: int, every: int, nth: int, a_year: float) -> int:
    """When somebody at a regular meeting may turn to a friend there for the nth time: at the next time they meet after a
    moment drawn from the nth part of its life. They always meet at the same time of day."""
    moment = since + int((nth + draw(seed, regular, "friends at regular", nth)) * YEAR / a_year)
    return next_time(moment, since, weekday, every)


def next_time(after: int, since: int, weekday: int, every: int) -> int:
    """When a regular meeting is held next, on a later day than this."""
    first = since // DAY + (weekday - since // DAY - 3) % 7  # day 0 was a Thursday
    weeks = 7 * every
    return (first + ((after // DAY - first) // weeks + 1) * weeks) * DAY + since % DAY


@dataclasses.dataclass
class Regular:
    """A regular meeting that is still going."""
    id: int
    place: int | None  # None: at somebody's home, which no page tells
    members: dict[int, int]  # who -> since when


class Friends:
    """What the step keeps in memory about friends during one advance. All of it is in the save as well."""

    def __init__(self, social):
        self.social, self.conn, self.seed = social, social.conn, social.seed
        self.memory, self.raw, self.draw = social.memory, social.raw, social.draw
        self.rules = social.rules["friends"]
        find = self.conn.execute
        self.bonds: dict[tuple[int, int], list] = {}  # (one, two) -> [known, most known, highest, highest, since]
        self.of: dict[int, set[int]] = collections.defaultdict(set)
        for one, two, *bond in find("SELECT one_id, two_id, known, most_known, highest_one, highest_two, settled FROM bond"):
            self.bonds[one, two] = bond
            self.of[one].add(two)
            self.of[two].add(one)
        self.regulars: dict[int, Regular] = {}
        self.mine: dict[int, list[int]] = collections.defaultdict(list)  # who -> their regular meetings, by number
        for number, place in find("SELECT id, place FROM regular WHERE until IS NULL ORDER BY id"):
            self.regulars[number] = Regular(number, place, {})
        for number, who, joined in find(
                "SELECT m.regular_id, m.npc_id, m.joined FROM regular_member m JOIN regular r ON r.id = m.regular_id"
                " WHERE m.left_at IS NULL AND r.until IS NULL ORDER BY 1, 2"):
            self.regulars[number].members[who] = joined
            self.mine[who].append(number)
        self.regular_id, = find("SELECT COALESCE(MAX(id), 0) FROM regular").fetchone()
        self.gathering_id, = find("SELECT COALESCE(MAX(id), 0) FROM gathering").fetchone()
        self.gone = [(at, who, 0, 0, GONE) for at, who in find(
            "SELECT DISTINCT n.death_time, n.id FROM npc n JOIN regular_member m ON m.npc_id = n.id WHERE n.death_time IS NOT NULL"
            " AND m.left_at IS NULL")]
        self.jobs, self.pupils = {}, {}  # see _jobs and _pupil
        self.meeting_again = False  # see _make_up
        self._clear()

    def _clear(self) -> None:
        self.changed, self.felt = set(), set()  # bonds, and feelings that changed without an encounter
        self.plans: list[tuple] = []

    def _write(self, sql: str, row: tuple) -> None:
        """At once, so that whatever is decided next can read it. All of a page is saved together or not at all."""
        self.conn.execute(sql, row)

    def coming(self, until: int) -> list[tuple]:
        return self.conn.execute("SELECT at, npc_id, other_id, number, what FROM friend_due WHERE at <= ?", (until,)).fetchall()

    def died(self, npc_id: int, at: int) -> None:
        """They are taken out of their regular meetings once the step comes to that date."""
        self.gone.append((at, npc_id, 0, 0, GONE))

    def leaving(self, until: int) -> list[tuple]:
        now = [one for one in self.gone if one[0] <= until]
        self.gone = [one for one in self.gone if one[0] > until]
        return now

    def save(self, until: int) -> None:
        """After encounters.write, which saves a feeling whole if an encounter changed it."""
        many, feeling = self.conn.executemany, self.memory.feeling
        many("INSERT OR REPLACE INTO bond VALUES (?, ?, ?, ?, ?, ?, ?)",
             [(*pair, *self.bonds[pair]) for pair in sorted(self.changed)])
        new = [(one, two, felt & 127, felt >> 7 & 127, felt >> 14 & 127) for one, two in sorted(self.felt)
               for felt in (feeling(one, two),)]
        many("INSERT INTO feeling VALUES (?, ?, ?, ?, ?, 0, NULL) ON CONFLICT (from_id, to_id) DO UPDATE SET"
             " trust = excluded.trust, affection = excluded.affection, resentment = excluded.resentment", new)
        self.conn.execute("DELETE FROM friend_due WHERE at <= ?", (until,))
        many("INSERT OR IGNORE INTO friend_due VALUES (?, ?, ?, ?, ?)", self.plans)
        self._clear()

    def _plan(self, at: int, one: int, two: int, number: int, what: int) -> None:
        self.social.plan((at, one, two, number, what), self.plans)

    # How two people stand on a date

    def _together(self, one: int, two: int) -> bool:
        first = self.mine.get(one)
        if not first:
            return False
        second = self.mine.get(two)
        return bool(second) and any(number in second for number in first)

    def changed_lives(self, work: list[tuple], school: list[tuple]) -> None:
        """Whose work or school has changed in the save since the last page: (id, ...)."""
        for row in work:
            self.jobs.pop(row[0], None)
        for row in school:
            self.pupils.pop(row[0], None)

    def _jobs(self, npc_id: int) -> list[tuple[int, int, int]]:
        """(where, from when, until when), as the save has them now."""
        found = self.jobs.get(npc_id)
        if found is None:
            found = self.jobs[npc_id] = self.conn.execute(
                f"SELECT workplace_id, started, IFNULL(ended, {ALWAYS}) FROM job WHERE npc_id = ?", (npc_id,)).fetchall()
        return found

    def _pupil(self, npc_id: int) -> tuple[int, int] | None:
        if npc_id not in self.pupils:
            self.pupils[npc_id] = self.conn.execute(
                f"SELECT started, IFNULL(ended, {ALWAYS}) FROM education WHERE occupation = 0 AND npc_id = ?", (npc_id,)).fetchone()
        return self.pupils[npc_id]

    def _near(self, one: int, two: int, since: int, at: int) -> int:
        """For how long between these dates the two saw each other at work or school anyway. Worked out from dates in the
        save, so it does not matter when it is asked."""
        total, others = 0, self._jobs(two)
        for place, started, ended in self._jobs(one):
            if ended > since:
                for other, began, left in others:
                    if other == place:
                        total += max(0, min(ended, left, at) - max(started, began, since))
        person = self.memory.person
        (born, home), (born_two, home_two) = person(one), person(two)
        if min(born, born_two) + 21 * YEAR > since:  # at 21 nobody is at high school any more
            first, second = self._pupil(one), self._pupil(two)
            if first and second:
                over = min(at, first[1], second[1])
                if home == home_two or self._school_town(home, first[0], over) == self._school_town(home_two, second[0], over):
                    total += max(0, over - max(since, first[0], second[0]))
        return min(total, at - since)

    def _school_town(self, home: int, began: int, at: int) -> int:
        kinds = self.social.kinds
        found = kinds.schools(home, calendar.to_date(began).year, at // DAY) if kinds else ()
        return kinds.towns[found[0]] if found else home

    def _stand(self, pair: tuple[int, int], at: int) -> tuple[Stand, int, int, int]:
        """(how they stand on this date, their two feelings as last changed, how many months have passed)."""
        known, most_known, highest, highest_two, settled = self.bonds[pair]
        one, two = pair
        if not self.social.whole:
            self.social._load([one, two])
        mine, theirs = self.memory.feeling(one, two), self.memory.feeling(two, one)  # a bond has both
        stand = Stand(known, most_known, (mine >> 7 & 127, theirs >> 7 & 127), (highest, highest_two))
        months = (at - settled) // MONTH
        if months <= 0:
            return stand, mine, theirs, 0
        if self._together(one, two):
            most = self.rules["slowly"]["hurt from"]
            found = later(self.rules, stand, 0, months, together=True,
                          aims=(aim(self.seed, one, two, self.rules), aim(self.seed, two, one, self.rules)),
                          hurt=((mine >> 14 & 127) >= most, (theirs >> 14 & 127) >= most))
        else:
            near = self._near(one, two, settled, at) // MONTH
            found = later(self.rules, stand, near, months - near)
        return found, mine, theirs, months

    def settle(self, one: int, two: int, at: int) -> Stand | None:
        """Save how two people stand on this date, because something happens between them. None: they have no bond."""
        pair = (one, two) if one < two else (two, one)
        if pair not in self.bonds:
            return None
        stand, mine, theirs, months = self._stand(pair, at)
        if months:
            for (who, whom), felt, fond in zip((pair, pair[::-1]), (mine, theirs), stand.fond):
                self._feels(who, whom, felt, felt & 127, fond)
        self._keep(pair, stand, self.bonds[pair][4] + months * MONTH)
        return stand

    def _keep(self, pair: tuple[int, int], stand: Stand, settled: int) -> None:
        if pair not in self.bonds:
            self.of[pair[0]].add(pair[1])
            self.of[pair[1]].add(pair[0])
        self.bonds[pair] = [stand.known, stand.most_known, *stand.highest, settled]
        self.changed.add(pair)

    def _feels(self, one: int, two: int, felt: int, trust: int, fond: int) -> None:
        """A feeling that changed without an encounter."""
        trust, fond = (min(100, max(0, value)) for value in (trust, fond))
        new = felt & ~_VALUES | fond << 7 | trust
        if self.memory.feeling(one, two) is None:
            self.memory.keep([(one, two, new, 0)])
        else:
            self.memory.mark(one, two, new)
        self.felt.add((one, two))

    def _met(self, one: int, two: int, at: int, more: int) -> None:
        """The two spent time together and know each other that much better. The first time, a bond begins."""
        pair = (one, two) if one < two else (two, one)
        stand = self.settle(*pair, at)
        if stand is None:
            tie = self.memory.share(one, two, at) or "others"
            fond = tuple(self.social.felt(*way) >> 7 & 127 for way in (pair, pair[::-1]))
            for way in (pair, pair[::-1]):
                if self.memory.feeling(*way) is None:
                    felt = self.social.felt(*way)
                    self._feels(*way, felt, felt & 127, felt >> 7 & 127)
            known = self.rules["known at first"].get(tie, self.rules["known at first"]["others"])
            stand, settled = Stand(known, known, fond, fond), at
        else:
            settled = self.bonds[pair][4]
        known = min(100, stand.known + more)
        self._keep(pair, stand._replace(known=known, most_known=max(stand.most_known, known)), settled)

    def views(self, me: int, at: int) -> list[tuple[int, int, int, int, int]]:
        """(who, affection, how well known, resentment, the highest affection ever) of everyone `me` has a bond with
        and who is here, from their own side alone. Left out is whoever they never liked enough to matter for anything."""
        found, least, feeling = [], min(self.rules["counts"][0], self.rules["guests like"]), self.memory.feeling
        if not self.social.whole:
            self.social._load([me])
        for other in sorted(self.of.get(me, ())):
            pair = (me, other) if me < other else (other, me)
            side = pair[0] != me
            if max(self.bonds[pair][2 + side], feeling(me, other) >> 7 & 127) < least and not self._together(me, other):
                continue
            if self.memory.here(other, at):
                stand, *felt, _ = self._stand(pair, at)
                found.append((other, stand.fond[side], stand.known, felt[side] >> 14 & 127, stand.highest[side]))
        return found

    def counts(self, fond: int, known: int) -> bool:
        """Whether somebody with this affection counts the other as a friend."""
        least_fond, least_known = self.rules["counts"]
        return fond >= least_fond and known >= least_known

    def _full(self, me: int, at: int, friends: int | None = None) -> bool:
        """Whether somebody has as many friends as they want. Those are counted only as far as that takes."""
        enough = wanted(self.seed, me, self.rules)
        if friends is not None:
            return friends >= enough
        known = self.of.get(me, ())
        if len(known) < enough:
            return False
        least_fond, least_known = self.rules["counts"]
        feeling = self.memory.feeling
        if not self.social.whole:
            self.social._load([me])
        for other in known if enough else ():
            # Affection only grows while two meet regularly, so most are known without working anything out.
            if feeling(me, other) >> 7 & 127 < least_fond and not self._together(me, other):
                continue
            if self.memory.here(other, at):
                pair = (me, other) if me < other else (other, me)
                stand, *_ = self._stand(pair, at)
                if stand.fond[pair[0] != me] >= least_fond and stand.known >= least_known:
                    enough -= 1
                    if not enough:
                        break
        return not enough

    # One free moment

    def _fit(self, one: int, two: int, at: int) -> bool:
        """Whether these two may spend time together of their own accord. CONFIRMED: adults meet adults, and the young
        the young. Relatives have ties of their own."""
        grown = self.memory.grown(one, at)
        return (grown == self.memory.grown(two, at) and self._old_enough(one, at) and self._old_enough(two, at)
                and not self.memory.family(one, two))

    def _old_enough(self, npc_id: int, at: int) -> bool:
        return self.memory.grown(npc_id, at) or self.social.teen_from(npc_id) <= at

    def turn(self, at: int, me: int, which: int) -> bool:
        """Whether this free moment goes to friends."""
        rules = self.rules
        goes, what, way, one, two, three, whom, _ = self.raw(self.seed, me, "friends", which, 8)
        if (goes >> 11) * UNIT >= rules["share"] or not self._old_enough(me, at):
            return False
        views, lean, weights = self.views(me, at), self.social.choice.lean, rules["moments"]
        mine = [self.regulars[number] for number in self.mine.get(me, ())]
        friends = [other for other, fond, known, _, _ in views if self.counts(fond, known)]
        inviting, why = lean(me, INVITING)
        full = weights["enough company"] if self._full(me, at, len(friends)) else 1.0
        # Somebody they once counted as a friend, and see no more.
        missed = [(other, float(fond)) for other, fond, _, sore, highest in views if highest >= rules["counts"][0]
                  and sore < rules["slowly"]["hurt from"] and not self._together(me, other) and self._fit(me, other, at)
                  and self.memory.share(me, other, at) not in _NEAR]
        options = [("invite", weights["invite"] * full, inviting), ("let be", weights["let be"], 1.0)]
        if missed:
            options.append(("again", weights["again"] * min(3, len(missed)), inviting))
        small = [regular for regular in mine if len(regular.members) < MOST]
        if small:
            options.append(("bring", weights["bring"], inviting))
        if mine:
            moods = [(self._mood(regular, me, views), regular) for regular in mine]
            mood, worst = min(moods, key=lambda one: (one[0], one[1].id))
            options.append(("stop", max(weights["stop"] / 4, weights["stop"] - mood / 4), 1 / lean(me, KEEPING_ON)[0]))
        # An adult asks everybody they like well enough, friends or not.
        liked = [other for other, fond, _, sore, _ in views if fond >= rules["guests like"] and sore < rules["slowly"]["hurt from"]
                 ] if self.memory.grown(me, at) else []
        if len(liked) >= rules["guests"][0]:
            options.append(("gathering", weights["gathering"], inviting))
        chosen, whom = decide(options, (what >> 11) * UNIT), (whom >> 11) * UNIT
        if chosen == "invite":
            shares = tuple((one >> 11) * UNIT for one in (one, two, three))
            for roll in ((way >> 11) * UNIT, *shares):  # somebody else, if it is a relative or they meet regularly anyway
                found = self.social.choice.whom(at, me, which, roll, shares)
                if found is not None and self._fit(me, found[0], at) and not self._together(me, found[0]):
                    self.invite(at, me, found[0], found[1], why, "turn", which)
                    return True
            return False  # nobody to invite, and they may still do something else
        elif chosen == "again":
            self._again(at, me, social_rules.pick(missed, whom), why, which)
        elif chosen == "bring":
            self._bring(at, me, small[int(whom * len(small))], friends, why, which)
        elif chosen == "stop":
            self._stop(at, me, worst, self._reason(worst, me, views), None)
        elif chosen == "gathering":
            self._gathering(at, me, liked, which)
        return True

    @staticmethod
    def _mood(regular: Regular, me: int, views: list[tuple]) -> float:
        """How much somebody likes to go there: affection above the middle, less resentment, over all the others."""
        some = [fond - 50 - sore for other, fond, _, sore, _ in views if other in regular.members]
        return sum(some) / len(some) if some else 0.0

    def _reason(self, regular: Regular, me: int, views: list[tuple]) -> str:
        some = [(fond, sore) for other, fond, _, sore, _ in views if other in regular.members]
        if any(sore >= 20 for _, sore in some):
            return "resentment"
        return "" if any(fond >= self.rules["counts"][0] for fond, _ in some) else "little in common"

    # Invitations, and the meeting that follows

    def _encounter(self, at: int, one: int, two: int, tie: str, act: str, answer: str, why: str, their_why: str,
                   drawn: tuple, follows: int | None = None) -> int:
        """One act between two people, which no page tells by itself. Both their feelings and reasons are saved with it."""
        self.settle(one, two, at)
        social = self.social
        social.number = number = social.number + 1
        code = encounters.why_code
        social.changes.act(number, at, one, two, act, answer, False, follows, social.felt(one, two), social.felt(two, one),
                           code(why), code(their_why), drawn)
        row = (number, at, _ACT[act], _ANSWER[answer], _TIE[tie], None, None, None, follows, 0)
        social.saved.append((*row, None) if social.subjects else row)
        return number

    def _says(self, at: int, who: int, asker: int, roll: float, *, later_too: bool = True, what: str = "answers") -> tuple[str, str]:
        """(their answer to an invitation, their strongest reason), from their own side alone."""
        yes, no, put_off = self.rules[what]
        pair = (who, asker) if who < asker else (asker, who)
        if pair in self.bonds:
            stand, *both, _ = self._stand(pair, at)
            fond, felt = stand.fond[pair[0] != who], both[pair[0] != who]
            friend = self.counts(fond, stand.known)
        else:
            friend = False
            felt = self.social.felt(who, asker)
            fond = felt >> 7 & 127
        sore = felt >> 14 & 127
        factor, why = self.social.choice.lean(who, AGREEING)
        full = not friend and self._full(who, at)  # that only makes them slower to take up with somebody new
        yes = max(5, yes + (fond - 50 - sore) / 2) * factor * (self.rules["moments"]["enough company"] if full else 1)
        put_off = put_off if later_too else 0
        roll *= yes + no + put_off
        if roll < yes:
            return "accepted", why or ("fond of them" if fond >= 60 else "")
        if roll < yes + put_off:
            return "put off", ""
        return "refused", "resentment" if sore >= 20 else "has enough company" if full else ""

    def invite(self, at: int, one: int, two: int, tie: str, why: str, label: str, which: int,
               follows: int | None = None) -> None:
        """`one` asks `two` to spend some time together. Accepted, declined or put off."""
        drawn = self.raw(self.seed, one, f"friends invite:{label}", which, 8)
        answer, their_why = self._says(at, two, one, (drawn[0] >> 11) * UNIT, later_too=follows is None)
        number = self._encounter(at, one, two, tie, "invite", answer, why, their_why, drawn, follows)
        days = (drawn[6] >> 11) * UNIT
        if answer == "accepted":
            self._plan(at + DAY + int(days * 13 * DAY), one, two, number, MEET)
        elif answer == "put off":
            self._plan(at + 14 * DAY + int(days * 31 * DAY), one, two, number, ASK_AGAIN)

    def due(self, at: int, one: int, two: int, number: int, what: int) -> None:
        if what == GONE:
            for regular in [self.regulars[number] for number in self.mine.get(one, ())]:
                self._stop(at, one, regular, None, None)
        elif what == MEET:
            self._meet(at, one, two, number)
        elif what == ASK_AGAIN:
            if self._both_here(one, two, at) and self._fit(one, two, at) and not self._together(one, two):
                self.invite(at, one, two, self._tie(one, two, at), "", "again", number, number)
        elif what == MOVE:
            self._move(at, one, number)
        elif what == AT_REGULAR:
            self._at_regular(at, two, number)
        elif what == MAKE_UP:
            self._make_up(at, one, two, number)
        else:
            self._gather(at, one, number)

    def _both_here(self, one: int, two: int, at: int) -> bool:
        return self.memory.here(one, at) and self.memory.here(two, at)

    def _tie(self, one: int, two: int, at: int) -> str:
        return self.memory.share(one, two, at) or "friends"

    def _spot(self, at: int, people: tuple, label: str, which: int) -> int | None:
        """Where some people meet: a place to eat in one of their towns, or None for at home."""
        public, town, spot, *_ = self.raw(self.seed, people[0], f"friends place:{label}", which, 6)
        if (public >> 11) * UNIT >= self.rules["public"]:
            return None
        towns = sorted({self.memory.person(who)[1] for who in people})
        town = towns[int((town >> 11) * UNIT * len(towns))]
        spots, kinds = self.social._opens(town, "Hospitality", at), self.social.kinds
        if kinds and not all(self.memory.grown(who, at) for who in people):
            spots = [place for place in spots if kinds.kinds[place] not in _ALONE_FROM]
        return spots[int((spot >> 11) * UNIT * len(spots))] if spots else None

    def _meet(self, at: int, one: int, two: int, invitation: int) -> None:
        """They spend the time together that they agreed on. If it goes well, they may agree to go on."""
        if not self._both_here(one, two, at):
            return
        rules, drawn = self.rules, self.raw(self.seed, one, "friends meet", invitation, 8)
        self.settle(one, two, at)
        fond = [self.social.felt(*way) >> 7 & 127 for way in ((one, two), (two, one))]
        well = (drawn[0] >> 11) * UNIT < min(0.95, max(0.2, rules["goes well"] + (sum(fond) / 2 - 50) / 100))
        number = self._encounter(at, one, two, self._tie(one, two, at), "meet", "accepted" if well else "none", "", "",
                                 drawn, invitation)
        place = self._spot(at, (one, two), "meet", invitation)
        self._write("INSERT INTO meeting VALUES (?, ?)", (number, place))
        self._met(one, two, at, rules["known after"][0 if well else 1])
        if well and not self._together(one, two) and all(
                (roll >> 11) * UNIT < self._keen(who, whom, at)
                for who, whom, roll in ((one, two, drawn[1]), (two, one, drawn[2]))):
            self.begin_regular(at, (one, two), place, number)
        self._at_meeting(at, (one, two), place, one, "at an invitation", invitation)

    def _at_meeting(self, at: int, there: tuple, place: int | None, key: int, label: str, which: int) -> None:
        """One of those `there` turns to one of the others whom they count as a friend, if there is any. What they do then, and
        why, is decided as in any free moment. Others see it if the meeting is at a public place, and it is always there."""
        if not self.rules.get("at meetings"):
            return
        who, whom, what, *_ = ((number >> 11) * UNIT for number in self.raw(self.seed, key, f"friends {label}", which, 6))
        me = there[int(who * len(there))]
        friends = []
        for other in there:
            pair = (me, other) if me < other else (other, me)
            if other != me and pair in self.bonds:
                stand, *_ = self._stand(pair, at)
                if self.counts(stand.fond[pair[0] != me], stand.known):
                    friends.append(other)
        if not friends:
            return
        other, social = friends[int(whom * len(friends))], self.social
        self.settle(me, other, at)
        act, why = social.choice.act(at, me, other, "friends", social._with_fault(me, other, social.felt(me, other)), what, False)
        if act != "nothing":
            seen = place is not None and social._open(place, at)
            social._act(at, me, other, "friends", act, why, label, which, me, where=(place, True) if seen else None)

    def _keen(self, who: int, whom: int, at: int) -> float:
        """How likely somebody is to want to go on, after a good time."""
        least, span = self.rules["go on"]
        fond = self.social.felt(who, whom) >> 7 & 127
        wants = min(0.95, max(0.02, (fond - least) / span)) * self.rules["already"][min(3, len(self.mine.get(who, ())))]
        known = self.bonds[(who, whom) if who < whom else (whom, who)][0]
        return wants * (1 if self.counts(fond, known) or not self._full(who, at) else self.rules["moments"]["enough company"])

    # Regular meetings, and the groups that come of them

    def begin_regular(self, at: int, people: tuple, place: int | None, number: int | None) -> None:
        for one in people:
            for two in people:
                if one < two:
                    self._met(one, two, at, 0)  # until now they stood without it
        self.regular_id = regular = self.regular_id + 1
        day, every = self.raw(self.seed, people[0], "friends regular", regular, 2)
        self._write("INSERT INTO regular VALUES (?, ?, ?, ?, ?, NULL, ?)", (
            regular, place, int((day >> 11) * UNIT * 7), (1, 2, 4)[int((every >> 11) * UNIT * 3)], at, number))
        self.regulars[regular] = Regular(regular, place, {})
        for who in people:
            self._join(at, who, self.regulars[regular])
        self._next_chance(people[0], regular, 0)

    def _next_chance(self, who: int, regular: int, nth: int) -> None:
        """Nobody is chosen for it yet: `who` only says whose feelings are likely needed."""
        if self.rules.get("at meetings"):
            since, weekday, every = self.conn.execute("SELECT since, weekday, every FROM regular WHERE id = ?", (regular,)).fetchone()
            self._plan(nth_chance(self.seed, regular, since, weekday, every, nth, self.rules["at meetings"]["regular, a year"]),
                       who, nth, regular, AT_REGULAR)

    def _at_regular(self, at: int, nth: int, number: int) -> None:
        regular = self.regulars.get(number)
        if regular is None:
            return  # it is over
        there = tuple(who for who in sorted(regular.members) if self.memory.here(who, at))
        if len(there) > 1:
            self._at_meeting(at, there, regular.place, there[0], f"at regular meeting {number}", nth)
        if number in self.regulars:  # a quarrel may have ended it
            self._next_chance(min(regular.members), number, nth + 1)

    def _join(self, at: int, who: int, regular: Regular) -> None:
        for other in regular.members:
            self._met(who, other, at, 0)
        regular.members[who] = at
        bisect.insort(self.mine[who], regular.id)  # as they are read from a save
        self._write("INSERT INTO regular_member VALUES (?, ?, ?, NULL, NULL, NULL, NULL)", (regular.id, who, at))

    def _stop(self, at: int, who: int, regular: Regular, why: str | None, quarrel: int | None) -> None:
        """Somebody comes no more. With fewer than two left, the meeting is over."""
        people = sorted(regular.members)
        for other in people:
            if other != who:
                self.settle(who, other, at)
        over = len(people) <= 2
        if over:
            self._write("UPDATE regular SET until = ? WHERE id = ?", (at, regular.id))
            del self.regulars[regular.id]
        for one in people if over else [who]:
            self.mine[one].remove(regular.id)
            # Whoever is left over did not decide anything.
            own = (encounters.why_code(why), quarrel) if one == who and why is not None else (None, None)
            self._write("UPDATE regular_member SET left_at = ?, why = ?, quarrel = ? WHERE regular_id = ? AND npc_id = ?"
                              " AND left_at IS NULL", (at, *own, regular.id, one))
        del regular.members[who]

    def _bring(self, at: int, me: int, regular: Regular, friends: list[int], why: str, which: int) -> None:
        """Somebody asks a friend of theirs to come along. So a meeting of two becomes a group."""
        could = [other for other in friends if other not in regular.members
                 and all(self._fit(other, member, at) for member in regular.members)
                 and len(self.mine.get(other, ())) < 3]
        if not could:
            return
        drawn = self.raw(self.seed, me, "friends bring", which, 8)
        other = could[int((drawn[7] >> 11) * UNIT * len(could))]
        answer, their_why = self._says(at, other, me, (drawn[0] >> 11) * UNIT, later_too=False)
        self._encounter(at, me, other, self._tie(me, other, at), "invite", answer, why, their_why, drawn)
        if answer == "accepted":
            self._join(at, other, regular)

    def _again(self, at: int, me: int, other: int, why: str, which: int) -> None:
        """Somebody misses a friend they see no more. If the other stopped coming, they ask why. Otherwise they invite them."""
        tie = self._tie(me, other, at)
        stopped = self.conn.execute(  # nobody is asked twice why they came no more
            "SELECT b.regular_id, b.joined FROM regular_member a JOIN regular_member b ON b.regular_id = a.regular_id"
            " WHERE a.npc_id = ? AND b.npc_id = ? AND b.why IS NOT NULL AND b.asked IS NULL ORDER BY b.left_at DESC LIMIT 1",
            (me, other)).fetchone()
        if stopped is None:
            self.invite(at, me, other, tie, why, "missed", which)
            return
        self._write("UPDATE regular_member SET asked = ? WHERE regular_id = ? AND npc_id = ? AND joined = ?", (at, stopped[0], other, stopped[1]))
        drawn = self.raw(self.seed, me, "friends ask why", which, 8)
        # The other may come back, or let it go.
        answer, their_why = self._says(at, other, me, (drawn[0] >> 11) * UNIT, later_too=False)
        number = self._encounter(at, me, other, tie, "ask why", answer, "misses them", their_why, drawn)
        if answer == "accepted":
            regular = self.regulars.get(stopped[0])
            if regular and me in regular.members and len(regular.members) < MOST:
                self._join(at, other, regular)
            else:
                self.begin_regular(at, (me, other), self._spot(at, (me, other), "resumed", number), number)

    def quarreled(self, at: int, one: int, two: int, number: int) -> None:
        """Right after an argument. If the two meet regularly, they may make up at their next meeting first."""
        if not (self.rules.get("at meetings") or {}).get("make up first") or self.meeting_again:
            self._stay_or_stop(at, one, two, number)
            return
        times = [next_time(at, *self.conn.execute("SELECT since, weekday, every FROM regular WHERE id = ?", (regular,)).fetchone())
                 for regular in self.mine.get(one, ()) if regular in self.mine.get(two, ())]
        if times:
            self._plan(min(times), one, two, number, MAKE_UP)

    def _make_up(self, at: int, one: int, two: int, quarrel: int) -> None:
        """Two who quarreled see each other at their regular meeting again. One of them may apologize, or argue again, as
        social.py has it for any two who meet again (_again). Then each decides whether to go on coming."""
        together = [self.regulars[number] for number in self.mine.get(one, ()) if number in self.mine.get(two, ())]
        if not together or not self._both_here(one, two, at):
            return
        social = self.social
        first, *rolls = ((number >> 11) * UNIT for number in self.raw(self.seed, one, "friends make up", quarrel, 6))
        days = [next_time(at - DAY, *self.conn.execute("SELECT since, weekday, every FROM regular WHERE id = ?", (
            regular.id,)).fetchone()) for regular in together]
        place = next((regular.place for regular, day in zip(together, days) if day == at), None)
        seen = place is not None and social._open(place, at)
        for me, other, roll in ((one, two, rolls[0]), (two, one, rolls[1]))[::1 if first < 0.5 else -1]:
            felt = social.felt(me, other)
            opened = (felt ^ MARK) >> OPEN
            if opened > quarrel:
                return  # they have quarreled since, and decide after that one
            if opened != quarrel:
                continue  # it is settled for them
            self.settle(me, other, at)
            act, why = social.choice.act(at, me, other, "friends", social._with_fault(me, other, social.felt(me, other)), roll, True)
            if act != "nothing":
                self.meeting_again = True
                social._act(at, me, other, "friends", act, why, "friends make up", quarrel, me, where=(place, True) if seen else None)
                self.meeting_again = False
                if act == "argue":
                    return  # and each has decided
                break
        self._stay_or_stop(at, one, two, quarrel)

    def _stay_or_stop(self, at: int, one: int, two: int, number: int) -> None:
        """Each of two who meet regularly may stop coming because of this quarrel. That is how friends fall out."""
        for regular in [self.regulars[n] for n in self.mine.get(one, ()) if n in self.mine.get(two, ())]:
            for who, other, roll in zip((one, two), (two, one), self.raw(
                    self.seed, one, f"friends quarrel:{regular.id}", number, 2)):
                if regular.id not in self.regulars or who not in regular.members or other not in regular.members:
                    continue
                sore = self.social.felt(who, other) >> 14 & 127
                least, span = self.rules["falls out"]
                if (roll >> 11) * UNIT < max(0, (sore - least) / span) / self.social.choice.lean(who, ACCEPTING)[0]:
                    self._stop(at, who, regular, "the quarrel", number)

    # Gatherings

    def _gathering(self, at: int, host: int, liked: list[int], which: int) -> None:
        """An adult asks those they like. Each decides alone. No belief about why anybody did not come or was
        not asked is made here: who learns what is a later step."""
        last = self.conn.execute("SELECT 1 FROM gathering WHERE host_id = ? AND made > ?", (host, at - 300 * DAY)).fetchone()
        least, most = self.rules["guests"]
        guests = [who for who in liked if self._fit(host, who, at)][:most]
        if last or len(guests) < least:
            return
        self.gathering_id = number = self.gathering_id + 1
        when, moved, moves, *_ = self.raw(self.seed, host, "friends gathering", which, 6)
        day = at + 14 * DAY + int((when >> 11) * UNIT * 28 * DAY)
        place = self._spot(at, (host,), "gathering", which)
        self._write("INSERT INTO gathering VALUES (?, ?, ?, ?, ?, 0)", (number, host, place, at, day))
        self._write("INSERT INTO gathering_day VALUES (?, 1, ?, ?)", (number, at, day))
        for who in guests:
            self._write("INSERT INTO gathering_guest VALUES (?, ?, 1, ?, 0, 0, 0)", (
                number, who, self._comes(at, who, host, number, 1)))
        if (moved >> 11) * UNIT < self.rules["moved"]:
            self._plan(at + DAY + int((moves >> 11) * UNIT * 11 * DAY), host, 0, number, MOVE)
        else:
            self._plan(day, host, 0, number, GATHER)

    def _comes(self, at: int, who: int, host: int, number: int, day: int) -> int:
        answer, _ = self._says(at, who, host, self.draw(self.seed, who, f"friends guest:{number}", day), what="guests answer")
        return {"accepted": COMING, "refused": NOT_COMING, "put off": NO_ANSWER}[answer]

    def _move(self, at: int, host: int, number: int) -> None:
        """The host finds another day, tells everybody, and everybody answers again."""
        day, = self.conn.execute("SELECT held_at FROM gathering WHERE id = ?", (number,)).fetchone()
        later_day = day + DAY * (1 + int(self.draw(self.seed, host, "friends moved", number) * 14))
        self._write("INSERT INTO gathering_day VALUES (?, 2, ?, ?)", (number, at, later_day))
        self._write("UPDATE gathering SET held_at = ? WHERE id = ?", (later_day, number))
        for who, in self.conn.execute("SELECT npc_id FROM gathering_guest WHERE gathering_id = ? ORDER BY npc_id", (number,)).fetchall():
            self._write("UPDATE gathering_guest SET told = 2, answer = ? WHERE gathering_id = ? AND npc_id = ?", (
                self._comes(at, who, host, number, 2), number, who))
        self._plan(later_day, host, 0, number, GATHER)

    def _gather(self, at: int, host: int, number: int) -> None:
        if not self.memory.here(host, at):
            return
        rules, came = self.rules, []
        guests = self.conn.execute("SELECT npc_id, answer FROM gathering_guest WHERE gathering_id = ? ORDER BY npc_id", (number,)).fetchall()
        for who, answer in guests:
            comes = self.draw(self.seed, who, "friends comes", number) < rules["comes"][answer]
            if comes and self.memory.here(who, at):
                came.append(who)
        for who, answer in guests:
            # Who came likes the other a little more. Nobody at all came: that hurts about those who had said yes.
            by = rules["gathered"] if who in came else 0
            hosts = by if who in came else -rules["let down"] if not came and answer == COMING else 0
            if who in came:
                self._met(host, who, at, rules["known after"][1])
            elif hosts:
                self.settle(host, who, at)
            for one, two, change in ((who, host, by), (host, who, hosts)):
                if change:
                    felt = self.social.felt(one, two)
                    self._feels(one, two, felt, felt & 127, (felt >> 7 & 127) + change)
            if who in came:
                self._write("UPDATE gathering_guest SET came = 1, fond = ?, host_fond = ? WHERE gathering_id = ? AND npc_id = ?",
                            (by, hosts, number, who))
            elif hosts:
                self._write("UPDATE gathering_guest SET host_fond = ? WHERE gathering_id = ? AND npc_id = ?", (hosts, number, who))
        self._write("UPDATE gathering SET came = ? WHERE id = ?", (len(came), number))
        # Friends of a friend get talking: each guest with one other.
        for who in came if len(came) > 1 else ():
            others = [one for one in came if one != who]
            other = others[int(self.draw(self.seed, who, "friends talks", number) * len(others))]
            if not self.memory.family(who, other):
                self._met(who, other, at, rules["known after"][1])
        if came:
            place, = self.conn.execute("SELECT place FROM gathering WHERE id = ?", (number,)).fetchone()
            self._at_meeting(at, (host, *came), place, host, "at a gathering", number)


# The start of a world

def begin(store: Store, rules: dict, groups: list[list[int]], kinds) -> None:
    """Friendships from before 2026, from ties that exist: coworkers, neighbors and former schoolmates, and among the
    young schoolmates. No quarrel is invented. `groups` are the households of each group of neighbors."""
    find, seed = store.conn.execute, store.seed
    people = {row[0]: row[1:] for row in find(
        "SELECT id, birth_time, region_id, household_id FROM npc WHERE death_time IS NULL ORDER BY id")}
    ages = {who: calendar.age(row[0], 0) for who, row in people.items()}
    work = {who: (place, started) for who, place, started in find(
        "SELECT npc_id, workplace_id, started FROM job WHERE started < 0 AND (ended IS NULL OR ended >= 0)")}
    family = collections.defaultdict(set)
    parents = collections.defaultdict(set)
    for one, two, kind in find("SELECT from_id, to_id, kind FROM family_edge"):
        family[one].add(two)
        family[two].add(one)
        if kind in ("biological", "adoptive"):
            parents[one].add(two)
    for children in parents.values():
        for one in children:
            family[one] |= children
    @functools.cache
    def school_town(home: int, year: int) -> int:
        """Where those who began in this year go to school now, or went last: Fairmont's older pupils go to Millbrook."""
        found = kinds.schools(home, year, 0) if kinds else ()
        return kinds.towns[found[0]] if found else home

    pools = collections.defaultdict(list)
    near = {house: number for number, houses in enumerate(groups) for house in houses}
    for who, (born, home, house) in people.items():
        if ages[who] < 6:
            continue
        grown = ages[who] >= GROWN
        year = calendar.school_begins(calendar.to_date(born))
        pools["schoolmates", grown, school_town(home, year), year].append(who)
        if grown:
            pools["neighbors", near[house]].append(who)
            if who in work:
                pools["coworkers", work[who][0]].append(who)

    def around(who: int, kind: str) -> list[int]:
        born, home, house = people[who]
        if kind == "coworkers":
            return pools.get(("coworkers", work[who][0]), []) if who in work else []
        if kind == "neighbors":
            return pools.get(("neighbors", near[house]), []) if ages[who] >= GROWN else []
        year = calendar.school_begins(calendar.to_date(born))
        return [one for middle in (year - 1, year, year + 1)
                for one in pools.get(("schoolmates", ages[who] >= GROWN, school_town(home, year), middle), ())]

    def strangers(one: int, two: int) -> bool:
        return one != two and people[one][2] != people[two][2] and two not in family[one]

    start, friends, pairs = rules["at the start"], collections.defaultdict(set), {}
    room = {who: max(wanted(seed, who, rules), ages[who] < GROWN) for who in people if ages[who] >= 6}
    order = sorted(room, key=lambda who: (draw(seed, who, "friends order", 0), who))
    rolls = {who: stream(seed, who, "friends at the start") for who in order if room[who]}
    around_of: dict[int, list] = {}
    for _ in range(start["tries"]):
        for who in order:
            if len(friends[who]) >= room[who]:
                continue
            if who not in around_of:
                around_of[who] = [(kind, weight, found) for kind, weight in start["from"].items()
                                  if len(found := around(who, kind)) > 1]
            if not around_of[who]:
                continue
            roll = rolls[who]
            kind, _, found = social_rules.pick([(row, row[1]) for row in around_of[who]], roll())
            other = found[int(roll() * len(found))]
            if strangers(who, other) and other not in friends[who] and len(friends[other]) < room[other]:
                friends[who].add(other)
                friends[other].add(who)
                pairs[min(who, other), max(who, other)] = kind

    def first_day(one: int, two: int, kind: str) -> int:
        """Since when these two could have been meeting."""
        since = [calendar.add_years(people[who][0], GROWN if ages[who] >= GROWN and kind != "schoolmates" else FROM_AGE) for who in (one, two)]
        if kind == "coworkers":
            since += [work[one][1], work[two][1]]
        return max(since)

    bonds, feelings = {}, []

    def bond(one: int, two: int, close: bool) -> None:
        values = [(number >> 11) * UNIT for number in draw_raw(seed, one, f"friends bond:{two}", 0, 8)]
        known_at, fond_at, trust_at = start["known"], start["fond"], start["trust"]
        if not close:
            known_at, fond_at = start["known, others"], start["fond, others"]

        def within(limits: list, value: float) -> int:
            return int(limits[0] + (limits[1] - limits[0] + 1) * value)

        known, fond = within(known_at, values[0]), [within(fond_at, values[1]), within(fond_at, values[2])]
        if close and values[3] < start["one-sided"]:  # one of them sees it differently
            fond[values[3] * 1000 % 1 < 0.5] = within(start["fond, others"], values[4])
        highest = [min(100, one + int(8 * value)) for one, value in zip(fond, (values[5], values[6]))]
        bonds[one, two] = (one, two, known, known, *highest, 0)
        for who, whom, like, value in ((one, two, fond[0], values[7]), (two, one, fond[1], values[4])):
            feelings.append((who, whom, within(trust_at, value), like, 0, 0, None))

    for (one, two), kind in sorted(pairs.items()):
        bond(one, two, True)
    regulars, members, taken, too_new = [], [], collections.Counter(), -120 * DAY  # a habit is older than that

    @functools.cache
    def spots_of(town: int, grown: bool) -> list[int]:
        """Where people of this town may eat at the start."""
        found = [place for place, sector in find(
            "SELECT id, sector FROM workplace WHERE region_id = ? AND closing_at IS NULL ORDER BY id", (town,))
            if (kinds.scene(place) if kinds else sector) == "Hospitality"]
        return [place for place in found if grown or not kinds or kinds.kinds[place] not in _ALONE_FROM]

    def meeting(people_there: list[int], earliest: int, key: str) -> None:
        when, public, spot, day, every = draw_raw(seed, people_there[0], key, people_there[1], 5)
        since = earliest + int((when >> 11) * UNIT * (-90 * DAY - earliest))
        place = None
        if (public >> 11) * UNIT < rules["public"]:
            spots = spots_of(people[people_there[0]][1], min(ages[who] for who in people_there) >= GROWN)
            place = spots[int((spot >> 11) * UNIT * len(spots))] if spots else None
        number = len(regulars) + 1
        regulars.append((number, place, int((day >> 11) * UNIT * 7), (1, 2, 4)[int((every >> 11) * UNIT * 3)], since, None, None))
        members.extend((number, who, since, None, None, None, None) for who in people_there)
        taken.update(people_there)

    # Groups first: somebody and two to four of their friends, who then know each other too.
    for who in sorted(friends):
        value, size = (number * UNIT for number in (n >> 11 for n in draw_raw(seed, who, "friends group", 0, 2)))
        if ages[who] < FROM_AGE or value >= start["group"] or taken[who]:
            continue
        some = [one for one in sorted(friends[who]) if ages[one] >= FROM_AGE and not taken[one]][:2 + int(size * 3)]
        there = [who]
        for one in some:
            if all(strangers(one, other) for other in there):
                there.append(one)
        if len(there) < 3:
            continue
        there.sort()
        found = [(one, two) for one in there for two in there if one < two]
        earliest = max(first_day(*pair, pairs.get(pair, "neighbors")) for pair in found)
        if earliest > too_new:
            continue
        for pair in found:
            if pair not in bonds:
                bond(*pair, False)
        meeting(there, earliest, "friends group since")
    for (one, two), kind in sorted(pairs.items()):
        if min(ages[one], ages[two]) >= FROM_AGE and max(taken[one], taken[two]) < 2 and draw(
                seed, one, f"friends habit:{two}", 0) < start["regular"] and first_day(one, two, kind) <= too_new:
            meeting([one, two], first_day(one, two, kind), "friends regular since")
    chances, first_member = [], {}
    for number, who, *_ in members:
        first_member.setdefault(number, who)
    for number, _, weekday, every, since, *_ in regulars if rules.get("at meetings") else ():
        a_year = rules["at meetings"]["regular, a year"]
        nth = max(0, int(-since * a_year / YEAR) - 1)
        while (at := nth_chance(seed, number, since, weekday, every, nth, a_year)) <= 0:
            nth += 1
        chances.append((at, first_member[number], nth, number, AT_REGULAR))
    with store.transaction():
        many = store.conn.executemany
        many("INSERT INTO bond VALUES (?, ?, ?, ?, ?, ?, ?)", sorted(bonds.values()))
        many("INSERT INTO feeling VALUES (?, ?, ?, ?, ?, ?, ?)", sorted(feelings))
        many("INSERT INTO regular VALUES (?, ?, ?, ?, ?, ?, ?)", regulars)
        many("INSERT INTO regular_member VALUES (?, ?, ?, ?, ?, ?, ?)", members)
        many("INSERT INTO friend_due VALUES (?, ?, ?, ?, ?)", chances)
