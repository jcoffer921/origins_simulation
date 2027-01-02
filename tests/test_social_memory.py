"""What the step between people remembers (engine/social_memory.py, and rust/src/memory.rs), beside
the plain question to the save. Both versions must answer alike."""
import collections
import dataclasses
import random
import unittest
from unittest import mock

from origin.config import default_config
from origin.engine import calendar, friends, rng, social, social_memory, versions
from origin.engine.clock import DAY, YEAR
from origin.engine.scheduler import advance
from origin.engine.social_memory import ALWAYS, MARK, OPEN, WAYS
from origin.store import encounters
from origin.store.digest import world_digest
from tests.helpers import engine, rust_built
from tests.test_social import END, VERSIONS, Worlds

KINDS = [social_memory.Memory] + ([versions.part()[0].Memory] if rust_built() else [])


def small(kind, former=5):
    return kind(lambda time: calendar.to_date(time).year, former)


def jobs_of(memory, npc_id, times):
    return [(memory.job(npc_id, at), memory.last_job(npc_id, at)) for at in times]


class OnePerson(unittest.TestCase):
    def test_the_last_job_before_a_page_is_kept_when_two_more_follow_in_it(self):
        """Somebody between two jobs still has a last workplace (found at 100,000 people)."""
        for kind in KINDS:
            memory = small(kind)
            memory.people([(7, 0, None, 1, 1)], 10, None)
            memory.work([(7, 1, 5, 10), (7, 2, 11, 90), (7, 3, 120, 140), (7, 4, 150, 170),
                         (7, 5, 180, None)], 100)
            self.assertEqual(jobs_of(memory, 7, (110, 130, 145, 160, 175, 200)), [
                (None, 2), (3, 2), (None, 3), (4, 3), (None, 4), (5, 4)], kind)
            memory.work([(7, 5, 180, 250), (7, 6, 260, None)], 200)
            self.assertEqual(jobs_of(memory, 7, (210, 255, 261)),
                             [(5, 4), (None, 5), (6, 5)], kind)

    def test_someone_who_left_while_nobody_acted_is_no_longer_a_coworker(self):
        """Pages in which nobody acts are not read, so a job may have ended well before `since`."""
        for kind in KINDS:
            memory = small(kind)
            memory.people([(i, 0, None, 1, i) for i in (3, 4)], 10, None)
            memory.neighbors([[3], [4]])
            memory.work([(3, 1, 5, None), (4, 1, 5, None)], 100)
            self.assertEqual(memory.around(3, 110)[4], 1)
            memory.work([(4, 1, 5, 150)], 200)
            self.assertEqual(memory.around(3, 210)[4], 0, kind)

    def test_who_may_play_together_and_who_is_a_brother_or_sister(self):
        """Two children of 6 to 12, or a brother or sister with one of them. Seen in 2040."""
        at, ages = 40 * YEAR, {1: 45, 2: 9, 3: 15, 4: 30, 5: 12, 6: 13, 7: 16, 8: 6}
        rows = [(i, at - age * YEAR - 1, None, 1, 1 if i < 4 else i) for i, age in ages.items()]
        # 1 is a parent of 2, 3 and 4. 90, who is dead and not in the list, is a parent of 6 and 7.
        family = [(1, 2), (1, 3), (1, 4), (90, 6), (90, 7), (91, 2), (91, 3)]
        for kind in KINDS:
            memory = small(kind)
            memory.people(rows, at - 19 * YEAR, lambda born: (
                born + 6 * YEAR, born + 13 * YEAR, born + 18 * YEAR))
            memory.families(family)
            self.assertEqual([memory.siblings(i) for i in (2, 3, 5, 6)], [[4, 3], [4, 2], [], [7]])
            for one, two, expected in ((2, 5, 1), (2, 8, 1), (2, 3, 2), (2, 4, 2), (2, 1, 0),
                                       (3, 7, 0), (6, 7, 0), (5, 6, 0), (3, 4, 0), (1, 4, 0)):
                self.assertEqual(memory.playmates(one, two, at), expected, (one, two))
                self.assertEqual(memory.playmates(two, one, at), expected, (two, one))
            self.assertEqual(memory.playmates(2, 5, at + YEAR), 0)  # one of them is 13 now

    def test_a_class_that_goes_on_in_another_town_belongs_there_from_that_day(self):
        """1 and 2 live in town 3, which has only the first years. 4 and 5 live in town 7, where they go on."""
        for kind in KINDS:
            memory = small(kind)
            memory.people([(1, 0, None, 3, 1), (2, 0, None, 3, 2), (4, 0, None, 7, 4), (5, 0, None, 7, 5)], 10, None)
            memory.neighbors([[1, 2], [4, 5]])
            memory.missing(None)
            memory.moves([(3, 2026, 1000, 7), (3, 2027, 5000, 7)])
            year = 365 * DAY
            memory.work([], 0)
            memory.pupils([(1, 5, None), (2, year + 5, year + 6000), (4, 5, 4000), (5, year + 5, None)])
            self.assertTrue(memory.classmates(1, 4, 1000), kind)
            self.assertFalse(memory.classmates(1, 4, 999))
            self.assertEqual([memory.around(1, at)[6] for at in (999, 1000, 4000, 4001)], [0, 1, 1, 0], kind)
            self.assertEqual(memory.around(4, 999)[6], 0)
            self.assertEqual(memory.there(5, (0, 0, 0))[0] if memory.around(4, 1000)[6] else None, [1, 1, 1])
            self.assertEqual(memory.share(1, 4, 1000), "schoolmates")
            at = year + 5000  # the other class followed long ago: it moved at 5000
            self.assertEqual((memory.around(1, at)[6], memory.around(2, at)[6]), (2, 2), kind)
            memory.died(2, at)
            self.assertEqual(memory.around(1, at + 1)[6], 1, kind)

    def test_a_feeling_is_found_changed_and_counted(self):
        for kind in KINDS:
            memory = small(kind)
            self.assertEqual(memory.people([(i, 0, None, 1, i) for i in (3, 4, 9)], 10, None), 3)
            self.assertEqual(memory.missing([3, 9]), [3, 9])
            memory.keep([(3, 4, MARK | 50, -2), (3, 9, MARK | 60, -1)])
            memory.newest([(3, 77)])
            self.assertEqual(memory.missing([3, 4]), [4])
            self.assertEqual([memory.feeling(3, 4), memory.feeling(3, 9), memory.feeling(4, 3)],
                             [MARK | 50, MARK | 60, None])
            memory.mark(3, 9, MARK | 61)
            quarrel = MARK | 80 << OPEN | 7 << 14 | 9 << 7 | 63
            memory.felt(80, 0, 4, 3, 5, MARK | 50, MARK | 4)
            memory.felt(80, 1, 3, 9, 6, MARK | 61, MARK | 62)
            memory.felt(81, 0, 3, 9, 7, MARK | 62, quarrel)
            self.assertEqual(memory.rows(), (
                [(80, 0, 4, 5, -46, 0, 0, None), (80, 1, 3, 6, 1, 0, 0, 77),
                 (81, 0, 3, 7, 1, 9, 7, 80)],
                [(3, 9, 63, 9, 7, 3, 80), (4, 3, 4, 0, 0, 1, None)], [(3, 81), (4, 80)]), kind)
            self.assertEqual(memory.rows(), ([], [], []))
            self.assertEqual((memory.feeling(3, 9), memory.feeling(4, 3)), (quarrel, MARK | 4))
            self.assertEqual(memory.size(), 3)
            memory.forget()
            self.assertEqual((memory.size(), memory.missing(None)), (0, [3, 4, 9]))


@unittest.skipUnless(rust_built(), "the Rust part is not built")
class BothVersions(unittest.TestCase):
    def test_several_draws_from_one_hash(self):
        rust = versions.part()[0].draw_raw
        for count in (2, 6, 8):
            for number in range(300):
                key = (4611686018427387904 - number, number * 977, f"social {number}:x", number)
                self.assertEqual(rust(*key, count), rng.draw_raw(*key, count))
        self.assertRaises(ValueError, rust, 1, 1, "x", 1, 3)

    def test_every_question_in_a_made_up_town(self):
        """People are born, turn 6 and 18, die, change jobs, start and finish school."""
        rolls = random.Random(5)
        for town in range(12):
            both = [small(kind) for kind in KINDS]
            ids = sorted(rolls.sample(range(1, 900), 120))
            rows = [(i, rolls.randrange(-70, 5) * YEAR,
                     rolls.choice([None] * 5 + [rolls.randrange(6 * YEAR, 9 * YEAR)]),
                     rolls.randrange(2), rolls.randrange(40)) for i in ids]
            family = [(rolls.choice([*ids, 1000]), rolls.choice([*ids, 1001])) for _ in range(150)]
            family = [(a, b) for a, b in family if a != b]
            groups = [[n for n in range(40) if n % 5 == part] for part in range(5)]
            moved = [(0, 2026 + year, (year + 1) * YEAR + 77, 1) for year in range(4, 10)] if town % 2 else []
            for memory in both:
                memory.people(rows, -13 * YEAR, lambda born: (born + 6 * YEAR, born + 13 * YEAR, born + 18 * YEAR))
                memory.neighbors(groups)
                memory.families(family)
                memory.moves(moved)
                self.assertEqual(memory.missing(None), ids)
            state = {i: 5 * YEAR for i in ids}
            schooled = {}
            for since in range(6, 9):
                until, work, school = (since + 1) * YEAR, [], []
                for i in ids:
                    while rolls.random() < 0.7 and state[i] < until - 90:
                        began = rolls.randrange(max(state[i], (since - 1) * YEAR), until - 60) + 1
                        ends = rolls.randrange(began + 1, until)
                        work.append((i, rolls.randrange(6), began, ends))
                        state[i] = ends + 1
                    if i not in schooled and rolls.random() < 0.3:
                        schooled[i] = rolls.randrange((since - 1) * YEAR, until)
                        school.append((i, schooled[i], None))
                    elif i in schooled and rolls.random() < 0.3 and schooled[i] < since * YEAR:
                        school.append((i, schooled[i], since * YEAR + 5))
                for memory in both:
                    memory.work(sorted(work, key=lambda row: (row[0], row[2])), since * YEAR)
                    memory.pupils(school)
                for at in sorted(rolls.randrange(since * YEAR, until) + 1 for _ in range(60)):
                    for me in rolls.sample(ids, 12):
                        other = rolls.choice([i for i in ids if i != me])
                        asked = [[
                            memory.person(me), memory.here(me, at), memory.grown(me, at),
                            memory.job(me, at), memory.last_job(me, at), memory.year(me, at),
                            memory.classmates(me, other, at), memory.family(me, other),
                            memory.share(me, other, at), memory.feeling(me, other),
                            memory.siblings(me), memory.playmates(me, other, at)]
                            for memory in both]
                        self.assertEqual(asked[0], asked[1])
                        if not both[0].here(me, at):
                            continue
                        around = [memory.around(me, at) for memory in both]
                        self.assertEqual(*around)
                        shares = tuple(rolls.random() for _ in range(3))
                        for way, count in enumerate(around[0][1:]):
                            if count:
                                found = [memory.there(way, shares) for memory in both]
                                self.assertEqual(found[0][0], found[1][0])
                                self.assertEqual(sorted(found[0][1]), sorted(found[1][1]))
                                self.assertNotIn(me, found[0][0])
                        feeling = MARK | rolls.randrange(1 << 30)
                        for memory in both:
                            memory.felt(at, 0, me, other, 3, MARK | 50, feeling)
                self.assertEqual(*[memory.rows() for memory in both])
                self.assertEqual(both[0].size(), both[1].size())


class BesideTheSave(Worlds):
    def test_work_school_and_groups_are_those_of_the_save_on_every_date(self):
        real, seen, case = social.Social._read_facts, collections.Counter(), self

        def checked(self, since, until):
            real(self, since, until)
            memory, find = self.memory, self.conn.execute
            self._load(None)
            people = {row[0]: row[1:] for row in find("SELECT id, region_id, birth_time FROM npc")}
            jobs, school = collections.defaultdict(list), {}
            for npc_id, place, started, ended in find(
                    "SELECT npc_id, workplace_id, started, ended FROM job ORDER BY npc_id, started"):
                jobs[npc_id].append((place, started, ALWAYS if ended is None else ended))
            for npc_id, started, ended in find(
                    "SELECT npc_id, started, ended FROM education WHERE occupation = 0"):
                school[npc_id] = started, ALWAYS if ended is None else ended
            for number in range(1, 4):
                at = since + max(1, (until - since) * number // 3)
                staff, last, pupils = (collections.defaultdict(list) for _ in range(3))
                for npc_id, (home, born) in people.items():
                    now = [place for place, started, ended in jobs[npc_id] if started < at <= ended]
                    past = max(((ended, place) for place, _, ended in jobs[npc_id]
                                if at - 5 * YEAR <= ended < at), default=(0, None))[1]
                    case.assertEqual(memory.job(npc_id, at), now[0] if now else None)
                    if now:
                        staff[now[0]].append(npc_id)
                    else:
                        case.assertEqual(memory.last_job(npc_id, at), past)
                        last[npc_id] = past
                    started, ended = school.get(npc_id, (at, at))
                    year = calendar.to_date(started).year if started < at <= ended else None
                    case.assertEqual(memory.year(npc_id, at), year)
                    if year:
                        pupils[school_town(self, home, year, at), year].append(npc_id)
                for npc_id, (home, born) in list(people.items())[::7]:
                    if calendar.age(born, at) < 7:
                        continue
                    around = dict(zip(WAYS, memory.around(npc_id, at)[1:]))
                    place, year = memory.job(npc_id, at), memory.year(npc_id, at)
                    case.assertEqual(around["coworkers"], len(staff[place]) - 1 if place else 0)
                    grown = memory.grown(npc_id, at)
                    former = staff[last[npc_id]] if grown and not place and last[npc_id] else []
                    case.assertEqual(around["former coworkers"], len(former))
                    fellows = [i for began in (year - 1, year, year + 1)
                               for i in pupils.get((school_town(self, home, year, at), began), ())] if year else []
                    seen["away"] += bool(year) and school_town(self, home, year, at) != home
                    case.assertEqual(around["schoolmates"], len(fellows) - 1 if fellows else 0)
                    for way, group in (("coworkers", staff[place]), ("schoolmates", fellows)):
                        if around[way]:
                            others = [i for i in group if i != npc_id]
                            found, known = memory.there(WAYS.index(way), (0, 0.5, 0.999999))
                            case.assertEqual(found, [others[int(share * len(others))]
                                                     for share in (0, 0.5, 0.999999)])
                            case.assertTrue({i for i, _ in known} <= set(others))
                            seen[way] += 1
                    seen["former"] += bool(former)

        def school_town(self, home, year, at):
            """Where the save says that somebody of this town goes to school on this date."""
            return self.kinds.towns[self.kinds.schools(home, year, at // DAY)[0]]

        for version, span in zip(VERSIONS, (90 * DAY, 25 * DAY)):
            store = self.world()
            with mock.patch.object(social.Social, "_read_facts", checked), engine(version):
                advance(store, dataclasses.replace(default_config(), page_span_seconds=span), END)
            self.assertEqual(world_digest(store), self.whole)
        for what in ("coworkers", "schoolmates", "former", "away"):
            self.assertGreater(seen[what], 100, what)

    def test_feelings_are_those_of_the_save_after_every_stretch(self):
        real, seen = friends.Friends.save, set()

        def checked(self_, until):  # friends save last, and some feelings change through them alone
            real(self_, until)
            conn, memory, faults = store.conn, store.social.memory, 3 << social_memory.FAULT
            for one, two, feeling, _ in conn.execute(f"{social._FEELING} ORDER BY from_id LIMIT 3000"):
                if not store.social.whole:
                    continue
                self.assertEqual(memory.feeling(one, two) & ~faults, feeling)
                quarrel = (feeling ^ MARK) >> OPEN
                if quarrel and memory.feeling(one, two) & faults:
                    why, = conn.execute("SELECT why FROM encounter_side WHERE encounter_id = ?"
                                        " AND npc_id = ?", (quarrel, one)).fetchone()
                    self.assertEqual(encounters.why(why)[1] == encounters.OWN_FAULT,
                                     bool(memory.feeling(one, two) & social_memory.OWN))
            seen.add(store.social.whole)

        for version in VERSIONS:
            for change in ({}, {"page_size": 150}):
                store = self.world()
                with mock.patch.object(friends.Friends, "save", checked), engine(version):
                    advance(store, dataclasses.replace(default_config(), **change), END)
                self.assertEqual(world_digest(store), self.whole)
        self.assertEqual(seen, {True, False})  # all at once, and a few at a time


if __name__ == "__main__":
    unittest.main()
