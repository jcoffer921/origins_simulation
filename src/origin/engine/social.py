"""People act towards each other of their own accord (M3 part 1): help, arguments, apologies.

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

What it remembers about people is in social_memory.py, which only holds facts. It is read again only
where it changed (docs/benchmarks/stage1a-social-speed.md).
"""
import collections
import heapq
from array import array

from origin.config import Config
from origin.engine import calendar, social_memory, social_rules, versions
from origin.engine.clock import DAY, YEAR
from origin.engine.job_rules import first_working_time
from origin.engine.rng import draw, draw_many
from origin.engine.social_memory import FAULT, MARK, OPEN, OWN, THEIR, WAYS
from origin.engine.social_rules import (
    ACCEPTING, AGREEING, APOLOGIZING, ARGUING, HELPING, HELPING_FAMILY, QUALITIES, by_quality, decide,
    pick, says_yes)
from origin.store import encounters
from origin.store.db import Store
from origin.world import lines

FROM_AGE = 6  # CONFIRMED: nobody younger turns to others or is turned to
GROWN = 18
NEIGHBORS = 10  # CONFIRMED: households in a group, which is fixed and never shown
FORMER_YEARS = 5  # CONFIRMED: how long the people of someone's last workplace count (A-05)
INDOORS = ("Business", "Hospitality")  # CONFIRMED: inside these is a public place
# Those who may meet again soon after a quarrel, because they are near each other anyway.
_SHARED = ("household", "coworkers", "schoolmates", "neighbors")
_CLOSE = ("household", "family")
_BATCH = 500
# So that a large world needs little memory: moments worked through before saving, and feelings (24
# bytes each) that then stay in memory. Neither changes anything that happens.
_AT_ONCE, _KEPT = 40_000, 5_000_000
_QUARRELS = 10_000  # the same for quarrels
_FEELING = ("SELECT from_id, to_id, trust | (affection << 7) | (resentment << 14)"
            f" | (ifnull(open, 0) << {OPEN}) | {MARK}, -times FROM feeling")
_NO_TRAITS = social_rules.leanings(frozenset())
_TIE = {tie: number for number, tie in enumerate(encounters.TIES)}
_ACT = {act: number for number, act in enumerate(lines.ACTS)}
_ANSWER = {answer: number for number, answer in enumerate(lines.ANSWERS)}
_WHY = {(reason, state): encounters.why_code(reason, state)
        for reason in encounters.REASONS for state in encounters.STATES}


def active(store: Store) -> bool:
    """Whether the people of this world act towards each other. Not in a prepared example."""
    if store.scheduling != "event":
        return False
    has, example = encounters.has_social_life(store.conn)
    return has and not example


class Social:
    """What the step keeps in memory during one advance. All of it is in the save as well."""

    def __init__(self, store: Store, config: Config):
        self.store, self.conn, self.seed = store, store.conn, store.seed
        self.rules = config.social
        # (number, weight) of each way to meet, for children and for the grown.
        self.reach = [[(way, self.rules["reach"][tie][grown]) for way, tie in enumerate(WAYS)]
                      for grown in (0, 1)]
        self._read_people()
        numbered = lines.of_world(self.conn)
        self.lines = lines.Lines(tuple(numbered.values()))
        self.numbers = {line.code: number for number, line in numbered.items()}
        self.codes = {number: line.code for number, line in numbered.items()}
        self.quarrels: dict[int, tuple] = {}  # encounter -> (place, inside, line code, who began)
        self.number, = self.conn.execute("SELECT COALESCE(MAX(id), 0) FROM encounter").fetchone()
        self.whole = False  # whether everyone's feelings are in memory
        self.read: int | None = None  # work and school are known up to this time
        self._clear()

    def _clear(self) -> None:
        self.saved, self.due = [], []

    # What is known about people

    def _read_people(self) -> None:
        find = self.conn.execute
        named = ", ".join(map(str, social_rules.NAMES))
        now = (self.store.sim_time,)  # whoever died before it takes part in nothing
        # Both versions of these answer alike. The rules here are the same for both.
        rust = versions.part()[0] if versions.chosen() == "rust" else None
        self.draws, self.draw = (rust.draw_many, rust.draw) if rust else (draw_many, draw)
        self.memory = (rust or social_memory).Memory(
            lambda time: calendar.to_date(time).year, FORMER_YEARS)
        traits: dict[int, tuple] = {}
        for npc_id, trait in find(f"SELECT npc_id, trait_id FROM trait WHERE trait_id IN ({named})"
                                  " ORDER BY npc_id, trait_id"):
            traits[npc_id] = (*traits.get(npc_id, ()), trait)
        # Everyone's qualities, three after another, and where each person's are. First the average.
        self.qualities, self.minds = array("d", (0.5,) * len(QUALITIES)), {}
        for npc_id, one, two, three in find(
                f"SELECT npc_id, {', '.join(QUALITIES)} FROM psychology WHERE npc_id IN"
                " (SELECT id FROM npc WHERE death_time IS NULL OR death_time >= ?)", now):
            self.minds[npc_id] = len(self.qualities)
            self.qualities.extend((one, two, three))
        sets, self.leanings = {}, {}  # one for each set of traits, for all who have it
        for npc_id, in find("SELECT id FROM npc WHERE death_time IS NULL OR death_time >= ?", now):
            of = traits.get(npc_id)
            if of is not None:
                if of not in sets:
                    sets[of] = social_rules.leanings(frozenset(map(social_rules.NAMES.get, of)))
                self.leanings[npc_id] = sets[of]
        self.number_of_people = self.memory.people(
            find("SELECT id, birth_time, death_time, region_id, household_id FROM npc"
                 " WHERE death_time IS NULL OR death_time >= ? ORDER BY id", now),
            now[0] - (GROWN + 1) * 366 * DAY,
            lambda born: (first_working_time(born, FROM_AGE), first_working_time(born, GROWN)))
        # Everyone in a household ever made counts, so a group never shifts when somebody dies.
        places = collections.defaultdict(list)
        for house, region in find("SELECT id, region_id FROM household"):
            places[region].append((self.draw(self.seed, house, "neighbors", 0), house))
        groups = []
        for houses in places.values():
            houses.sort()
            groups += ([house for _, house in houses[first:first + NEIGHBORS]]
                       for first in range(0, len(houses), NEIGHBORS))
        self.memory.neighbors(groups)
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
        self.memory.work(find(
            f"SELECT npc_id, workplace_id, started, ended FROM job WHERE {work[0]}"
            " ORDER BY npc_id, started", work[1]), since)
        self.memory.pupils(find(
            "SELECT npc_id, started, ended FROM education WHERE occupation = 0"
            f" AND ({school[0]}) ORDER BY npc_id", school[1]))
        self.read = until
        self.places = {row[0]: row[1:] for row in find(
            "SELECT id, region_id, sector, closing_at FROM workplace ORDER BY id")}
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

    def _lean(self, npc_id: int, which: int) -> tuple[float, str]:
        """(how personality moves one of social_rules.ASKED, the strongest reason)."""
        found = self.leanings.get(npc_id, _NO_TRAITS)[which]
        if type(found) is int:
            return by_quality(self.qualities[self.minds.get(npc_id, 0) + found], QUALITIES[found])
        return found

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
        middle, spread = self.rules["starts"][0 if tie in _CLOSE else 1], self.rules["starts"][2]
        trust, affection = (int(middle - spread + 2 * spread * roll) for roll in
                            self.draws(self.seed, one, f"first feeling:{two}", 0, 2))
        return MARK | affection << 7 | trust

    def _with_fault(self, npc_id: int, other: int, feeling: int) -> int:
        """The same feeling, with whose fault this person thinks the open quarrel was. That stands on
        their own side and nobody else's."""
        if not feeling & (OWN | THEIR):
            why, = self.conn.execute(
                "SELECT why FROM encounter_side WHERE encounter_id = ? AND npc_id = ?",
                ((feeling ^ MARK) >> OPEN, npc_id)).fetchone()
            feeling |= OWN if encounters.why(why)[1] == encounters.OWN_FAULT else THEIR
            self.memory.mark(npc_id, other, feeling)
        return feeling

    def _quarrel(self, number: int) -> tuple:
        if number not in self.quarrels:
            place, inside, line, first = self.conn.execute(
                "SELECT e.place, e.inside, e.line, s.npc_id FROM encounter e JOIN encounter_side s"
                " ON s.encounter_id = e.id AND s.role = 0 WHERE e.id = ?", (number,)).fetchone()
            self.quarrels[number] = place, bool(inside), self.codes.get(line), first
        return self.quarrels[number]

    # The step

    def step(self, free: list[tuple[int, int, int]], since: int, until: int) -> None:
        """Everything between people from `since` up to and including `until`. `free` are the moments
        of initiative that work did not use: (when, who, which of theirs)."""
        if not free and not self._coming(until):
            return
        self._read_facts(since, until)
        if len(free) * 4 > self.number_of_people and self.conn.execute(
                "SELECT COUNT(*) FROM feeling").fetchone()[0] <= _KEPT:
            self._load(None)  # most of it is needed, and all at once is faster
        free = sorted(free)
        for first in range(0, len(free) or 1, _AT_ONCE):
            some = free[first:first + _AT_ONCE]
            self._stretch(some, until if first + _AT_ONCE >= len(free) else some[-1][0])

    def _coming(self, until: int) -> list[tuple]:
        return self.conn.execute("SELECT * FROM meeting_due WHERE at <= ?", (until,)).fetchall()

    def _stretch(self, free: list[tuple[int, int, int]], until: int) -> None:
        coming = self._coming(until)
        heapq.heapify(coming)
        if not self.whole:
            self._load(sorted({row[1] for rows in (coming, free) for row in rows}))
        # Within one second, meetings come first and then moments by person, as in the queue.
        for at, npc_id, which in (*free, (until, None, None)):
            while coming and coming[0][0] <= at:
                self._plan(self._again(*heapq.heappop(coming)), coming, until)
            if npc_id is not None:
                planned = self._turn(at, npc_id, which)
                if planned:
                    self._plan(planned, coming, until)
        encounters.write(self.conn, self.saved, *self.memory.rows(), until, self.due)
        self._clear()
        # All of it is saved, so it can be read again.
        if len(self.quarrels) > _QUARRELS:
            self.quarrels.clear()
        if self.memory.size() > _KEPT:
            self.memory.forget()
            self.whole = False

    def _plan(self, meeting: tuple | None, coming: list[tuple], until: int) -> None:
        if meeting and meeting[0] <= until:
            heapq.heappush(coming, meeting)
        elif meeting:
            self.due.append(meeting)

    def _turn(self, at: int, me: int, which: int) -> tuple | None:
        """One free moment. Returns the meeting that a quarrel leaves behind, if any."""
        drawn = self.draws(self.seed, me, "social", which, 8)
        if drawn[0] >= self.rules["turns"] or not self.memory.here(me, at):
            return None
        found = self._whom(at, me, which, drawn)
        if found is None:
            return None  # nobody is within reach, and the moment passes
        other, tie, felt = found
        if drawn[5] < self.rules["mishap"]:  # something small goes wrong between them
            one, two = (me, other) if drawn[6] < 0.5 else (other, me)
            factor, why = self._lean(one, APOLOGIZING)
            sorry, silent = self.rules["mishap_apology"]
            if not says_yes(sorry, factor, silent, drawn[7]):
                return None
            return self._act(at, one, two, tie, "apologize", why, "mishap", which, me, mishap=True)
        if felt is None:
            felt = self._feeling(me, other, tie)
        act, why, felt = self._choose(me, other, tie, felt, drawn[7], again=False)
        if act == "nothing":
            return None
        return self._act(at, me, other, tie, act, why, "turn", which, me, mine=felt)

    def _whom(self, at: int, me: int, which: int, drawn) -> tuple[int, str, int] | None:
        """(the other person, how they come to meet, what they feel about them if anything ever
        happened between them), from those who are really within reach."""
        # CONFIRMED: adults meet adults, and children meet children.
        grown, *others = self.memory.around(me, at)
        ways = [way for way, count in zip(self.reach[grown], others) if count]
        if not ways:
            return None
        way = pick(ways, drawn[1])
        # A few who happen to be there, and those they know best or have something to settle with.
        there, known = self.memory.there(way, (drawn[2], drawn[3], drawn[4]))
        fit, tie, felt = set(there), WAYS[way], None
        # How much they are drawn to each. Someone new is as anyone at the start.
        start, unsettled = self.rules["starts"][0 if tie in _CLOSE else 1], self.rules["unsettled_draws"]
        pulled = {}
        if known:
            for other, feeling in known:
                pulled[other] = ((feeling >> 7 & 127) - (feeling >> 14 & 127)
                                 + (unsettled if (feeling ^ MARK) >> OPEN else 0))
            fit.update(pulled if len(pulled) <= 5 else
                       sorted(pulled, key=lambda other: (-pulled[other], other))[:5])
        chance = self.rules["chance_draws"]
        best, other = -1000.0, None
        # In the order of their IDs, so that the first of two equals has the lowest.
        for i, roll in zip(sorted(fit), self.draws(self.seed, me, "social whom", which, 8)):
            draws = chance * roll + pulled.get(i, start)
            if draws > best:
                best, other = draws, i
        if other in pulled:
            felt = dict(known)[other]
        if tie == "neighbors" and self.memory.classmates(me, other, at):
            tie = "schoolmates"  # CONFIRMED: children who share a school count as schoolmates
        return other, tie, felt

    def _choose(self, me: int, other: int, tie: str, felt: int, roll: float,
                again: bool) -> tuple[str, str, int]:
        """(what they do, their strongest reason, what they feel), from their own side alone."""
        acts = self.rules["acts"]
        resentment = felt >> 14 & 127
        argues, argues_why = self._lean(me, ARGUING)
        options = [("argue", acts["argue"] + resentment * acts["resentment"], argues),
                   ("nothing", acts["nothing"], 1.0)]
        helps_why = sorry_why = ""
        if not again:
            helps, helps_why = self._lean(me, HELPING_FAMILY if tie in _CLOSE else HELPING)
            options.insert(0, ("help", acts["help"], helps))
        if (felt ^ MARK) >> OPEN:
            felt = self._with_fault(me, other, felt)
            if felt & OWN:
                sorry, sorry_why = self._lean(me, APOLOGIZING)
                options.append(("apologize", acts["apologize"], sorry))
        act = decide(options, roll)
        if act == "help":
            why = helps_why or ("fond of them" if felt >> 7 & 127 >= 60 else "")
        elif act == "argue":
            why = "resentment" if resentment >= 20 else argues_why
        else:
            why = "" if act == "nothing" else sorry_why or "the quarrel"
        return act, why, felt

    def _again(self, at: int, one: int, two: int, quarrel: int) -> tuple | None:
        """Two people who quarreled meet again, because they are near each other anyway. Either may
        apologize, argue again or let it be."""
        if not (self.memory.here(one, at) and self.memory.here(two, at)):
            return None
        tie = self.memory.share(one, two, at)
        if tie is None:
            return None
        for me, other in ((one, two), (two, one)):
            felt = self._feeling(me, other, tie)
            if (felt ^ MARK) >> OPEN != quarrel:
                continue  # it is settled for them, or something newer matters more
            roll = self.draw(self.seed, me, "social again", quarrel)
            act, why, felt = self._choose(me, other, tie, felt, roll, again=True)
            if act != "nothing":
                return self._act(at, me, other, tie, act, why, "again", quarrel, me,
                                 earlier=quarrel, mine=felt)
        return None

    # One act, and what each side makes of it

    def _act(self, at: int, one: int, two: int, tie: str, act: str, why: str, label: str,
             which: int, whose: int, *, mishap: bool = False,
             earlier: int | None = None, mine: int | None = None) -> tuple | None:
        """`one` acts and `two` answers, each for their own reasons. The draws are keyed to `whose`
        moment it is, and to which. `mine` is what `one` feels, if that was asked already."""
        rules = self.rules
        drawn = self.draws(self.seed, whose, f"social act:{label}", which, 8)
        if mine is None:
            mine = self._feeling(one, two, tie)
        theirs = self._feeling(two, one, tie)
        answer, outcome, their_why = self._answer(two, act, mishap, theirs, drawn[0])
        place = self._place(at, one, two, tie, label, whose, which, earlier)
        # The quarrel still open for each of them, with whose fault they think it was.
        opens, their_open = (mine ^ MARK) >> FAULT, (theirs ^ MARK) >> FAULT
        follows = None if mishap or act == "help" else opens >> 2 or None
        self.number = number = self.number + 1
        my_state = their_state = ""
        if act == "argue":
            opens = their_open = number << 2 | 2
            my_state = their_state = encounters.THEIR_FAULT
            if drawn[1] < rules["fault"][0]:
                opens, my_state = number << 2 | 1, encounters.OWN_FAULT
            if drawn[2] < rules["fault"][1]:
                their_open, their_state = number << 2 | 1, encounters.OWN_FAULT
        elif act == "apologize":
            accepted = outcome == "accepted"
            their_state = encounters.ACCEPTED if accepted else encounters.NOT_ACCEPTED
            if not mishap:
                opens = 0
                if accepted and (their_open >> 2 or None) == follows:
                    their_open = 0
        effects = rules["effects"]["mishap" if mishap else act][outcome]
        self._feel(number, 0, one, two, mine, effects[0], drawn[3],
                   _WHY["a mishap" if mishap else why, my_state], opens)
        self._feel(number, 1, two, one, theirs, effects[1], drawn[4],
                   _WHY[their_why, their_state], their_open)
        planned = None
        if (act == "argue" and drawn[5] < rules["again"]
                and self.memory.share(one, two, at) in _SHARED):
            first, second = (one, two) if drawn[7] < 0.5 else (two, one)
            planned = (at + DAY + int(drawn[6] * (rules["again_days"] - 1) * DAY),
                       first, second, number)
        line = None
        if place is not None:
            # Which line is chosen comes last, and changes nothing.
            line = self._line(at, one, two, act, answer, place, mishap, follows, label, whose,
                              which)
        if act == "argue":
            self.quarrels[number] = (*(place or (None, False)), line, one)
        self.saved.append((
            number, at, _ACT[act], _ANSWER[answer], _TIE[tie],
            *((place[0], int(place[1])) if place else (None, None)),
            self.numbers.get(line), follows, int(mishap)))
        return planned

    def _feel(self, number: int, role: int, me: int, other: int, felt: int, effect: list,
              roll: float, why: int, opens: int) -> None:
        """What an act changes for one of the two, and their side of it."""
        strength = 0.6 + 0.8 * roll
        trust = (felt & 127) + round(strength * effect[0])
        trust = 0 if trust < 0 else 100 if trust > 100 else trust
        affection = (felt >> 7 & 127) + round(strength * effect[1])
        affection = 0 if affection < 0 else 100 if affection > 100 else affection
        resentment = (felt >> 14 & 127) + round(strength * effect[2])
        resentment = 0 if resentment < 0 else 100 if resentment > 100 else resentment
        self.memory.felt(number, role, me, other, why, felt,
                         MARK | opens << FAULT | resentment << 14 | affection << 7 | trust)

    def _answer(self, npc_id: int, act: str, mishap: bool, felt: int,
                roll: float) -> tuple[str, str, str]:
        """(what others could see of the answer, what it was, this person's strongest reason)."""
        answers = self.rules["answers"]
        affection, resentment = felt >> 7 & 127, felt >> 14 & 127
        if act == "help":
            factor, why = self._lean(npc_id, AGREEING)
            yes, no = answers["help"]
            yes = max(5, yes + (affection - 50 - resentment) / 2)
            if says_yes(yes, factor, no, roll):
                return "accepted", "accepted", why or ("fond of them" if affection >= 60 else "")
            return "refused", "refused", "resentment" if resentment >= 20 else ""
        if act == "argue":
            factor, why = self._lean(npc_id, ARGUING)
            back, quiet = answers["argue"]
            if says_yes(back, factor, quiet, roll):
                return "answered", "answered", "resentment" if resentment >= 20 else why
            return "none", "answered", ""
        # Whether an apology is accepted stays with whoever hears it.
        factor, why = self._lean(npc_id, ACCEPTING)
        yes, no = answers["mishap" if mishap else "apologize"]
        if says_yes(yes, factor, no, roll):
            return "none", "accepted", why
        return "none", "refused", "resentment" if resentment >= 20 else ""

    # Where, and the words

    def _place(self, at: int, one: int, two: int, tie: str, label: str, whose: int, which: int,
               earlier: int | None) -> tuple[int, bool] | None:
        """(a workplace, whether inside) if it was where others could see. None: it was not."""
        drawn = self.draws(self.seed, whose, f"social place:{label}", which, 6)
        if earlier is not None and drawn[5] < self.rules["same_place"]:
            # Often where the quarrel was. If that was private, so is this, and so such meetings
            # are no more often in public than any others.
            place, inside, *_ = self._quarrel(earlier)
            if place is None:
                return None
            if all(self._belongs(npc_id, place, at) for npc_id in (one, two)):
                return place, inside
        public, seen = self.rules["public"], drawn[0]
        if tie == "coworkers":
            work = self.memory.job(one, at)
            indoors = self.places[work][1] in INDOORS
            if seen >= public["coworkers indoors" if indoors else "coworkers"]:
                return None
            return work, indoors and drawn[1] >= self.rules["outside"]
        young = tie == "household" and not self.memory.grown(one, at) and not self.memory.grown(two, at)
        if seen >= public["household, children" if young else tie]:
            return None
        grown = self.memory.grown(one, at) and self.memory.grown(two, at)
        towns = sorted({self.memory.person(one)[1], self.memory.person(two)[1]})
        town = towns[int(drawn[2] * len(towns))]
        if not grown and self.memory.classmates(one, two, at) and drawn[3] < self.rules["at_school"]:
            schools = self._opens(town, "Education", at)
            if schools:
                return schools[0], False
        sector = INDOORS[drawn[3] * 1000 % 1 >= 0.5]
        spots = self._opens(town, sector, at)
        if not spots:
            return None
        return spots[int(drawn[4] * len(spots))], drawn[1] >= self.rules["outside"]

    def _belongs(self, npc_id: int, place: int, at: int) -> bool:
        """Whether this person has an ordinary reason to be at a place on this date."""
        region, sector, _ = self.places[place]
        if not self._open(place, at):
            return False
        return self.memory.job(npc_id, at) == place or self.memory.person(npc_id)[1] == region and (
            sector in INDOORS or sector == "Education" and self.memory.year(npc_id, at) is not None)

    def _line(self, at: int, one: int, two: int, act: str, answer: str, place: tuple[int, bool],
              mishap: bool, follows: int | None, label: str, whose: int, which: int) -> str:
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
            quarrel_place, _, code, first = self._quarrel(follows)
            about = (code, first == one) if quarrel_place is not None else None
        moment = lines.Moment(
            act, answer, tuple(calendar.age(self.memory.person(i)[0], at) for i in (one, two)),
            frozenset(ties or {"others"}), self.places[place[0]][1], place[1],
            calendar.to_date(at).month, mishap, about)
        first, second = self.draws(self.seed, whose, f"social line:{label}", which, 2)
        return self.lines.choose(moment, first, second).code
