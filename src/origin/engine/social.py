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
"""
import collections
import heapq

from origin.config import Config
from origin.engine import calendar, social_rules
from origin.engine.clock import DAY, YEAR
from origin.engine.job_rules import first_working_time
from origin.engine.rng import draw, draw_many
from origin.engine.social_rules import Mind, pick, weigh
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
_ALWAYS = 1 << 62
# So that a large world needs little memory: moments worked through before saving, and people whose
# feelings then stay in memory. Neither changes anything that happens.
_AT_ONCE, _KEPT = 4_000, 10_000
TRUST, AFFECTION, RESENTMENT, TIMES, OPEN = range(5)


class _Person:
    __slots__ = ("id", "born", "died", "home", "house", "nature", "near", "linked", "elsewhere",
                 "six", "grown")  # the first second of the sixth and of the eighteenth birthday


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
        self._read_people()
        numbered = lines.of_world(self.conn)
        self.lines = lines.Lines(tuple(numbered.values()))
        self.numbers = {line.code: number for number, line in numbered.items()}
        self.codes = {number: line.code for number, line in numbered.items()}
        self.feelings: dict[int, dict[int, list]] = {}  # whose -> about whom -> [trust, ...]
        self.last: dict[int, int | None] = {}  # person -> their newest encounter
        self.quarrels: dict[int, tuple] = {}  # encounter -> (place, inside, line code, who began)
        self.faults: dict[tuple[int, int], bool] = {}
        self.number, = self.conn.execute("SELECT COALESCE(MAX(id), 0) FROM encounter").fetchone()
        self._clear()

    def _clear(self) -> None:
        self.saved, self.sides, self.changed, self.moved, self.due = [], [], set(), set(), []

    # What is known about people

    def _read_people(self) -> None:
        find = self.conn.execute
        named = ", ".join(map(str, social_rules.NAMES))
        now = (self.store.sim_time,)  # whoever died before it takes part in nothing
        traits = collections.defaultdict(tuple)
        for npc_id, trait in find(f"SELECT npc_id, trait_id FROM trait WHERE trait_id IN ({named})"
                                  " AND npc_id IN (SELECT id FROM npc WHERE death_time IS NULL"
                                  " OR death_time >= ?)", now):
            traits[npc_id] += (trait,)
        minds = {row[0]: row[1:] for row in find(
            f"SELECT npc_id, {', '.join(social_rules.QUALITIES)} FROM psychology WHERE npc_id IN"
            " (SELECT id FROM npc WHERE death_time IS NULL OR death_time >= ?)", now)}
        average = (0.5,) * len(social_rules.QUALITIES)
        self.people: dict[int, _Person] = {}
        self.members = collections.defaultdict(list)
        for npc_id, born, died, home, house in find(
                "SELECT id, birth_time, death_time, region_id, household_id FROM npc"
                " WHERE death_time IS NULL OR death_time >= ? ORDER BY id", now):
            person = self.people[npc_id] = _Person()
            person.id, person.born, person.died, person.home, person.house = (
                npc_id, born, died, home, house)
            person.nature = traits.get(npc_id, ()), minds.get(npc_id, average)
            person.linked = person.elsewhere = person.six = None
            self.members[house].append(npc_id)
        # Everyone in a household ever made counts, so a group never shifts when somebody dies.
        places = collections.defaultdict(list)
        for house, region in find("SELECT id, region_id FROM household"):
            places[region].append((draw(self.seed, house, "neighbors", 0), house))
        self.nears: list[list[int]] = []
        for houses in places.values():
            houses.sort()
            for first in range(0, len(houses), NEIGHBORS):
                near = [npc_id for _, house in houses[first:first + NEIGHBORS]
                        for npc_id in self.members.get(house, ())]
                for npc_id in near:
                    self.people[npc_id].near = len(self.nears)
                self.nears.append(near)
        self.parents, self.children = (collections.defaultdict(list) for _ in range(2))
        for parent, child in find("SELECT from_id, to_id FROM family_edge WHERE kind IN"
                                  " ('biological', 'adoptive') ORDER BY 1, 2"):
            if child in self.people:  # brothers and sisters are found through a dead parent too
                self.parents[child].append(parent)
                self.children[parent].append(child)

    def _linked(self, person: _Person) -> frozenset:
        """Parents, children, brothers and sisters."""
        if person.linked is None:
            above = self.parents.get(person.id, ())
            found = {*above, *self.children.get(person.id, ()),
                     *(child for parent in above for child in self.children[parent])} - {person.id}
            found &= self.people.keys()
            person.linked = frozenset(found)
            person.elsewhere = sorted(other for other in found
                                      if self.people[other].house != person.house)
        return person.linked

    def _read_facts(self, since: int) -> None:
        """Work, school and workplaces, for every date from `since` to now."""
        find = self.conn.execute
        self.spans: dict[tuple, list] = {}
        self.groups: dict[tuple, tuple] = {}
        self.jobs, self.staff = (collections.defaultdict(list) for _ in range(2))
        for npc_id, place, started, ended in find(
                "SELECT npc_id, workplace_id, started, ended FROM job WHERE ended IS NULL"
                " OR ended >= ? ORDER BY npc_id, started", (since - FORMER_YEARS * YEAR,)):
            self.jobs[npc_id].append((place, started, ended))
            if ended is None or ended >= since:
                self.staff[place].append((npc_id, started, ended))
        self.school: dict[int, tuple] = {}
        self.classes = collections.defaultdict(list)
        for npc_id, started, ended in find(
                "SELECT npc_id, started, ended FROM education WHERE occupation = 0"
                " AND (ended IS NULL OR ended >= ?) ORDER BY npc_id", (since,)):
            year = calendar.to_date(started).year
            self.school[npc_id] = (year, started, ended)
            self.classes[self.people[npc_id].home, year].append(npc_id)
        self.places = {row[0]: row[1:] for row in find(
            "SELECT id, region_id, sector, closing_at FROM workplace ORDER BY id")}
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

    def _born(self, npc_id: int) -> _Person:
        person = self.people[npc_id]
        if person.six is None:
            person.six, person.grown = (first_working_time(person.born, years)
                                        for years in (FROM_AGE, GROWN))
        return person

    def _mind(self, npc_id: int) -> Mind:
        traits, qualities = self.people[npc_id].nature
        return Mind(frozenset(map(social_rules.NAMES.get, traits)),
                    dict(zip(social_rules.QUALITIES, qualities)))

    def _here(self, npc_id: int, at: int) -> bool:
        """Alive, and at least 6."""
        person = self._born(npc_id)
        return at >= person.six and (person.died is None or person.died >= at)

    def _grown(self, npc_id: int, at: int) -> bool:
        return at >= self._born(npc_id).grown

    def _those(self, kind: str, of, at: int) -> list[int]:
        """Everyone in a group on this date. A list is kept until someone joins or leaves it, for
        most moments find it as the one before did."""
        kept = self.groups.get((kind, of))
        if kept is None or not kept[0] <= at < kept[1]:
            spans = self.spans.get((kind, of))
            if spans is None:
                spans = self.spans[kind, of] = self._members(kind, of)
            edges = [edge for _, first, last in spans for edge in (first, last)]
            kept = self.groups[kind, of] = (
                max((edge for edge in edges if edge <= at), default=-_ALWAYS),
                min((edge for edge in edges if edge > at), default=_ALWAYS),
                [npc_id for npc_id, first, last in spans if first <= at < last])
        return kept[2]

    def _members(self, kind: str, of) -> list[tuple[int, int, int]]:
        """(who, the first second they belong to the group, the first second they no longer do)."""
        if kind == "staff":
            rows = [(i, started + 1, _ALWAYS if ended is None else ended + 1)
                    for i, started, ended in self.staff.get(of, ())]
        elif kind == "pupils":
            town, middle = of
            rows = [(i, self.school[i][1] + 1, _ALWAYS if self.school[i][2] is None
                     else self.school[i][2] + 1) for year in (middle - 1, middle, middle + 1)
                    for i in self.classes.get((town, year), ())]
        else:  # neighbors: grown, or not
            near, grown = of
            rows = [(i, self._born(i).grown if grown else -_ALWAYS,
                     _ALWAYS if grown else self._born(i).grown) for i in self.nears[near]]
        found = []
        for npc_id, first, last in rows:
            person = self._born(npc_id)
            first = max(first, person.six)
            last = last if person.died is None else min(last, person.died + 1)
            if first < last:
                found.append((npc_id, first, last))
        return found

    def _job(self, npc_id: int, at: int) -> int | None:
        for place, started, ended in self.jobs.get(npc_id, ()):
            if started < at and (ended is None or ended >= at):
                return place
        return None

    def _last_job(self, npc_id: int, at: int) -> int | None:
        """Where someone out of work worked last."""
        past = [(ended, place) for place, _, ended in self.jobs.get(npc_id, ())
                if ended is not None and at - FORMER_YEARS * YEAR <= ended < at]
        return max(past)[1] if past else None

    def _year(self, npc_id: int, at: int) -> int | None:
        """The year a pupil began school."""
        year, started, ended = self.school.get(npc_id, (None, at, at))
        return year if started < at and (ended is None or ended >= at) else None

    def _open(self, place: int, at: int) -> bool:
        closing = self.places[place][2]
        return self.opened.get(place, at - 1) < at and (closing is None or closing >= at)

    def _classmates(self, one: int, two: int, at: int) -> bool:
        """Pupils of one settlement's school."""
        return (self.people[one].home == self.people[two].home
                and self._year(one, at) is not None and self._year(two, at) is not None)

    def _share(self, one: int, two: int, at: int) -> str | None:
        """What keeps two people near each other on this date, whatever they feel."""
        a, b = self.people[one], self.people[two]
        if a.house == b.house:
            return "household"
        work = self._job(one, at)
        if work is not None and work == self._job(two, at):
            return "coworkers"
        if self._classmates(one, two, at):
            return "schoolmates"
        if a.near == b.near and self._grown(one, at) == self._grown(two, at):
            return "neighbors"
        return None

    # Feelings

    def _load(self, wanted) -> None:
        wanted = [npc_id for npc_id in wanted if npc_id not in self.feelings]
        for first in range(0, len(wanted), _BATCH):
            ids = wanted[first:first + _BATCH]
            marks = ", ".join("?" * len(ids))
            for npc_id in ids:
                self.feelings[npc_id], self.last[npc_id] = {}, None
            for one, two, *felt in self.conn.execute(
                    f"SELECT * FROM feeling WHERE from_id IN ({marks})", ids):
                self.feelings[one][two] = felt
            self.last.update(self.conn.execute(
                f"SELECT npc_id, encounter_id FROM last_encounter WHERE npc_id IN ({marks})", ids))

    def _feeling(self, one: int, two: int, tie: str) -> list:
        """What one person feels about another. How they started is worked out the first time it
        matters, and no quarrel from before the world began is invented. It is kept only once
        something happens between them (_act), so memory never holds more than the save."""
        if one not in self.feelings:
            self._load([one])
        found = self.feelings[one].get(two)
        if found is None:
            middle, spread = self.rules["starts"][0 if tie in _CLOSE else 1], self.rules["starts"][2]
            rolls = draw_many(self.seed, one, f"first feeling:{two}", 0, 2)
            found = [*(int(middle - spread + 2 * spread * roll) for roll in rolls), 0, 0, None]
        return found

    def _own_fault(self, npc_id: int, quarrel: int) -> bool:
        """Whether this person thinks so. It stands on their own side and nobody else's."""
        if (npc_id, quarrel) not in self.faults:
            why, = self.conn.execute("SELECT why FROM encounter_side WHERE encounter_id = ?"
                                     " AND npc_id = ?", (quarrel, npc_id)).fetchone()
            self.faults[npc_id, quarrel] = encounters.why(why)[1] == encounters.OWN_FAULT
        return self.faults[npc_id, quarrel]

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
        self._read_facts(since)
        free = sorted(free)
        for first in range(0, len(free) or 1, _AT_ONCE):
            some = free[first:first + _AT_ONCE]
            self._stretch(some, until if first + _AT_ONCE >= len(free) else some[-1][0])

    def _coming(self, until: int) -> list[tuple]:
        return self.conn.execute("SELECT * FROM meeting_due WHERE at <= ?", (until,)).fetchall()

    def _stretch(self, free: list[tuple[int, int, int]], until: int) -> None:
        # Within one second, meetings come first and then moments by person, as in the queue.
        heap = [(at, 0, *row) for at, *row in self._coming(until)]
        heap += [(at, 1, *row, 0) for at, *row in free]
        heapq.heapify(heap)
        self._load(sorted({row[2] for row in heap}))
        while heap:
            at, kind, npc_id, *rest = heapq.heappop(heap)
            planned = (self._again(at, npc_id, *rest) if kind == 0 else
                       self._turn(at, npc_id, rest[0]))
            if planned and planned[0] <= until:
                heapq.heappush(heap, (planned[0], 0, *planned[1:]))
            elif planned:
                self.due.append(planned)
        felt = [(*pair, *self.feelings[pair[0]][pair[1]]) for pair in sorted(self.changed)]
        encounters.write(self.conn, self.saved, self.sides, felt,
                         [(npc_id, self.last[npc_id]) for npc_id in sorted(self.moved)],
                         until, self.due)
        self._clear()
        if len(self.feelings) > _KEPT:  # all of it is saved, so it can be read again
            for memory in (self.feelings, self.last, self.quarrels, self.faults):
                memory.clear()

    def _turn(self, at: int, me: int, which: int) -> tuple | None:
        """One free moment. Returns the meeting that a quarrel leaves behind, if any."""
        if not self._here(me, at):
            return None
        rolls = draw_many(self.seed, me, "social", which, 8)
        if rolls[0] >= self.rules["turns"]:
            return None
        found = self._whom(at, me, which, rolls)
        if found is None:
            return None  # nobody is within reach, and the moment passes
        other, tie = found
        if rolls[5] < self.rules["mishap"]:  # something small goes wrong between them
            one, two = (me, other) if rolls[6] < 0.5 else (other, me)
            sorry = social_rules.apologizing(self._mind(one))
            act = pick(weigh([("apologize", self.rules["mishap_apology"][0], sorry[0]),
                              ("nothing", self.rules["mishap_apology"][1], 1.0)]), rolls[7])
            return self._act(at, one, two, tie, act, sorry[1], "mishap", which, me,
                             mishap=True)
        act, why = self._choose(me, other, tie, rolls[7], again=False)
        return self._act(at, me, other, tie, act, why, "turn", which, me)

    def _whom(self, at: int, me: int, which: int, rolls) -> tuple[int, str] | None:
        """(the other person, how they come to meet), from those who are really within reach."""
        person, grown = self.people[me], self._grown(me, at)
        self._linked(person)
        groups = {
            "household": [i for i in self.members[person.house] if i != me and self._here(i, at)],
            "family": [i for i in person.elsewhere if self._here(i, at)],
            # CONFIRMED: adults meet adults, and children meet children.
            "neighbors": [i for i in self._those("neighbors", (person.near, grown), at)
                          if self.people[i].house != person.house]}
        work, year = self._job(me, at), self._year(me, at)
        if work is not None:
            groups["coworkers"] = self._those("staff", work, at)
        elif grown and (place := self._last_job(me, at)) is not None:
            groups["former coworkers"] = self._those("staff", place, at)
        if year is not None:
            groups["schoolmates"] = self._those("pupils", (person.home, year), at)
        tie = pick([(tie, self.rules["reach"][tie][grown]) for tie, there in groups.items()
                    if len(there) > (tie in ("coworkers", "schoolmates"))]  # they are one of these
                   or [("", 1)], rolls[1])
        if not tie:
            return None
        there = [i for i in groups[tie] if i != me]
        # A few who happen to be there, and those they know best or have something to settle with.
        known = self.feelings[me]

        def drawn(other: int) -> int:
            felt = known.get(other)
            if felt is None:
                return self.rules["starts"][0 if tie in _CLOSE else 1]
            return (felt[AFFECTION] - felt[RESENTMENT]
                    + (self.rules["unsettled_draws"] if felt[OPEN] else 0))

        fit = {there[int(roll * len(there))] for roll in rolls[2:5]}
        fit.update(sorted(known.keys() & set(there), key=lambda other: (-drawn(other), other))[:5])
        chances = draw_many(self.seed, me, "social whom", which, 8)
        other = max(zip(sorted(fit), chances), key=lambda row: (
            self.rules["chance_draws"] * row[1] + drawn(row[0]), -row[0]))[0]
        if tie == "neighbors" and self._classmates(me, other, at):
            tie = "schoolmates"  # CONFIRMED: children who share a school count as schoolmates
        return other, tie

    def _choose(self, me: int, other: int, tie: str, roll: float, again: bool) -> tuple[str, str]:
        """(what they do, their strongest reason), from their own side alone."""
        mind, felt, acts = self._mind(me), self._feeling(me, other, tie), self.rules["acts"]
        helps, argues, sorry = (social_rules.helping(mind, tie in _CLOSE),
                                social_rules.arguing(mind), social_rules.apologizing(mind))
        reasons = {"help": helps[1] or ("fond of them" if felt[AFFECTION] >= 60 else ""),
                   "argue": ("resentment" if felt[RESENTMENT] >= 20 else argues[1]),
                   "apologize": sorry[1] or "the quarrel", "nothing": ""}
        options = [("argue", acts["argue"] + felt[RESENTMENT] * acts["resentment"], argues[0]),
                   ("nothing", acts["nothing"], 1.0)]
        if not again:
            options.insert(0, ("help", acts["help"], helps[0]))
        if felt[OPEN] and self._own_fault(me, felt[OPEN]):
            options.append(("apologize", acts["apologize"], sorry[0]))
        act = pick(weigh(options), roll)
        return act, reasons[act]

    def _again(self, at: int, one: int, two: int, quarrel: int) -> tuple | None:
        """Two people who quarreled meet again, because they are near each other anyway. Either may
        apologize, argue again or let it be."""
        if not (self._here(one, at) and self._here(two, at)):
            return None
        tie = self._share(one, two, at)
        if tie is None:
            return None
        for me, other in ((one, two), (two, one)):
            if self._feeling(me, other, tie)[OPEN] != quarrel:
                continue  # it is settled for them, or something newer matters more
            roll = draw(self.seed, me, "social again", quarrel)
            act, why = self._choose(me, other, tie, roll, again=True)
            if act != "nothing":
                return self._act(at, me, other, tie, act, why, "again", quarrel, me,
                                 earlier=quarrel)
        return None

    # One act, and what each side makes of it

    def _act(self, at: int, one: int, two: int, tie: str, act: str, why: str, label: str,
             which: int, whose: int, *, mishap: bool = False,
             earlier: int | None = None) -> tuple | None:
        """`one` acts and `two` answers, each for their own reasons. The draws are keyed to `whose`
        moment it is, and to which."""
        if act == "nothing":
            return None
        rules = self.rules
        rolls = draw_many(self.seed, whose, f"social act:{label}", which, 8)
        mine, theirs = self._feeling(one, two, tie), self._feeling(two, one, tie)
        self.feelings[one][two], self.feelings[two][one] = mine, theirs
        answer, outcome, their_why = self._answer(two, act, mishap, theirs, rolls[0])
        place = self._place(at, one, two, tie, label, whose, which, earlier)
        follows = None if mishap or act == "help" else mine[OPEN]
        self.number = number = self.number + 1
        states = ["", ""]
        if act == "argue":
            for side, roll in enumerate(rolls[1:3]):
                own = roll < rules["fault"][side]
                states[side] = encounters.OWN_FAULT if own else encounters.THEIR_FAULT
                self.faults[(one, two)[side], number] = own
        elif act == "apologize":
            states[1] = encounters.ACCEPTED if outcome == "accepted" else encounters.NOT_ACCEPTED
        effects = rules["effects"]["mishap" if mishap else act][outcome]
        for role, (me, other, felt, roll, reason) in enumerate((
                (one, two, mine, rolls[3], "a mishap" if mishap else why),
                (two, one, theirs, rolls[4], their_why))):
            changes = []
            for what, amount in enumerate(effects[role]):
                value = min(100, max(0, felt[what] + round((0.6 + 0.8 * roll) * amount)))
                changes.append(value - felt[what])
                felt[what] = value
            felt[TIMES] += 1
            self.changed.add((me, other))
            self.sides.append((number, role, me, encounters.why_code(reason, states[role]), *changes,
                               self.last.get(me)))
            self.last[me] = number
            self.moved.add(me)
        planned = None
        if act == "argue":
            mine[OPEN] = theirs[OPEN] = number
            if rolls[5] < rules["again"] and self._share(one, two, at) in _SHARED:
                first, second = (one, two) if rolls[7] < 0.5 else (two, one)
                planned = (at + DAY + int(rolls[6] * (rules["again_days"] - 1) * DAY),
                           first, second, number)
        elif act == "apologize" and not mishap:
            mine[OPEN] = None
            if outcome == "accepted" and theirs[OPEN] == follows:
                theirs[OPEN] = None
        line = None
        if place is not None:
            # Which line is chosen comes last, and changes nothing.
            line = self._line(at, one, two, act, answer, place, mishap, follows, label, whose, which)
        if act == "argue":
            self.quarrels[number] = (*(place or (None, False)), line, one)
        self.saved.append((
            number, at, lines.ACTS.index(act), lines.ANSWERS.index(answer),
            encounters.TIES.index(tie), *((place[0], int(place[1])) if place else (None, None)),
            self.numbers.get(line), follows, int(mishap)))
        return planned

    def _answer(self, npc_id: int, act: str, mishap: bool, felt: list,
                roll: float) -> tuple[str, str, str]:
        """(what others could see of the answer, what it was, this person's strongest reason)."""
        mind, answers = self._mind(npc_id), self.rules["answers"]
        if act == "help":
            factor, why = social_rules.agreeing(mind)
            yes, no = answers["help"]
            yes = max(5, yes + (felt[AFFECTION] - 50 - felt[RESENTMENT]) / 2)
            if pick(weigh([("yes", yes, factor), ("no", no, 1.0)]), roll) == "yes":
                return "accepted", "accepted", why or ("fond of them" if felt[AFFECTION] >= 60 else "")
            return "refused", "refused", "resentment" if felt[RESENTMENT] >= 20 else ""
        if act == "argue":
            factor, why = social_rules.arguing(mind)
            back, quiet = answers["argue"]
            if pick(weigh([("back", back, factor), ("quiet", quiet, 1.0)]), roll) == "back":
                return "answered", "answered", "resentment" if felt[RESENTMENT] >= 20 else why
            return "none", "answered", ""
        # Whether an apology is accepted stays with whoever hears it.
        factor, why = social_rules.accepting(mind)
        yes, no = answers["mishap" if mishap else "apologize"]
        if pick(weigh([("yes", yes, factor), ("no", no, 1.0)]), roll) == "yes":
            return "none", "accepted", why
        return "none", "refused", "resentment" if felt[RESENTMENT] >= 20 else ""

    # Where, and the words

    def _place(self, at: int, one: int, two: int, tie: str, label: str, whose: int, which: int,
               earlier: int | None) -> tuple[int, bool] | None:
        """(a workplace, whether inside) if it was where others could see. None: it was not."""
        rolls = draw_many(self.seed, whose, f"social place:{label}", which, 6)
        if earlier is not None and rolls[5] < self.rules["same_place"]:
            # Often where the quarrel was. If that was private, so is this, and so such meetings
            # are no more often in public than any others.
            place, inside, *_ = self._quarrel(earlier)
            if place is None:
                return None
            if all(self._belongs(npc_id, place, at) for npc_id in (one, two)):
                return place, inside
        public, work = self.rules["public"], self._job(one, at)
        grown = self._grown(one, at) and self._grown(two, at)
        if tie == "coworkers":
            indoors = self.places[work][1] in INDOORS
            if rolls[0] >= public["coworkers indoors" if indoors else "coworkers"]:
                return None
            return work, indoors and rolls[1] >= self.rules["outside"]
        young = tie == "household" and not self._grown(one, at) and not self._grown(two, at)
        if rolls[0] >= public["household, children" if young else tie]:
            return None
        towns = sorted({self.people[one].home, self.people[two].home})
        town = towns[int(rolls[2] * len(towns))]
        if not grown and self._classmates(one, two, at) and rolls[3] < self.rules["at_school"]:
            schools = [place for place in self.of_town.get((town, "Education"), ())
                       if self._open(place, at)]
            if schools:
                return schools[0], False
        sector = INDOORS[rolls[3] * 1000 % 1 >= 0.5]
        spots = [place for place in self.of_town.get((town, sector), ()) if self._open(place, at)]
        if not spots:
            return None
        return spots[int(rolls[4] * len(spots))], rolls[1] >= self.rules["outside"]

    def _belongs(self, npc_id: int, place: int, at: int) -> bool:
        """Whether this person has an ordinary reason to be at a place on this date."""
        region, sector, _ = self.places[place]
        if not self._open(place, at):
            return False
        return self._job(npc_id, at) == place or self.people[npc_id].home == region and (
            sector in INDOORS or sector == "Education" and self._year(npc_id, at) is not None)

    def _line(self, at: int, one: int, two: int, act: str, answer: str, place: tuple[int, bool],
              mishap: bool, follows: int | None, label: str, whose: int, which: int) -> str:
        a, b = self.people[one], self.people[two]
        ties = set()  # by what both their pages show, so never that they are neighbors
        if a.house == b.house or two in self._linked(a):
            ties.add("family")
        work = self._job(one, at)
        if work is not None and work == self._job(two, at):
            ties.add("coworkers")
        if self._classmates(one, two, at):
            ties.add("schoolmates")
        about = None
        if act == "apologize" and follows is not None:
            quarrel_place, _, code, first = self._quarrel(follows)
            about = (code, first == one) if quarrel_place is not None else None
        moment = lines.Moment(
            act, answer, (calendar.age(a.born, at), calendar.age(b.born, at)),
            frozenset(ties or {"others"}), self.places[place[0]][1], place[1],
            calendar.to_date(at).month, mishap, about)
        return self.lines.choose(moment, *draw_many(
            self.seed, whose, f"social line:{label}", which, 2)).code
