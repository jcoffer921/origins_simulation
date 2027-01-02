"""People act towards each other of their own accord (M3 part 1): help, arguments, apologies, and
children's games. A brother or sister may stand up for someone in a quarrel outside the school.

Someone turns to another person in a moment of their own initiative that work left free
(docs/superpowers/specs/2026-12-27-sharing-initiative.md). Nothing gives anyone extra moments, and
nothing here reads bookmarks, what a player looks at, or how quiet a life has been.

The step runs after each page of the engine and inside its transaction, over the free moments of
that page and the meetings that came due, in the order of time. It reads every job, school and
household as it stood just before that second, never as it stands at the end of the page, so
stepping, page length and reopening change nothing. It writes to its own tables only, so work goes
on exactly as without it. Both versions of the engine use this one.

Each side keeps to itself. A choice reads the chooser's own feelings and reasons, and what the
other visibly did.

Whom somebody turns to and what they do is chosen in social_choice.py. What that changes between
them is in social_changes.py. What the step remembers about people is in social_memory.py, which
only holds facts. It is read again only where it changed (docs/benchmarks/stage1a-social-speed.md).
"""
import collections
import functools
import heapq
from array import array

from origin.config import Config
from origin.engine import (
    calendar, friends, places, social_changes, social_choice, social_memory, social_rules,
    versions)
from origin.engine.changed import Changed
from origin.engine.clock import DAY, HOUR, YEAR
from origin.engine.job_rules import first_working_time
from origin.engine.rng import UNIT, draw, draw_raw
from origin.engine.social_choice import CLOSE
from origin.engine.social_memory import FAULT, MARK, OPEN, OWN, THEIR
from origin.engine.social_rules import (
    ACCEPTING, AGREEING, APOLOGIZING, ARGUING, QUALITIES, STANDING_UP, decide, says_yes)
from origin.store import encounters
from origin.store.db import Store
from origin.store.work import LEFT, LOST
from origin.world import lines

FROM_AGE = 6  # CONFIRMED: nobody younger turns to others or is turned to
TEEN = 13  # CONFIRMED: from here on they play only with a brother or sister under it
GROWN = 18
NEIGHBORS = 10  # CONFIRMED: households in a group, which is fixed and never shown
FORMER_YEARS = 5  # CONFIRMED: how long the people of someone's last workplace count (A-05)
INDOORS = ("Business", "Hospitality")  # CONFIRMED: inside these is a public place
_SCHOOL_YEARS = 20  # nobody at school began longer ago
_BATCH = 500
_TO_BE_FOUND = object()  # a place that is not known yet
# So that a large world needs little memory: moments worked through before saving, and feelings that
# then stay in memory, in about 32 bytes each with the Rust part and 90 without. Neither changes
# anything that happens.
_AT_ONCE, _KEPT = 40_000, {"rust": 5_000_000, "python": 1_500_000}
_QUARRELS = 10_000  # the same for quarrels
_FEELING = ("SELECT from_id, to_id, trust | (affection << 7) | (resentment << 14)"
            f" | (ifnull(open, 0) << {OPEN}) | {MARK}, -times FROM feeling")
_TIE = {tie: number for number, tie in enumerate(encounters.TIES)}
_ACT = {act: number for number, act in enumerate(lines.ACTS)}
_ANSWER = {answer: number for number, answer in enumerate(lines.ANSWERS)}
_SUBJECT = {subject: number for number, subject in enumerate(lines.SUBJECTS)}
_PRIVATE = {_SUBJECT[subject] for subject in lines.PRIVATE}
_WHY = {(reason, state): encounters.why_code(reason, state)
        for reason in encounters.REASONS for state in encounters.STATES}


@functools.lru_cache(maxsize=50_000)  # the same people are read again in every advance
def birthdays(born: int) -> tuple[int, int, int]:
    """The first second at which they are 6, 13 and 18."""
    return tuple(first_working_time(born, age) for age in (FROM_AGE, TEEN, GROWN))


@functools.lru_cache(maxsize=1)
def _neighbors(draw, seed: int, households: tuple[tuple[int, int], ...]) -> list[list[int]]:
    """The groups of neighbors: which households are in each, from (household, settlement)."""
    places, groups = collections.defaultdict(list), []
    for house, region in households:
        places[region].append((draw(seed, house, "neighbors", 0), house))
    for houses in places.values():
        houses.sort()
        groups += ([house for _, house in houses[first:first + NEIGHBORS]]
                   for first in range(0, len(houses), NEIGHBORS))
    return groups


def neighbors_of(store: Store) -> list[list[int]]:
    """The households of each group of neighbors."""
    return _neighbors(draw, store.seed, tuple(store.conn.execute("SELECT id, region_id FROM household")))


def active(store: Store) -> bool:
    """Whether the people of this world act towards each other. Not in a prepared example."""
    if store.scheduling != "event":
        return False
    has, example = encounters.has_social_life(store.conn)
    return has and not example


class Social:
    """What the step keeps in memory during one advance. All of it is in the save as well."""

    def __init__(self, store: Store, config: Config, since: int):
        """Everyone who was alive at `since`, the beginning of the page just run, or is now."""
        self.store, self.conn, self.seed = store, store.conn, store.seed
        self.rules = config.social
        self.stands_up = "sibling" in self.rules  # not in a world from before step 4
        self.subjects = self.rules.get("subjects")  # nor these in one from before subjects
        self.possible: dict[tuple, list] = {}  # see _possible
        self.kinds = places.read(self.conn)  # None before J2a
        self.kept = _KEPT[versions.chosen()]
        self._read_people(since)
        self.next_new = social_memory.ALWAYS  # when the first child born since then turns 6
        numbered = lines.of_world(self.conn)
        self.lines = lines.to_choose_from(self.conn)
        self.numbers = {line.code: number for number, line in numbered.items()}
        self.codes = {number: line.code for number, line in numbered.items()}
        # encounter -> (place, inside, line code, who began, the other, whether it was an argument, and
        # what about).
        # It holds what may be left open between two: arguments, and being turned away.
        self.quarrels: dict[int, tuple] = {}
        # A line for asking to join may need an earlier game.
        self.games_matter = any(line.act == "join" and line.after for line in self.lines.lines)
        self.number, = self.conn.execute("SELECT COALESCE(MAX(id), 0) FROM encounter").fetchone()
        self.whole = False  # whether everyone's feelings are in memory
        self.read: int | None = None  # work and school are known up to this time
        # Where the older pupils of a town without their school go: known for those who began before this year. Worlds
        # from before 2027-01-02 go on as if they stayed at home.
        self.classes_known: int | None = None
        self._clear()
        # Not in a world from before step 3 of the friends plan.
        self.friends = friends.Friends(self) if self.rules.get("friends") and self.conn.execute(
            "SELECT 1 FROM sqlite_master WHERE name = 'bond'").fetchone() else None

    def _clear(self) -> None:
        self.saved, self.due, self.games = [], [], []

    # What is known about people

    def after(self, what: Changed) -> None:
        """A command in the middle of a page. Work and school are read by date anyway."""
        for npc_id, _, _ in what.died:
            self.memory.died(npc_id, self.store.sim_time)
            if self.friends:
                self.friends.died(npc_id, self.store.sim_time)
        for _, born, _ in what.born:
            self.next_new = min(self.next_new, birthdays(born)[0])

    def grown_up_by(self, until: int) -> bool:
        """Whether somebody born since this was read is old enough by now to take part, so that it
        has to be read again. In a long advance that is about once in six years."""
        return self.next_new <= until

    def _read_people(self, since: int) -> None:
        find = self.conn.execute
        named = ", ".join(map(str, social_rules.NAMES))
        now = (since,)  # whoever died before it takes part in nothing
        # Both versions of these, of the choices and of the changes below answer alike. All other rules are here.
        rust = versions.part()[0] if versions.chosen() == "rust" else None
        self.raw, self.draw = (rust.draw_raw, rust.draw) if rust else (draw_raw, draw)
        self.memory = (rust or social_memory).Memory(
            lambda time: calendar.to_date(time).year, FORMER_YEARS)
        traits: dict[int, tuple] = {}
        for npc_id, trait in find(f"SELECT npc_id, trait_id FROM trait WHERE trait_id IN ({named})"
                                  " ORDER BY npc_id, trait_id"):
            traits[npc_id] = (*traits.get(npc_id, ()), trait)
        # Everyone's qualities, one person after another, and where each person's are. First the average.
        qualities, minds = array("d", (0.5,) * len(QUALITIES)), {}
        for npc_id, *own in find(
                f"SELECT npc_id, {', '.join(QUALITIES)} FROM psychology WHERE npc_id IN"
                " (SELECT id FROM npc WHERE death_time IS NULL OR death_time >= ?)", now):
            minds[npc_id] = len(qualities)
            qualities.extend(own)
        sets = {of: social_rules.leanings(frozenset(map(social_rules.NAMES.get, of)))
                for of in set(traits.values())}  # one for each set of traits, for all who have it
        leaning = {npc_id: sets[of] for npc_id, of in traits.items()}
        self.number_of_people = self.memory.people(
            find("SELECT id, birth_time, death_time, region_id, household_id FROM npc"
                 " WHERE death_time IS NULL OR death_time >= ? ORDER BY id", now),
            now[0] - (GROWN + 1) * 366 * DAY, birthdays)
        self.choice = (rust or social_choice).Choice(
            self.memory, self.seed, self.rules, social_choice.ways(self.rules["reach"]),
            social_choice.table(social_choice.OPTIONS, self.rules["acts"]), minds, qualities, leaning,
            social_rules.leanings(frozenset()), QUALITIES)
        self.changes = (rust or social_changes).Changes(self.memory, self.rules)
        # Everyone in a household ever made counts, so a group never shifts when somebody dies.
        self.memory.neighbors(_neighbors(self.draw, self.seed, tuple(
            find("SELECT id, region_id FROM household"))))
        self.memory.families(find(
            "SELECT from_id, to_id FROM family_edge WHERE kind IN ('biological', 'adoptive')"))

    def _read_facts(self, since: int, until: int) -> None:
        """Work, school and workplaces, for every date from `since` to `until`. After the first time
        only what changed: a job or school that began or ended since then."""
        find = self.conn.execute
        if self.read is None:
            # Of those with no job now, only the last one can matter.
            work = ("ended IS NULL OR ended >= ?", (since - FORMER_YEARS * YEAR,))
            school = "ended IS NULL OR ended >= ?", (since,)
        else:
            work = school = "started >= ? OR ended >= ?", (self.read, self.read)
        jobs = find(f"SELECT npc_id, workplace_id, started, ended FROM job WHERE {work[0]}"
                    " ORDER BY npc_id, started", work[1])
        pupils = find("SELECT npc_id, started, ended FROM education WHERE occupation = 0"
                      f" AND ({school[0]}) ORDER BY npc_id", school[1])
        if self.friends and self.read is not None:
            jobs, pupils = jobs.fetchall(), pupils.fetchall()
            self.friends.changed_lives(jobs, pupils)
        self.memory.work(jobs, since)
        if self.kinds and self.rules.get("school_towns"):
            first, last = calendar.to_date(since).year - _SCHOOL_YEARS, calendar.to_date(until).year + 1
            self.memory.moves(self.kinds.moves(range(max(first, self.classes_known or first), last)))
            self.classes_known = last
        self.memory.pupils(pupils)
        self.read = until
        self.places = {row[0]: row[1:] for row in find(
            "SELECT id, region_id, sector, closing_at FROM workplace ORDER BY id")}
        # Since J2a what counts is which lines fit there, by the kind of place, and not the sector.
        if self.kinds:
            self.kinds = places.read(self.conn)
            self.places = {place: (town, self.kinds.scene(place), closing)
                           for place, (town, _, closing) in self.places.items()}
        self.open: dict[tuple, tuple] = {}  # see _opens
        self.of_town = collections.defaultdict(list)
        for place, (region, sector, _) in self.places.items():
            self.of_town[region, sector].append(place)
        # Those that opened in this stretch. An event's number follows its date.
        before = find("SELECT id FROM event WHERE sim_time < ? ORDER BY id DESC LIMIT 1",
                      (since,)).fetchone()
        self.opened = dict(find(
            "SELECT json_extract(payload, '$.workplace'), sim_time FROM event WHERE id > ?"
            " AND kind = 'workplace_opened'", (before[0] if before else 0,)).fetchall())

    # Facts of one date. Each is as it stood just before that second.

    def _open(self, place: int, at: int) -> bool:
        closing = self.places[place][2]
        return self.opened.get(place, at - 1) < at and (closing is None or closing >= at)

    def _opens(self, town: int, sector: str, at: int) -> list[int]:
        """Every place of this kind that is open. Kept until one opens or closes."""
        kept = self.open.get((town, sector))
        if kept is None or not kept[0] <= at < kept[1]:
            places = self.of_town.get((town, sector), ())
            edges = [time + 1 for place in places for time in (
                self.opened.get(place), self.places[place][2]) if time is not None]
            kept = self.open[town, sector] = (
                max((edge for edge in edges if edge <= at), default=-social_memory.ALWAYS),
                min((edge for edge in edges if edge > at), default=social_memory.ALWAYS),
                [place for place in places if self._open(place, at)])
        return kept[2]

    # Feelings

    def _load(self, wanted: list[int] | None) -> None:
        """The feelings of some people, or None for everyone."""
        if self.whole:
            return
        find = self.conn.execute
        if wanted is None:
            self.memory.forget()
            self.memory.missing(None)
            self.memory.keep(find(f"{_FEELING} ORDER BY from_id"))
            self.memory.newest(find("SELECT npc_id, encounter_id FROM last_encounter"))
            self.whole = True
            return
        wanted = self.memory.missing(wanted)
        for first in range(0, len(wanted), _BATCH):
            ids = wanted[first:first + _BATCH]
            some = f"IN ({', '.join('?' * len(ids))})"
            self.memory.keep(find(f"{_FEELING} WHERE from_id {some} ORDER BY from_id", ids))
            self.memory.newest(find(
                f"SELECT npc_id, encounter_id FROM last_encounter WHERE npc_id {some}", ids))

    def _feeling(self, one: int, two: int, tie: str) -> int:
        """What one person feels about another. How they started is worked out the first time it
        matters, and no quarrel from before the world began is invented. It is kept only once
        something happens between them (_act), so memory never holds more than the save."""
        if not self.whole:
            self._load([one])
        found = self.memory.feeling(one, two)
        if found is not None:
            return found
        close, others, spread = self.rules["starts"]
        least = (close if tie in CLOSE else others) - spread
        trust, affection = self.raw(self.seed, one, f"first feeling:{two}", 0, 2)
        return (MARK | int(least + 2 * spread * ((affection >> 11) * UNIT)) << 7
                | int(least + 2 * spread * ((trust >> 11) * UNIT)))

    def teen_from(self, npc_id: int) -> int:
        """The first second at which they are 13."""
        return birthdays(self.memory.person(npc_id)[0])[1]

    def felt(self, one: int, two: int) -> int:
        """What somebody feels about a person who is no relative."""
        return self._feeling(one, two, "others")

    def _with_fault(self, npc_id: int, other: int, feeling: int) -> int:
        """The same feeling, with whose fault this person thinks the open quarrel was, if there is
        one. That stands on their own side and nobody else's."""
        if not feeling & (OWN | THEIR) and (feeling ^ MARK) >> OPEN:
            why, = self.conn.execute(
                "SELECT why FROM encounter_side WHERE encounter_id = ? AND npc_id = ?",
                ((feeling ^ MARK) >> OPEN, npc_id)).fetchone()
            feeling |= OWN if encounters.why(why)[1] == encounters.OWN_FAULT else THEIR
            self.memory.mark(npc_id, other, feeling)
        return feeling

    def _quarrel(self, number: int) -> tuple:
        if number not in self.quarrels:
            place, inside, line, first, other, act, subject = self.conn.execute(
                "SELECT e.place, e.inside, e.line, s.npc_id, t.npc_id, e.act,"
                f" {'e.subject' if self.subjects else 0} FROM encounter e"
                " JOIN encounter_side s ON s.encounter_id = e.id AND s.role = 0"
                " JOIN encounter_side t ON t.encounter_id = e.id AND t.role = 1 WHERE e.id = ?",
                (number,)).fetchone()
            self.quarrels[number] = (place, bool(inside), self.codes.get(line), first, other,
                                     act == _ACT["argue"], subject or 0)
        return self.quarrels[number]

    # What an argument is about

    def _subject(self, at: int, one: int, two: int, quarrel: int | None, seen: bool, label: str,
                 whose: int, which: int) -> int:
        """What an argument that `one` begins is about, as a number of lines.SUBJECTS. Whoever still
        has an open quarrel with the other takes up that one."""
        if quarrel:
            kept = self.quarrels.get(quarrel)
            subject = kept[6] if kept else self.conn.execute(
                "SELECT subject FROM encounter WHERE id = ?", (quarrel,)).fetchone()[0]
            if subject:  # not being let join has none
                return subject
        memory = self.memory
        work, first, second = memory.job(one, at), memory.grown(one, at), memory.grown(two, at)
        together = work is not None and work == memory.job(two, at)
        home = not seen and memory.share(one, two, at) == "household"
        # Birthdays are looked up for the young only: there are few of them, and it takes time.
        able = together or all(old or birthdays(memory.person(npc_id)[0])[1] <= at
                               for old, npc_id in ((first, one), (second, two)))
        case = first + second, together, able, home, home and first and second and (
            self._lost_work(one, at) or self._lost_work(two, at))
        if case not in self.possible:
            self.possible[case] = self._possible(*case)
        return social_rules.pick(self.possible[case], self.draw(
            self.seed, whose, f"social subject:{label}", which))

    def _possible(self, grown: int, together: bool, able: bool, home: bool,
                  lost_work: bool) -> list[tuple[int, float]]:
        """(subject, its weight) of all that two people can argue about: `grown` of them are grown,
        `together` they work together, `able` that or both are at least 13, `home` they share one and
        nobody else sees it, and `lost_work` one of them is newly out of work there."""
        can = {"a game": grown == 0 or grown == 2 and not together, "whose turn": True,
               "how to do a job": able, "noise or space": True, "chores": home,
               "being out of work": lost_work}
        ages = 3 if together else grown  # which of the weights
        return [(_SUBJECT[subject], weights[ages]) for subject, weights in self.subjects.items()
                if can[subject] and weights[ages]]

    def _lost_work(self, npc_id: int, at: int) -> bool:
        """Whether this person left or lost a job in the past year, has none now and is not retired."""
        if self.memory.job(npc_id, at) is not None:
            return False
        last = self.conn.execute("SELECT ended, why FROM job WHERE npc_id = ? AND ended < ?"
                                 " ORDER BY ended DESC LIMIT 1", (npc_id, at)).fetchone()
        return (last is not None and last[0] >= at - YEAR and last[1] in (LOST, LEFT)
                and self.conn.execute("SELECT 1 FROM retirement WHERE npc_id = ? AND retired_at >= ?"
                                      " AND retired_at < ?", (npc_id, last[0], at)).fetchone() is None)

    # The step

    def step(self, free: list[tuple[int, int, int]], since: int, until: int) -> None:
        """Everything between people from `since` up to and including `until`. `free` are the moments
        of initiative that work did not use: (when, who, which of theirs)."""
        if not free and not self._coming(until) and not (self.friends and self.friends.gone):
            return
        self._read_facts(since, until)
        if len(free) * 4 > self.number_of_people and self.conn.execute(
                "SELECT COUNT(*) FROM feeling").fetchone()[0] <= self.kept:
            self._load(None)  # most of it is needed, and all at once is faster
        free = sorted(free)
        for first in range(0, len(free) or 1, _AT_ONCE):
            some = free[first:first + _AT_ONCE]
            self._stretch(some, until if first + _AT_ONCE >= len(free) else some[-1][0])

    def _coming(self, until: int) -> list[tuple]:
        quarrels = self.conn.execute("SELECT * FROM meeting_due WHERE at <= ?", (until,)).fetchall()
        return quarrels + self.friends.coming(until) if self.friends else quarrels

    def _stretch(self, free: list[tuple[int, int, int]], until: int) -> None:
        coming = self.coming = self._coming(until) + (self.friends.leaving(until) if self.friends else [])
        self.until = until
        heapq.heapify(coming)
        if not self.whole:
            self._load(sorted({row[1] for rows in (coming, free) for row in rows}))
        # Within one second, meetings come first and then moments by person, as in the queue.
        for at, npc_id, which in (*free, (until, None, None)):
            while coming and coming[0][0] <= at:
                due = heapq.heappop(coming)
                if len(due) == 4:
                    self._again(*due)
                else:
                    self.friends.due(*due)
            if npc_id is not None:
                self._turn(at, npc_id, which)
        encounters.write(self.conn, self.saved, *self.memory.rows(), until, self.due)
        if self.friends:
            self.friends.save(until)
        self._clear()
        # All of it is saved, so it can be read again.
        if len(self.quarrels) > _QUARRELS:
            self.quarrels.clear()
        if self.memory.size() > self.kept:
            self.memory.forget()
            self.whole = False

    def _plan(self, *meeting: int) -> None:
        """(when, who, whom, the encounter it is about)."""
        self.plan(meeting, self.due)

    def plan(self, what: tuple, later: list) -> None:
        """In this stretch, or else to be saved for a later one."""
        if what[0] <= self.until:
            heapq.heappush(self.coming, what)
        else:
            later.append(what)

    def _turn(self, at: int, me: int, which: int) -> None:
        """One free moment."""
        turns, way, one, two, three, mishap, whose, what = self.raw(self.seed, me, "social", which, 8)
        if (turns >> 11) * UNIT >= self.rules["turns"] or not self.memory.here(me, at):
            return
        if self.friends and self.friends.turn(at, me, which):
            return
        found = self.choice.whom(at, me, which, (way >> 11) * UNIT, (
            (one >> 11) * UNIT, (two >> 11) * UNIT, (three >> 11) * UNIT))
        if found is None:
            return  # nobody is within reach, and the moment passes
        other, tie, felt = found
        if (mishap >> 11) * UNIT < self.rules["mishap"]:  # something small goes wrong between them
            one, two = (me, other) if (whose >> 11) * UNIT < 0.5 else (other, me)
            factor, why = self.choice.lean(one, APOLOGIZING)
            sorry, silent = self.rules["mishap_apology"]
            if not says_yes(sorry, factor, silent, (what >> 11) * UNIT):
                return
            self._act(at, one, two, tie, "apologize", why, "mishap", which, me, mishap=True)
            return
        felt = self._feeling(me, other, tie) if felt is None else self._with_fault(me, other, felt)
        act, why = self.choice.act(at, me, other, tie, felt, (what >> 11) * UNIT, False)
        if act != "nothing":
            self._act(at, me, other, tie, act, why, "turn", which, me, mine=felt)

    def _again(self, at: int, one: int, two: int, quarrel: int) -> None:
        """Two people who quarreled meet again, because they are near each other anyway. Either may
        apologize, argue again or let it be. Or a brother or sister who saw it asks about it."""
        if not (self.memory.here(one, at) and self.memory.here(two, at)):
            return
        tie = self.memory.share(one, two, at)
        if tie is None:
            return
        if self.stands_up and one not in self._quarrel(quarrel)[3:5]:
            # Asking in private how they are is an offer of help, which they may turn down.
            _, why = self.choice.lean(one, STANDING_UP)
            self._act(at, one, two, tie, "help", why, "ask", quarrel, one, asks=quarrel)
            return
        for me, other in ((one, two), (two, one)):
            felt = self._feeling(me, other, tie)
            if (felt ^ MARK) >> OPEN != quarrel:
                continue  # it is settled for them, or something newer matters more
            roll = self.draw(self.seed, me, "social again", quarrel)
            felt = self._with_fault(me, other, felt)
            act, why = self.choice.act(at, me, other, tie, felt, roll, True)
            if act != "nothing":
                self._act(at, me, other, tie, act, why, "again", quarrel, me, earlier=quarrel,
                          mine=felt)
                return

    # One act, and what each side makes of it

    def _act(self, at: int, one: int, two: int, tie: str, act: str, why: str, label: str,
             which: int, whose: int, *, mishap: bool = False,
             earlier: int | None = None, mine: int | None = None,
             asks: int | None = None, where=_TO_BE_FOUND) -> None:
        """`one` acts and `two` answers, each for their own reasons. The draws are keyed to `whose`
        moment it is, and to which. `mine` is what `one` feels, if that was asked already. `asks` is
        the quarrel that a brother or sister asks about, always in private. `where` is given if the two are
        somewhere already: as `_place` gives it."""
        rules = self.rules
        drawn = self.raw(self.seed, whose, f"social act:{label}", which, 8)
        if self.friends and self.friends.settle(one, two, at):
            mine = None  # what time did to it since it last changed counts first
        if mine is None:
            mine = self._feeling(one, two, tie)
        theirs = self._feeling(two, one, tie)
        answer, outcome, their_why = self._answer(two, act, mishap, theirs, (drawn[0] >> 11) * UNIT)
        no_race = act == "compete" and outcome == "refused"
        if no_race:
            if "refused" not in rules["effects"]["compete"]:  # in an older world it was one
                act = "play"
        elif act == "join" and self.draw(
                self.seed, whose, f"social unseen:{label}", which) < rules["unseen"]:
            answer = "none"  # the two of them know it, but nobody else could tell
        place = None if asks else where if where is not _TO_BE_FOUND else self._place(
            at, one, two, tie, label, whose, which, earlier)
        follows = asks if mishap or act not in ("argue", "apologize") else (mine ^ MARK) >> OPEN or None
        subject = 0
        if act == "argue" and self.subjects:
            subject = self._subject(at, one, two, follows, place is not None, label, whose, which)
            if subject in _PRIVATE:
                place = None
        self.number = number = self.number + 1
        unsettled, again = self.changes.act(
            number, at, one, two, act, outcome, mishap, follows, mine, theirs,
            _WHY["a mishap" if mishap else why, ""], _WHY[their_why, ""], drawn)
        if again:
            self._plan(*again, number)
        line = None
        if place is not None:
            # Which line is chosen comes last, and changes nothing. CONFIRMED: a race that the other
            # does not want reads as a declined game, in plain wording, as a line names its own game.
            line = self.lines.plain("play", "refused").code if no_race else self._line(
                at, one, two, act, answer, place, mishap, follows, label, whose, which, subject)
            if act == "play" and self.games_matter:
                self.games.append((one, two, line))
        if unsettled:
            self.quarrels[number] = (*(place or (None, False)), line, one, two, act == "argue",
                                     subject)
        row = (
            number, at, _ACT[act], _ANSWER[answer], _TIE[tie],
            *((place[0], int(place[1])) if place else (None, None)),
            self.numbers.get(line), follows, int(mishap))
        self.saved.append((*row, subject or None) if self.subjects else row)
        if self.friends and act == "argue":
            self.friends.quarreled(at, one, two, number)
        if (unsettled and self.stands_up and (act == "argue" or answer == "refused")
                and place is not None and not place[1]
                and self.places[place[0]][1] == "Education" and self.memory.classmates(one, two, at)):
            self._sibling(at, one, two, number, place)

    def _sibling(self, at: int, one: int, two: int, quarrel: int, place: tuple[int, bool]) -> None:
        """Two pupils quarreled outside their school, or one was not let join (C-08). A brother or
        sister of one of them may have been there, and stands up for them, asks about it later in
        private or stands back. Nobody is made to be there, and it takes no free moment."""
        memory, rules = self.memory, self.rules["sibling"]
        ones, twos = memory.siblings(one), memory.siblings(two)
        if two in ones or not (ones or twos):
            return
        # Not somebody who is a brother or sister of both.
        could = [(memory.person(i)[0], i, child, third) for mine, others, child, third in (
            (ones, twos, one, two), (twos, ones, two, one)) for i in mine if i not in others
            and memory.here(i, at) and memory.classmates(i, child, at)
            and (not self.kinds or self._belongs(i, place[0], at))
            and memory.share(i, child, at) == "household"]
        for _, me, child, third in sorted(could):  # CONFIRMED: the elder is asked first
            there, what, takes, back, mine_by, theirs_by, third_by, later = self.raw(
                self.seed, me, "social sibling", quarrel, 8)
            if (there >> 11) * UNIT >= rules["there"]:
                continue
            felt, (factor, why) = (
                self._feeling(me, child, "household"), self.choice.lean(me, STANDING_UP))
            act = decide([("stand up", self._fondly(rules["stand up"], felt), factor),
                          ("ask later", rules["ask later"], 1.0),
                          ("stand back", rules["stand back"], 1.0)], (what >> 11) * UNIT)
            if act == "stand back":
                continue
            if act == "ask later":  # the same day
                self._plan(at + HOUR + int((later >> 11) * UNIT * (DAY - HOUR)), me, child, quarrel)
                return
            self._stand_up(at, me, child, third, quarrel, place, felt, why, (
                (takes >> 11) * UNIT, (back >> 11) * UNIT), (mine_by, theirs_by, third_by))
            return

    @staticmethod
    def _fondly(weight: float, felt: int) -> float:
        """A weight that grows with affection and falls with resentment."""
        return max(5, weight + ((felt >> 7 & 127) - 50 - (felt >> 14 & 127)) / 2)

    def _stand_up(self, at: int, me: int, child: int, third: int, quarrel: int,
                  place: tuple[int, bool], felt: int, why: str, rolls: tuple, drawn: tuple) -> None:
        """Three sides, each with only what that child saw. Whether it was welcome is up to whom it
        was for, and what the third does is up to them."""
        rules, effects = self.rules["sibling"], self.rules["effects"]["protect"]
        tie = self.memory.share(third, me, at) or "schoolmates"
        theirs, others = self._feeling(child, me, "household"), self._feeling(third, me, tie)
        factor, glad_why = self.choice.lean(child, AGREEING)
        yes, no = rules["glad"]
        glad = says_yes(self._fondly(yes, theirs), factor, no, rolls[0])
        factor, back_why = self.choice.lean(third, ARGUING)
        yes, no = rules["answers back"]
        back = says_yes(yes, factor, no, rolls[1])
        if others >> 14 & 127 >= 20:
            back_why = "resentment"
        mine, for_child = effects["glad" if glad else "alone"]
        self.number = number = self.number + 1
        for role, one, two, feels, effect, by, reason, state in (
                (0, me, child, felt, mine, drawn[0], why,
                 encounters.WELCOME if glad else encounters.MISREAD),
                (1, child, me, theirs, for_child, drawn[1], glad_why if glad else "",
                 encounters.GLAD if glad else encounters.ALONE),
                (2, third, me, others, effects["answered back" if back else "backed down"], drawn[2],
                 back_why if back else "",
                 encounters.ANSWERED_BACK if back else encounters.BACKED_DOWN)):
            self.changes.feel(number, role, one, two, feels, effect, by, _WHY[reason, state],
                       (feels ^ MARK) >> FAULT)
        line = self._line(at, me, child, "protect", "none", place, False, None, "sibling", me, quarrel,
                          0)
        row = (number, at, _ACT["protect"], _ANSWER["none"], _TIE["household"], place[0],
               int(place[1]), self.numbers.get(line), quarrel, 0)
        self.saved.append((*row, None) if self.subjects else row)

    def _answer(self, npc_id: int, act: str, mishap: bool, felt: int,
                roll: float) -> tuple[str, str, str]:
        """(what others could see of the answer, what it was, this person's strongest reason)."""
        answers = self.rules["answers"]
        affection, resentment = felt >> 7 & 127, felt >> 14 & 127
        if act in ("help", "play", "join", "compete"):
            factor, why = self.choice.lean(npc_id, AGREEING)
            yes, no = answers[act]
            yes = max(5, yes + (affection - 50 - resentment) / 2)
            if says_yes(yes, factor, no, roll):
                return "accepted", "accepted", why or ("fond of them" if affection >= 60 else "")
            return "refused", "refused", "resentment" if resentment >= 20 else ""
        if act == "argue":
            factor, why = self.choice.lean(npc_id, ARGUING)
            back, quiet = answers["argue"]
            if says_yes(back, factor, quiet, roll):
                return "answered", "answered", "resentment" if resentment >= 20 else why
            return "none", "answered", ""
        # Whether an apology is accepted stays with whoever hears it.
        factor, why = self.choice.lean(npc_id, ACCEPTING)
        yes, no = answers["mishap" if mishap else "apologize"]
        if says_yes(yes, factor, no, roll):
            return "none", "accepted", why
        return "none", "refused", "resentment" if resentment >= 20 else ""

    # Where, and the words

    def _place(self, at: int, one: int, two: int, tie: str, label: str, whose: int, which: int,
               earlier: int | None) -> tuple[int, bool] | None:
        """(a workplace, whether inside) if it was where others could see. None: it was not."""
        seen, outside, town, spot, which_spot, same = self.raw(
            self.seed, whose, f"social place:{label}", which, 6)
        if earlier is not None and (same >> 11) * UNIT < self.rules["same_place"]:
            # Often where the quarrel was. If that was private, so is this, and so such meetings
            # are no more often in public than any others.
            place, inside, *_ = self._quarrel(earlier)
            if place is None:
                return None
            if all(self._belongs(npc_id, place, at) for npc_id in (one, two)):
                return place, inside
        public, seen = self.rules["public"], (seen >> 11) * UNIT
        if tie == "coworkers":
            work = self.memory.job(one, at)
            indoors = self.places[work][1] in INDOORS
            if seen >= public["coworkers indoors" if indoors else "coworkers"]:
                return None
            return work, indoors and (outside >> 11) * UNIT >= self.rules["outside"]
        young = tie == "household" and not self.memory.grown(one, at) and not self.memory.grown(two, at)
        if seen >= public["household, children" if young else tie]:
            return None
        grown = self.memory.grown(one, at) and self.memory.grown(two, at)
        towns = sorted({self.memory.person(one)[1], self.memory.person(two)[1]})
        town, spot = towns[int((town >> 11) * UNIT * len(towns))], (spot >> 11) * UNIT
        if not grown and self.memory.classmates(one, two, at) and spot < self.rules["at_school"]:
            schools = self._schools(town, (one, two), at)
            if schools:
                return schools[0], False
        sector = INDOORS[spot * 1000 % 1 >= 0.5]
        spots = self._opens(town, sector, at)
        if not spots:
            return None
        return (spots[int((which_spot >> 11) * UNIT * len(spots))],
                (outside >> 11) * UNIT >= self.rules["outside"])

    def _schools(self, town: int, pupils: tuple[int, ...], at: int) -> list[int]:
        """Those that all these pupils of a town go to. Before J2a: every open one there."""
        if not self.kinds:
            return self._opens(town, "Education", at)
        first, *others = (self.kinds.schools(self.memory.person(npc_id)[1], self.memory.year(npc_id, at), at // DAY)
                          for npc_id in pupils)
        return [place for place in first if all(place in those for those in others)]

    def _belongs(self, npc_id: int, place: int, at: int) -> bool:
        """Whether this person has an ordinary reason to be at a place on this date."""
        region, sector, _ = self.places[place]
        if not self._open(place, at):
            return False
        if self.kinds and sector == "Education" and self.memory.year(npc_id, at) is not None:
            return (self.memory.job(npc_id, at) == place
                    or place in self._schools(self.memory.person(npc_id)[1], (npc_id,), at))
        return self.memory.job(npc_id, at) == place or self.memory.person(npc_id)[1] == region and (
            sector in INDOORS or sector == "Education" and self.memory.year(npc_id, at) is not None)

    def _line(self, at: int, one: int, two: int, act: str, answer: str, place: tuple[int, bool],
              mishap: bool, follows: int | None, label: str, whose: int, which: int,
              subject: int) -> str:
        ties = set()  # by what both their pages show, so never that they are neighbors
        if self.memory.family(one, two):
            ties.add("family")
        work = self.memory.job(one, at)
        if work is not None and work == self.memory.job(two, at):
            ties.add("coworkers")
        if self.memory.classmates(one, two, at):
            ties.add("schoolmates")
        about = None
        if act == "apologize" and follows is not None:
            quarrel_place, _, code, first, _, argued, its_subject = self._quarrel(follows)
            if argued and quarrel_place is not None:  # words never tell of what nobody saw
                about, subject = (code, first == one), its_subject
        moment = lines.Moment(
            act, answer, tuple(calendar.age(self.memory.person(i)[0], at) for i in (one, two)),
            frozenset(ties or {"others"}), self.places[place[0]][1], place[1],
            calendar.to_date(at).month, mishap, about, lines.SUBJECTS[subject], self._games(one, two) if (
                act == "join" and self.games_matter and "family" in ties) else frozenset())
        first, second = self.raw(self.seed, whose, f"social line:{label}", which, 2)
        return self.lines.choose(moment, (first >> 11) * UNIT, (second >> 11) * UNIT).code

    def _games(self, one: int, two: int) -> frozenset:
        """The lines of the games that two of a family played where others could see."""
        found = {line for *pair, line in self.games if pair in ([one, two], [two, one])}
        for number, _ in encounters.of_person(self.conn, one):  # up to when it was last saved
            row = self.conn.execute(
                "SELECT e.line FROM encounter e JOIN encounter_side s ON s.encounter_id = e.id"
                " WHERE e.id = ? AND e.act = ? AND s.npc_id = ?", (number, _ACT["play"], two)).fetchone()
            if row and row[0] is not None:
                found.add(self.codes[row[0]])
        return frozenset(found)
