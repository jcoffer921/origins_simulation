"""What the step between people (social.py) remembers about them: who is where, and who feels what.

Facts only, as the save has them. What anyone does with them is decided in social.py. The Rust part
has the same class, faster and smaller (rust/src/memory.rs); this one is the reference, and both
must answer every question alike (tests/test_social_memory.py).

What one person feels about another is one number: trust, affection and resentment (0 to 100, 7 bits
each), whose fault they think the open quarrel was (2 bits, 0 if not read yet), and the encounter
that quarrel is. MARK is always added, so that looking for a person's ID finds no feeling.
"""
import bisect
import collections
from array import array

from origin.engine.clock import YEAR

ALWAYS = 1 << 62  # later than any time
MARK, OPEN, FAULT = 1 << 62, 23, 21
OWN, THEIR = 1 << FAULT, 2 << FAULT
# The groups that somebody may be among, in the order they are asked about.
WAYS = ("household", "family", "neighbors", "coworkers", "former coworkers", "schoolmates")
_HOUSEHOLD, _FAMILY, _NEIGHBORS, _COWORKERS, _FORMER, _SCHOOLMATES = range(6)
_MANY = 40  # from this many people on, a group is also kept as a set


class _Person:
    # `six` and `grown` are the first second of the sixth and of the eighteenth birthday, or any time
    # that is past for someone long past both. `house` is everyone in the household.
    __slots__ = ("id", "born", "died", "home", "house", "near", "elsewhere", "six", "grown")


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
        self.groups: dict[tuple, tuple] = {}  # see _those
        self.since = 0
        self.forget()

    # Reading. `rows` are always those of the save.

    def people(self, rows, young: int, birthdays) -> int:
        """(id, born, died, settlement, household) in the order of their IDs. `birthdays` gives
        `six` and `grown` for whoever was born after `young`. Returns how many there are."""
        for npc_id, born, died, home, house in rows:
            person = self.of[npc_id] = _Person()
            person.id, person.born, person.home = npc_id, born, home
            person.died = ALWAYS if died is None else died
            person.house, person.elsewhere, person.near = self.members[house], (), -1
            person.house.append(npc_id)
            person.six, person.grown = (born, born) if born < young else birthdays(born)
        return len(self.of)

    def neighbors(self, groups: list[list[int]]) -> None:
        """The households of each group."""
        for houses in groups:
            near = [npc_id for house in houses for npc_id in self.members.get(house, ())]
            for npc_id in near:
                self.of[npc_id].near = len(self.nears)
            self.nears.append(near)

    def families(self, rows) -> None:
        """(parent, child). Kept are parents, children, brothers and sisters who live elsewhere."""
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
            found.difference_update(person.house)
            if found:
                person.elsewhere = tuple(sorted(found))

    def work(self, rows, since: int) -> None:
        """(id, workplace, began, ended) of jobs that are new or changed, each person's in order.
        Nothing before `since` is asked about from now on."""
        self.since = since
        for npc_id, place, started, ended in rows:
            if npc_id not in self.of:
                continue
            job = place, started, ALWAYS if ended is None else ended
            # Of the jobs that ended before `since`, only the last can still matter.
            kept = [old for old in self.jobs.get(npc_id, ()) if old[1] != started]
            if len(kept) > 1:
                past = max((old for old in kept if old[2] < since), default=None,
                           key=lambda old: (old[2], old[0]))
                kept = [old for old in kept if old[2] >= since or old is past]
            self.jobs[npc_id] = (*kept, job)
            self.groups.pop((_COWORKERS, place, 0), None)
            if job[2] >= since:
                staff = self.staff[place]
                at = bisect.bisect_left(staff, npc_id)
                if staff[at:at + 1] != [npc_id]:
                    staff.insert(at, npc_id)

    def pupils(self, rows) -> None:
        """(id, began, ended) of schooling that is new or changed. Somebody goes to school once."""
        for npc_id, started, ended in rows:
            if npc_id not in self.of:
                continue
            year, home = self.year_of(started), self.of[npc_id].home
            if npc_id not in self.school:
                bisect.insort(self.classes[home, year], npc_id)
            self.school[npc_id] = year, started, ALWAYS if ended is None else ended
            for middle in (year - 1, year, year + 1):
                self.groups.pop((_SCHOOLMATES, home, middle), None)

    # Facts of one date. Each is as it stood just before that second.

    def person(self, npc_id: int) -> tuple[int, int]:
        """(born, settlement)."""
        return self.of[npc_id].born, self.of[npc_id].home

    def here(self, npc_id: int, at: int) -> bool:
        """Alive, and at least 6."""
        person = self.of[npc_id]
        return person.six <= at <= person.died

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
        """Pupils of one settlement's school."""
        return (self.year(one, at) is not None and self.year(two, at) is not None
                and self.of[one].home == self.of[two].home)

    def family(self, one: int, two: int) -> bool:
        """Of one household, or parents, children, brothers or sisters."""
        return self.of[one].house is self.of[two].house or two in self.of[one].elsewhere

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
        """(whether they are grown, then how many others are in each of WAYS)."""
        people, person = self.of, self.of[me]
        grown = at >= person.grown
        household = [i for i in person.house
                     if i != me and (one := people[i]).six <= at <= one.died]
        family = [i for i in person.elsewhere if (one := people[i]).six <= at <= one.died]
        # CONFIRMED: adults meet adults, and children meet children.
        near = self._those(_NEIGHBORS, person.near, grown, at)
        beyond = len(near[2]) - sum([i in near[2] for i in person.house])
        work, last, pupils = _NOBODY, _NOBODY, _NOBODY
        if (place := self.job(me, at)) is not None:
            work = self._those(_COWORKERS, place, 0, at)
        elif grown and (place := self.last_job(me, at)) is not None:
            last = self._those(_COWORKERS, place, 0, at)
        if (year := self.year(me, at)) is not None:
            pupils = self._those(_SCHOOLMATES, person.home, year, at)
        self.asked = me, (household, family, near, work, last, pupils)
        return (grown, len(household), len(family), beyond, max(0, len(work[2]) - 1), len(last[2]),
                max(0, len(pupils[2]) - 1))

    def there(self, way: int, shares: tuple) -> tuple[list[int], list[tuple[int, int]]]:
        """In the group of WAYS that `around` was last asked about: (whoever stands at each of these
        shares of it, everyone they already feel something about, with the feeling)."""
        me, groups = self.asked
        there, many = groups[way], None
        if way >= _NEIGHBORS:
            _, _, there, many = there
        if way == _NEIGHBORS:
            house = self.of[me].house
            there = [i for i in there if i not in house]
        size = own = len(there)  # `own` is where they themselves are in it, if they are
        if way in (_COWORKERS, _SCHOOLMATES):
            own = there.index(me)
            size -= 1
        found = []
        for share in shares:
            place = int(share * size)
            found.append(there[place if place < own else place + 1])
        known = self.feelings[me]
        felt = dict(zip(known[::3], known[1::3]))
        return found, [(i, felt[i]) for i in felt.keys() & (many or there)]

    def _those(self, kind: int, of: int, part: int,
               at: int) -> tuple[int, int, list[int], frozenset | None]:
        """(from when, until when, everyone in a group between those, the same as a set if they are
        many). It is kept until someone joins or leaves, for most moments find it as the one before
        did."""
        kept = self.groups.get((kind, of, part))
        if kept is None or not kept[0] <= at < kept[1]:
            begins, ends, found = -ALWAYS, ALWAYS, []
            for npc_id, first, last in self._spans(kind, of, part):
                person = self.of[npc_id]
                first, last = max(first, person.six), min(last, person.died + 1)
                if first >= last:
                    continue
                for edge in (first, last):
                    if edge > at:
                        ends = min(ends, edge)
                    else:
                        begins = max(begins, edge)
                if first <= at < last:
                    found.append(person.id)
            kept = self.groups[kind, of, part] = (
                begins, ends, found, frozenset(found) if len(found) > _MANY else None)
        return kept

    def _spans(self, kind: int, of: int, part: int):
        """(who, the first second they belong to the group, the first second they no longer do)."""
        if kind == _COWORKERS:
            for npc_id in self.staff.get(of, ()):
                for place, started, ended in self.jobs[npc_id]:
                    if place == of and ended >= self.since:
                        yield npc_id, started + 1, ended + 1
        elif kind == _SCHOOLMATES:  # of one settlement, who began within a year of `part`
            for year in (part - 1, part, part + 1):
                for npc_id in self.classes.get((of, year), ()):
                    _, started, ended = self.school[npc_id]
                    yield npc_id, started + 1, ended + 1
        else:  # neighbors, grown or not
            for npc_id in self.nears[of]:
                birthday = self.of[npc_id].grown
                yield (npc_id, birthday, ALWAYS) if part else (npc_id, -ALWAYS, birthday)

    # Feelings, and everyone's newest encounter

    def forget(self) -> None:
        # Whose -> for each other person: their ID, the feeling, minus the times they had to do with
        # each other. In one array, because it takes a tenth of what lists do.
        self.feelings: dict[int, array] = {}
        self.last: dict[int, int] = {}
        self.sides: list[tuple] = []  # what `rows` gives next
        self.changed: set[tuple[int, int]] = set()

    def size(self) -> int:
        """How many feelings are kept."""
        return sum(map(len, self.feelings.values())) // 3

    def missing(self, wanted: list[int] | None) -> list[int]:
        """Those of these people, or of everyone, whose feelings are not kept yet. From now on they
        count as kept, so whoever asks has to read them."""
        found = [i for i in (self.of if wanted is None else wanted) if i not in self.feelings]
        for npc_id in found:
            self.feelings[npc_id] = array("q")
        return found

    def keep(self, rows) -> None:
        """(whose, about whom, the feeling, minus the times), each person's together."""
        before = add = None
        for one, *feeling in rows:
            if one != before:
                before, known = one, self.feelings.get(one)
                add = (array("q") if known is None else known).extend  # not of the dead
            add(feeling)

    def newest(self, rows) -> None:
        """(id, encounter)."""
        self.last.update(rows)

    def feeling(self, one: int, two: int) -> int | None:
        known = self.feelings[one]
        return known[known.index(two) + 1] if two in known else None

    def mark(self, one: int, two: int, feeling: int) -> None:
        """The same feeling, with more known about it."""
        known = self.feelings[one]
        known[known.index(two) + 1] = feeling

    def felt(self, encounter: int, role: int, one: int, two: int, why: int, old: int,
             new: int) -> None:
        """Something happened between two people, and one of them now feels `new` instead of `old`."""
        known = self.feelings[one]
        self.sides.append((encounter, role, one, why, *(
            (new >> part & 127) - (old >> part & 127) for part in (0, 7, 14)), self.last.get(one)))
        self.last[one] = encounter
        self.changed.add((one, two))
        if two in known:
            place = known.index(two)
            known[place + 1] = new
            known[place + 2] -= 1
        else:
            known.extend((two, new, -1))

    def rows(self) -> tuple[list[tuple], list[tuple], list[tuple]]:
        """What to save since the last time: rows of encounter_side, feeling and last_encounter."""
        felt = []
        for one, two in sorted(self.changed):
            known = self.feelings[one]
            place = known.index(two)
            feeling = known[place + 1] ^ MARK
            felt.append((one, two, feeling & 127, feeling >> 7 & 127, feeling >> 14 & 127,
                         -known[place + 2], feeling >> OPEN or None))
        sides, newest = self.sides, [(i, self.last[i]) for i in sorted({i for i, _ in self.changed})]
        self.sides, self.changed = [], set()
        return sides, felt, newest


_NOBODY = (0, 0, [], None)
