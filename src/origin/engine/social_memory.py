"""What the step between people (social.py) remembers about them: who is where, and who feels what.

Facts only, as the save has them. What anyone does with them is decided in social.py and
social_choice.py. The Rust part
has the same class, faster and smaller (rust/src/memory.rs); this one is the reference, and both
must answer every question alike (tests/test_social_memory.py).

What one person feels about another is one number: trust, affection and resentment (0 to 100, 7 bits
each), whose fault they think the open quarrel was (2 bits, 0 if not read yet), and the encounter
that quarrel is. MARK is always added.
"""
import bisect
import collections

from origin.engine.clock import YEAR

ALWAYS = 1 << 62  # later than any time
MARK, OPEN, FAULT = 1 << 62, 23, 21
OWN, THEIR = 1 << FAULT, 2 << FAULT
# The groups that somebody may be among, in the order they are asked about.
WAYS = ("household", "family", "neighbors", "coworkers", "former coworkers", "schoolmates")
_HOUSEHOLD, _FAMILY, _NEIGHBORS, _COWORKERS, _FORMER, _SCHOOLMATES = range(6)
_MANY = 40  # from this many people on, a group is also kept as a set
# How often two had to do with each other is kept above the feeling, in the same number.
_TIMES = 63
_FELT = (1 << _TIMES) - 1


class _Person:
    # `six`, `teen` and `grown` are the first second of the 6th, 13th and 18th birthday, or any time
    # that is past for someone long past all three. `house` is everyone in the household.
    __slots__ = ("id", "born", "died", "home", "house", "near", "elsewhere", "siblings", "six",
                 "teen", "grown")


class Memory:
    def __init__(self, year_of, former_years: int):
        """`year_of` gives the calendar year of a time. A last job counts for `former_years`."""
        self.year_of, self.former = year_of, former_years * YEAR
        self.of: dict[int, _Person] = {}
        self.members = collections.defaultdict(list)  # household -> who is in it
        self.nears: list[list[int]] = []
        self.jobs: dict[int, tuple] = {}  # person -> (place, began, ended), in order
        self.school: dict[int, tuple] = {}  # person -> (the year they began, began, ended)
        self.staff, self.classes = (collections.defaultdict(list) for _ in range(2))
        self.moved: dict[tuple, tuple] = {}  # (settlement, year) -> (from when, where its class goes to school)
        self.comes = collections.defaultdict(list)  # (where it goes, year) -> the settlements it comes from
        self.groups: dict[tuple, tuple] = {}  # see _those
        self.since = 0
        self.forget()

    # Reading. `rows` are always those of the save.

    def people(self, rows, young: int, birthdays) -> int:
        """(id, born, died, settlement, household) in the order of their IDs. `birthdays` gives
        `six`, `teen` and `grown` for whoever was not born before `young`. Returns how many there
        are."""
        for npc_id, born, died, home, house in rows:
            person = self.of[npc_id] = _Person()
            person.id, person.born, person.home = npc_id, born, home
            person.died = ALWAYS if died is None else died
            person.house, person.elsewhere, person.near = self.members[house], (), -1
            person.siblings = ()
            person.house.append(npc_id)
            person.six, person.teen, person.grown = (
                (born, born, born) if born < young else birthdays(born))
        return len(self.of)

    def neighbors(self, groups: list[list[int]]) -> None:
        """The households of each group."""
        for houses in groups:
            near = [npc_id for house in houses for npc_id in self.members.get(house, ())]
            for npc_id in near:
                self.of[npc_id].near = len(self.nears)
            self.nears.append(near)

    def families(self, rows) -> None:
        """(parent, child). Kept are parents, children, brothers and sisters who live elsewhere, and
        all brothers and sisters of the young, the elder first."""
        people, children, parents = (
            self.of, collections.defaultdict(list), collections.defaultdict(list))
        for parent, child in rows:
            if child in people:  # brothers and sisters are found through a dead parent too
                children[parent].append(people[child].id)  # one number object for each person
                if parent in people:
                    parent = people[parent].id
                parents[child].append(parent)
        for npc_id in parents.keys() | children.keys():
            person = people.get(npc_id)
            if person is None:
                continue
            found = {*children.get(npc_id, ())}
            for parent in parents.get(npc_id, ()):
                found.update(children[parent])
                if parent in people:
                    found.add(parent)
            if person.grown != person.born:
                siblings = {i for parent in parents.get(npc_id, ()) for i in children[parent]}
                siblings.discard(npc_id)
                person.siblings = tuple(sorted(siblings, key=lambda i: (people[i].born, i)))
            found.difference_update(person.house)
            if found:
                person.elsewhere = tuple(sorted(found))

    def work(self, rows, since: int) -> None:
        """(id, workplace, began, ended) of jobs that are new or changed, each person's in order.
        Nothing before `since` is asked about from now on."""
        self.since = since
        people, jobs = self.of, self.jobs
        for npc_id, place, started, ended in rows:
            if npc_id not in people:
                continue
            job = place, started, ALWAYS if ended is None else ended
            before = jobs.get(npc_id)
            if before is None:
                jobs[npc_id] = (job,)
            else:
                # Of the jobs that ended before `since`, only the last can still matter.
                kept = [old for old in before if old[1] != started]
                if len(kept) > 1:
                    past = max((old for old in kept if old[2] < since), default=None,
                               key=lambda old: (old[2], old[0]))
                    kept = [old for old in kept if old[2] >= since or old is past]
                jobs[npc_id] = (*kept, job)
            self.groups.pop((_COWORKERS, place, 0), None)
            if job[2] >= since:
                staff = self.staff[place]
                at = bisect.bisect_left(staff, npc_id)
                if staff[at:at + 1] != [npc_id]:
                    staff.insert(at, npc_id)

    def moves(self, rows) -> None:
        """(settlement, year, from when, other settlement): whoever of this settlement began school in that year goes
        on to school in the other one. Given before its pupils are."""
        for home, year, at, town in rows:
            self.moved[home, year] = at, town
            self.comes[town, year].append(home)

    def _school_town(self, home: int, year: int, at: int) -> int:
        found = self.moved.get((home, year))
        return found[1] if found and found[0] <= at else home

    def _class_changed(self, home: int, year: int) -> None:
        for town in {home, self._school_town(home, year, ALWAYS)}:
            for middle in (year - 1, year, year + 1):
                self.groups.pop((_SCHOOLMATES, town, middle), None)

    def pupils(self, rows) -> None:
        """(id, began, ended) of schooling that is new or changed. Somebody goes to school once."""
        for npc_id, started, ended in rows:
            if npc_id not in self.of:
                continue
            year, home = self.year_of(started), self.of[npc_id].home
            if npc_id not in self.school:
                bisect.insort(self.classes[home, year], npc_id)
            self.school[npc_id] = year, started, ALWAYS if ended is None else ended
            self._class_changed(home, year)

    def died(self, npc_id: int, at: int) -> None:
        """Somebody died at this second. Every group they were in is worked out again."""
        person = self.of.get(npc_id)
        if person is None:  # born since this was read
            return
        person.died = at
        for part in (False, True):
            self.groups.pop((_NEIGHBORS, person.near, part), None)
        for place, _, _ in self.jobs.get(npc_id, ()):
            self.groups.pop((_COWORKERS, place, 0), None)
        if npc_id in self.school:
            self._class_changed(person.home, self.school[npc_id][0])

    # Facts of one date. Each is as it stood just before that second.

    def person(self, npc_id: int) -> tuple[int, int]:
        """(born, settlement)."""
        return self.of[npc_id].born, self.of[npc_id].home

    def here(self, npc_id: int, at: int) -> bool:
        """Alive, and at least 6. Whoever died before this was read, or was born since, is not."""
        person = self.of.get(npc_id)
        return person is not None and person.six <= at <= person.died

    def grown(self, npc_id: int, at: int) -> bool:
        return at >= self.of[npc_id].grown

    def job(self, npc_id: int, at: int) -> int | None:
        for place, started, ended in self.jobs.get(npc_id, ()):
            if started < at <= ended:
                return place
        return None

    def last_job(self, npc_id: int, at: int) -> int | None:
        """Where someone out of work worked last."""
        past = [(ended, place) for place, _, ended in self.jobs.get(npc_id, ())
                if at - self.former <= ended < at]
        return max(past)[1] if past else None

    def year(self, npc_id: int, at: int) -> int | None:
        """The year a pupil began school."""
        found = self.school.get(npc_id)
        return found[0] if found and found[1] < at <= found[2] else None

    def classmates(self, one: int, two: int, at: int) -> bool:
        """Pupils of one settlement's schools, wherever they live."""
        first, second = self.year(one, at), self.year(two, at)
        return first is not None and second is not None and (
            self._school_town(self.of[one].home, first, at) == self._school_town(self.of[two].home, second, at))

    def family(self, one: int, two: int) -> bool:
        """Of one household, or parents, children, brothers or sisters."""
        return self.of[one].house is self.of[two].house or two in self.of[one].elsewhere

    def siblings(self, npc_id: int) -> list[int]:
        """Brothers and sisters, wherever they live, the elder first. Known for the young only: all
        who were under 19 when this was read."""
        return list(self.of[npc_id].siblings)

    def playmates(self, one: int, two: int, at: int) -> int:
        """2 for brothers and sisters if one of them is 6 to 12, 1 for two other children of 6 to 12,
        and 0 for anyone else. Both are here."""
        a, b = self.of[one], self.of[two]
        if at >= a.teen and at >= b.teen:
            return 0
        if two in a.siblings or one in b.siblings:
            return 2
        return int(at < a.teen and at < b.teen)

    def share(self, one: int, two: int, at: int) -> str | None:
        """What keeps two people near each other on this date, whatever they feel."""
        a, b = self.of[one], self.of[two]
        if a.house is b.house:
            return "household"
        work = self.job(one, at)
        if work is not None and work == self.job(two, at):
            return "coworkers"
        if self.classmates(one, two, at):
            return "schoolmates"
        if a.near == b.near and self.grown(one, at) == self.grown(two, at):
            return "neighbors"
        return None

    def around(self, me: int, at: int) -> tuple:
        """(whether they are grown, then how many others are in each of WAYS). They are here."""
        people, person = self.of, self.of[me]
        grown = at >= person.grown
        household, family, alike = [], [], 0
        for i in person.house:
            one = people[i]
            if one.six <= at <= one.died:
                alike += (at >= one.grown) == grown  # they are in the group of neighbors too
                if i != me:
                    household.append(i)
        if person.elsewhere:
            family = [i for i in person.elsewhere if (one := people[i]).six <= at <= one.died]
        # CONFIRMED: adults meet adults, and children meet children.
        near = self._those(_NEIGHBORS, person.near, grown, at)
        work = last = pupils = _NOBODY
        fellows = former = classmates = 0
        for place, started, ended in self.jobs.get(me, ()):
            if started < at <= ended:
                work = self._those(_COWORKERS, place, 0, at)
                fellows = max(0, len(work[2]) - 1)
                break
        else:
            if grown and (place := self.last_job(me, at)) is not None:
                last = self._those(_COWORKERS, place, 0, at)
                former = len(last[2])
        found = self.school.get(me)
        if found and found[1] < at <= found[2]:
            pupils = self._those(_SCHOOLMATES, self._school_town(person.home, found[0], at), found[0], at)
            classmates = max(0, len(pupils[2]) - 1)
        self.asked = me, (household, family, near, work, last, pupils)
        return (grown, len(household), len(family), len(near[2]) - alike, fellows, former,
                classmates)

    def there(self, way: int, shares: tuple) -> tuple[list[int], list[tuple[int, int]]]:
        """In the group of WAYS that `around` was last asked about: (whoever stands at each of these
        shares of it, everyone they already feel something about, with the feeling)."""
        me, groups = self.asked
        there = many = groups[way]
        if way >= _NEIGHBORS:
            _, _, there, many = there
            if way == _NEIGHBORS:
                house = self.of[me].house
                there = many = [i for i in there if i not in house]
        size = own = len(there)  # `own` is where they themselves are in it, if they are
        if way == _COWORKERS or way == _SCHOOLMATES:
            own = there.index(me)
            size -= 1
        one, two, three = shares
        one, two, three = int(one * size), int(two * size), int(three * size)
        known = self.feelings[me]
        return [there[one if one < own else one + 1], there[two if two < own else two + 1],
                there[three if three < own else three + 1]], [
            (i, known[i] & _FELT) for i in known.keys() & (many or there)] if known else []

    def _those(self, kind: int, of: int, part: int,
               at: int) -> tuple[int, int, list[int], frozenset | None]:
        """(from when, until when, everyone in a group between those, the same as a set if they are
        many). It is kept until someone joins or leaves, for most moments find it as the one before
        did."""
        kept = self.groups.get((kind, of, part))
        if kept is not None and kept[0] <= at < kept[1]:
            return kept
        begins, ends, found = -ALWAYS, ALWAYS, []
        for npc_id, first, last in self._spans(kind, of, part):  # empty if they never belong to it
            if last <= at:
                if last > begins and first < last:
                    begins = last
            elif first > at:
                if first < ends and first < last:
                    ends = first
            else:
                found.append(npc_id)
                if first > begins:
                    begins = first
                if last < ends:
                    ends = last
        kept = self.groups[kind, of, part] = (
            begins, ends, found, frozenset(found) if len(found) > _MANY else None)
        return kept

    def _spans(self, kind: int, of: int, part: int) -> list[tuple[int, int, int]]:
        """(who, the first second they belong to the group, the first second they no longer do).
        Nobody belongs to one before they are 6 or after they die."""
        people = self.of
        if kind == _NEIGHBORS:  # grown or not
            those = [people[npc_id] for npc_id in self.nears[of]]
            if part:
                return [(one.id, one.grown, one.died + 1) for one in those]
            return [(one.id, one.six, min(one.grown, one.died + 1)) for one in those]
        spans = []
        if kind == _COWORKERS:
            since, jobs = self.since, self.jobs
            for npc_id in self.staff.get(of, ()):
                for place, started, ended in jobs[npc_id]:
                    if place == of and ended >= since:
                        one = people[npc_id]
                        spans.append((one.id, max(started + 1, one.six), min(ended, one.died) + 1))
        else:  # schoolmates, in one settlement, who began within a year of `part`
            for year in (part - 1, part, part + 1):
                until, _ = self.moved.get((of, year), (ALWAYS, of))
                for home, first, last in ((of, -ALWAYS, until), *(
                        (home, self.moved[home, year][0], ALWAYS) for home in self.comes.get((of, year), ()))):
                    for npc_id in self.classes.get((home, year), ()):
                        one, (_, started, ended) = people[npc_id], self.school[npc_id]
                        spans.append((one.id, max(started + 1, one.six, first), min(min(ended, one.died) + 1, last)))
        return spans

    # Feelings, and everyone's newest encounter

    def forget(self) -> None:
        self.feelings: dict[int, dict[int, int]] = {}  # whose -> about whom -> the feeling
        self.last: dict[int, int] = {}
        self.sides: list[tuple] = []  # what `rows` gives next
        self.changed: set[tuple[int, int]] = set()

    def size(self) -> int:
        """How many feelings are kept."""
        return sum(map(len, self.feelings.values()))

    def missing(self, wanted: list[int] | None) -> list[int]:
        """Those of these people, or of everyone, whose feelings are not kept yet. From now on they
        count as kept, so whoever asks has to read them."""
        found = [i for i in (self.of if wanted is None else wanted)
                 if i in self.of and i not in self.feelings]
        for npc_id in found:
            self.feelings[npc_id] = {}
        return found

    def keep(self, rows) -> None:
        """(whose, about whom, the feeling, minus the times), each person's together."""
        before = known = None
        for one, two, feeling, times in rows:
            if one != before:
                before, known = one, self.feelings.get(one, {})  # the dead have none
            known[two] = feeling - (times << _TIMES)

    def newest(self, rows) -> None:
        """(id, encounter)."""
        self.last.update(rows)

    def feeling(self, one: int, two: int) -> int | None:
        found = self.feelings[one].get(two)
        return None if found is None else found & _FELT

    def mark(self, one: int, two: int, feeling: int) -> None:
        """The same feeling, with more known about it."""
        known = self.feelings[one]
        known[two] = known[two] >> _TIMES << _TIMES | feeling

    def felt(self, encounter: int, role: int, one: int, two: int, why: int, old: int,
             new: int) -> None:
        """Something happened between two people, and one of them now feels `new` instead of `old`."""
        known, last = self.feelings[one], self.last
        self.sides.append((encounter, role, one, why, (new & 127) - (old & 127),
                           (new >> 7 & 127) - (old >> 7 & 127),
                           (new >> 14 & 127) - (old >> 14 & 127), last.get(one)))
        last[one] = encounter
        self.changed.add((one, two))
        known[two] = ((known.get(two, 0) >> _TIMES) + 1 << _TIMES) + new

    def rows(self) -> tuple[list[tuple], list[tuple], list[tuple]]:
        """What to save since the last time: rows of encounter_side, feeling and last_encounter."""
        felt, newest, before = [], [], None
        for one, two in sorted(self.changed):
            if one != before:
                before, known = one, self.feelings[one]
                newest.append((one, self.last[one]))
            whole = known[two]
            feeling = whole & _FELT ^ MARK
            felt.append((one, two, feeling & 127, feeling >> 7 & 127, feeling >> 14 & 127,
                         whole >> _TIMES, feeling >> OPEN or None))
        sides = self.sides
        self.sides, self.changed = [], set()
        return sides, felt, newest


_NOBODY = (0, 0, [], None)
