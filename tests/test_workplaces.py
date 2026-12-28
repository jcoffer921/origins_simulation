"""Workplaces that grow, shrink, close and open (step A, part 2)."""
import collections
import json

from origin.bench.jobs import change_rules
from origin.config import default_config
from origin.engine import desk, hiring, workplaces
from origin.engine.clock import DAY, YEAR
from origin.engine.occupations import OCCUPATIONS
from origin.engine.population import check_invariants
from origin.knowledge import player
from origin.store.db import SaveError, open_save
from origin.store.work import (
    ACCEPTED, CUT, GIVEN_UP, LOOKING, LOST, OUT, RESERVED, SHRANK, SHUT)
from origin.world.region import create_world
from tests.helpers import StoreCase
from tests.test_leaving_work import NOBODY
from tests.town import BASE, CLERK, COOK, ELECTRICIAN, NURSE, TEACHER, Town, rules

STILL = {"drift": 0.0, "closing": 0.0}


def demand(**changes):
    return {"demand": BASE.work["demand"] | STILL | changes}


class Case(StoreCase):
    def towns(self, work=None, **changes):
        """The same town on the simple desk and on the fast one. Nobody acts of their own accord
        unless `work` says so."""
        for reference in (False, True):
            config = rules(reference=reference, **{**NOBODY, **(work or {}), **demand(**changes)})
            town = Town(self.directory / f"{len(list(self.directory.iterdir()))}.save", config)
            self.track(town.store)
            yield town

    def sound(self, town):
        self.assertEqual(check_invariants(town.store), [])

    def view(self, town, day=None):
        conn = player.open_read(town.store.path)
        self.addCleanup(conn.close)
        return player.PlayerView(conn, None if day is None else day * DAY)

    def pupils(self, town, number, age):
        return [town.person(age=age, born=-round(age * YEAR)) for _ in range(number)]


class Comparing(StoreCase):
    """The rule itself, with nothing else in sight."""

    def test_less_than_a_whole_post_changes_nothing(self):
        self.assertEqual(workplaces.compare({1: 2.6, 2: 3.3}, {1: 2, 2: 3}, 0.05), [])
        self.assertEqual(workplaces.compare({1: 1.4, 2: 2.7}, {1: 2, 2: 3}, 0.05), [])

    def test_one_post_opens_where_it_is_furthest_behind(self):
        self.assertEqual(workplaces.compare({1: 2.6, 2: 3.9}, {1: 2, 2: 3}, 0.05), [(2, 1)])

    def test_one_closes_where_it_is_furthest_ahead(self):
        self.assertEqual(workplaces.compare({1: 1.4, 2: 2.1}, {1: 2, 2: 3}, 0.05), [(2, -1)])

    def test_a_large_workplace_changes_by_up_to_a_twentieth(self):
        self.assertEqual(workplaces.compare({1: 80.0}, {1: 60}, 0.05), [(1, 1)] * 3)
        self.assertEqual(workplaces.compare({1: 58.0}, {1: 60}, 0.05), [(1, -1)] * 2)

    def test_what_it_cannot_open_again_yet_is_left_out(self):
        self.assertEqual(workplaces.compare({1: 4.0, 2: 3.4}, {1: 2, 2: 3}, 0.05, {1}), [])

    def test_need_taken_over_does_not_count_against_the_limit(self):
        self.assertEqual(workplaces.compare({1: 6.0}, {1: 2}, 0.05), [(1, 1)])
        self.assertEqual(workplaces.compare({1: 6.0}, {1: 2}, 0.05, (), {1: 2.0}), [(1, 1)] * 3)
        # Never more than it lacks.
        self.assertEqual(workplaces.compare({1: 4.5}, {1: 2}, 0.05, (), {1: 9.0}), [(1, 1)] * 2)

    def test_parts_of_posts_taken_over_add_up(self):
        self.assertEqual(sorted(workplaces.compare(
            {1: 0.7, 2: 0.7, 3: 0.7, 4: 5}, {4: 5}, 0.05, (), {1: 0.7, 2: 0.7, 3: 0.7})),
            [(1, 1), (2, 1)])

    def test_the_limit_stays_for_everything_else(self):
        """What it lacks besides, and what it may not open again yet, get nothing extra."""
        self.assertEqual(sorted(workplaces.compare(
            {1: 9.0, 2: 4.0}, {1: 2, 2: 2}, 0.05, (), {2: 2.0})), [(1, 1), (2, 1), (2, 1)])
        self.assertEqual(workplaces.compare(
            {1: 9.0, 2: 4.0}, {1: 2, 2: 2}, 0.05, {2}, {2: 2.0}), [(1, 1)])
        self.assertEqual(sorted(workplaces.compare(  # nor does an older lack of the same kind
            {1: 9.0, 2: 4.0}, {1: 2, 2: 2}, 0.05, (), {1: 1.0, 2: 1.0})),
            [(1, 1), (1, 1), (2, 1)])
        self.assertEqual(workplaces.compare(  # it had enough of these before
            {1: 9.0, 2: 4.0}, {1: 2, 2: 4}, 0.05, (), {2: 2.0}), [(1, 1)])
        self.assertEqual(workplaces.compare({1: 50.0}, {1: 60}, 0.05, (), {1: 5.0}),
                         [(1, -1)] * 3)


class Growing(Case):
    def test_more_pupils_bring_another_teacher(self):
        """The need follows ages: four of the eight children reach school age."""
        for town in self.towns():
            self.pupils(town, 4, 10), self.pupils(town, 4, 5.5)
            town.post(TEACHER, grade=2, holder=town.person())
            town.trade(first=DAY)
            town.advance(2)
            self.assertEqual(town.one("SELECT COUNT(*) FROM post"), (1,))
            town.advance(200)  # the second review, half a year after the first
            self.assertEqual(town.rows(
                "SELECT occupation, grade, holder_id, since, cut_at FROM post WHERE id = 2"),
                [(TEACHER, 2, None, DAY + YEAR // 2, None)])
            self.assertEqual(town.rows("SELECT post_id, opening, cause_event_id FROM vacancy"),
                             [(2, 1, None)])
            self.assertEqual(town.rows("SELECT 1 FROM event WHERE sim_time > 0"), [])
            self.sound(town)

    def test_only_people_within_reach_count(self):
        for town in self.towns():
            for _ in range(4):
                town.person(age=5, born=-round(5.5 * YEAR), region=town.far)
            self.pupils(town, 4, 10)
            town.post(TEACHER, holder=town.person())
            town.trade()
            town.advance(200)
            self.assertEqual(town.one("SELECT COUNT(*) FROM post"), (1,))


class Shrinking(Case):
    def school(self, town, posts=2):
        """Half the pupils are nearly 18."""
        self.pupils(town, 4, 10), self.pupils(town, 4, 17.8)
        staff = [town.person() for _ in range(posts)]
        for number, who in enumerate(staff):  # the first has been there longest
            town.post(TEACHER, holder=who, since=-(9 - number) * YEAR)
        return staff

    def test_an_empty_post_goes_first_and_nobody_is_told(self):
        for town in self.towns():
            self.school(town, 1)
            town.post(TEACHER, closes=400 * DAY)
            town.trade(first=100 * DAY)
            town.advance(101)
            self.assertEqual(town.rows("SELECT id, cut_at, cut_why, cut_event FROM post"),
                             [(1, None, None, None), (2, 100 * DAY, SHRANK, None)])
            self.assertEqual(town.one("SELECT state FROM vacancy"), (CUT,))
            self.assertEqual(town.rows("SELECT 1 FROM event WHERE sim_time > 0"), [])
            self.sound(town)

    def test_whoever_came_last_gets_sixty_days_and_then_loses_the_job(self):
        for town in self.towns():
            first, last = self.school(town)
            home = town.one("SELECT household_id FROM npc WHERE id = ?", last)[0]
            partner = town.person(household=home)
            town.trade(first=100 * DAY)
            town.advance(159)
            self.assertEqual(town.rows("SELECT ended FROM job"), [(None,), (None,)])
            self.assertEqual(self.view(town).timeline(last)[1:], self.view(town, 99).timeline(last)[1:])
            self.sound(town)
            town.advance(2)
            self.assertEqual(town.rows("SELECT npc_id, ended, why FROM job ORDER BY 1"),
                             [(first, None, None), (last, 160 * DAY, LOST)])
            cut, loss = town.rows("SELECT id, kind, cause_event_id FROM event WHERE sim_time > 0")
            self.assertEqual((cut[1], loss[1], loss[2]), ("post_cut", "job_loss", cut[0]))
            self.assertEqual(town.rows("SELECT * FROM exposure"), [(loss[0], partner)])
            self.assertEqual(town.rows("SELECT 1 FROM vacancy"), [])
            self.sound(town)
            item = self.view(town).timeline(last)[-1]
            self.assertEqual((item["kind"], item["reason"], item["cause"]),
                             ("job_loss", "Reason unknown", None))
            self.assertNotIn("post_cut", json.dumps(self.view(town).recent()))

    def test_someone_who_leaves_in_time_loses_nothing_and_is_not_replaced(self):
        for town in self.towns():
            _, last = self.school(town)
            town.trade(first=100 * DAY)
            town.queue(130 * DAY, hiring.LEAVING, "job_end", last, {"why": "left"})
            town.advance(300)
            self.assertEqual(town.one("SELECT ended, why FROM job WHERE npc_id = ?", last),
                             (130 * DAY, 3))
            self.assertEqual(town.rows("SELECT 1 FROM vacancy"), [])
            self.assertEqual(town.rows("SELECT 1 FROM event WHERE kind = 'job_loss'"), [])
            self.sound(town)

    def reserved(self, town, who, starts):
        """`who` has accepted a clerk's post elsewhere."""
        post = town.post(CLERK, workplace=2)
        town.store.conn.execute("UPDATE post SET openings = 1 WHERE id = ?", (post,))
        town.put("vacancy", 1, post, 1, -DAY, 0, RESERVED, None, who, starts * DAY, None)
        town.put("application", 1, who, -DAY, "public notice", "", ACCEPTED, 1, 0, 0, None)
        state, since = town.one("SELECT state, since FROM worker WHERE npc_id = ?", who)
        town.put("worker", who, state, since, None, 1)
        town.queue(starts * DAY, hiring.STARTING, "job_start", 1)

    def test_someone_who_already_has_another_job_goes_to_it(self):
        """The second between two jobs, and some days between them: never two at once."""
        for starts in (160, 170, 150):
            for town in self.towns():
                _, last = self.school(town)
                self.reserved(town, last, starts)
                town.trade(first=100 * DAY)
                town.advance(165)
                self.sound(town)
                ended = town.one("SELECT ended, why FROM job WHERE npc_id = ? AND post_id = 2", last)
                self.assertEqual(ended, (150 * DAY, 1) if starts == 150 else (160 * DAY, LOST))
                if starts == 170:
                    self.assertEqual(town.one("SELECT state, accepted FROM worker WHERE npc_id = ?",
                                              last), (LOOKING, 1))
                town.advance(10)
                self.assertEqual(town.rows("SELECT post_id, started FROM job WHERE npc_id = ?"
                                           " AND ended IS NULL", last), [(3, starts * DAY)])
                self.sound(town)

    def test_the_new_job_disappears_for_someone_who_lost_the_old_one(self):
        """EMP-06: they have neither, and look again."""
        for town in self.towns():
            _, last = self.school(town)
            self.reserved(town, last, 170)
            town.trade(first=100 * DAY)
            town.advance(161)
            with town.store.transaction():
                hiring.Hiring(town.store, desk.PlainDesk(town.store, town.config.work)).cut(
                    3, SHRANK, None)
            self.assertEqual(town.one("SELECT state, accepted FROM worker WHERE npc_id = ?", last),
                             (LOOKING, None))
            self.sound(town)
            town.advance(30)
            self.assertEqual(town.rows("SELECT 1 FROM job WHERE npc_id = ? AND ended IS NULL",
                                       last), [])

    def test_the_draw_that_settles_a_tie_belongs_to_the_people(self):
        chosen = set()
        for seed in range(1, 9):
            town = Town(self.directory / f"tie-{seed}.save", rules(**NOBODY, **demand()), seed)
            self.track(town.store)
            self.pupils(town, 4, 10), self.pupils(town, 4, 17.8)
            for _ in range(2):
                town.post(TEACHER, holder=town.person(), since=-YEAR)
            town.trade(first=100 * DAY)
            town.advance(101)
            chosen.add(town.one("SELECT id FROM post WHERE cut_at IS NOT NULL")[0])
        self.assertEqual(chosen, {1, 2})


class Closing(Case):
    SURE = {"closing": 2.0}

    def shop(self, town):
        """Workplace 1 has two people, a notice, and someone hired who has not begun."""
        self.staff = [town.person() for _ in range(2)]
        for who in self.staff:
            town.post(COOK, holder=who)
        town.post(COOK, closes=300 * DAY)
        self.next = town.person(state=OUT)
        town.post(CLERK)
        town.store.conn.execute("UPDATE post SET openings = 1 WHERE id = 4")
        town.put("vacancy", 1, 4, 1, -DAY, 0, RESERVED, None, self.next, 40 * DAY, None)
        town.put("application", 1, self.next, -DAY, "public notice", "", ACCEPTED, 1, 0, 0, None)
        town.put("worker", self.next, OUT, -YEAR, None, 1)
        town.queue(40 * DAY, hiring.STARTING, "job_start", 1)

    def only_the_first_closes(self, town):
        town.store.conn.execute("UPDATE queue SET due_time = ? WHERE kind = 'workplace_review'"
                                " AND subject_id > 1", (300 * DAY,))

    def test_everything_that_follows_from_an_announcement(self):
        """EMP-04, EMP-22, EMP-31."""
        for town in self.towns(**self.SURE):
            self.shop(town)
            other = town.person()
            town.post(COOK, workplace=2, holder=other)
            town.trade(first=10 * DAY)
            self.only_the_first_closes(town)
            town.advance(11)
            closure, cancelled = town.rows("SELECT id, kind FROM event WHERE sim_time > 0")
            self.assertEqual((closure[1], cancelled[1]), ("closure", "hiring_cancelled"))
            self.assertEqual(town.one("SELECT closing_at FROM workplace WHERE id = 1"), (70 * DAY,))
            self.assertEqual(town.rows("SELECT state FROM vacancy WHERE state < 3"), [])
            self.assertEqual(town.rows("SELECT id, cut_at, cut_why, cut_event FROM post"),
                             [(1, 70 * DAY, SHUT, closure[0]), (2, 70 * DAY, SHUT, closure[0]),
                              (3, 10 * DAY, SHUT, closure[0]), (4, 10 * DAY, SHUT, closure[0]),
                              (5, None, None, None)])
            self.sound(town)
            seen = self.view(town)
            shown, = [item for item in seen.recent() if item["kind"] == "closure"]
            self.assertEqual((shown["detail"], shown["people"], shown["date"]),
                             ("Employer 1, on 2026-03-12", [], "2026-01-11"))
            self.assertEqual([seen.timeline(who)[-1]["kind"] for who in self.staff],
                             ["closure"] * 2)
            self.assertNotEqual(seen.timeline(other)[-1]["kind"], "closure")
            self.assertNotEqual(seen.timeline(self.next)[-1]["kind"], "closure")
            self.assertEqual(self.view(town, 9).recent(), [])
            town.advance(60)
            self.assertEqual(town.rows("SELECT npc_id, ended, why FROM job WHERE ended > 0"),
                             [(who, 70 * DAY, LOST) for who in self.staff])
            self.assertEqual(town.rows("SELECT DISTINCT cause_event_id FROM event"
                                       " WHERE kind = 'job_loss'"), [closure[:1]])
            for who in self.staff:
                told, lost = self.view(town).timeline(who)[-2:]
                self.assertEqual((lost["kind"], lost["reason"], lost["cause"]),
                                 ("job_loss", None, told["key"]))
            self.sound(town)

    def test_its_need_passes_to_the_others_when_it_closes(self):
        for town in self.towns(**self.SURE):
            self.shop(town)
            town.post(COOK, workplace=2, holder=town.person())
            town.post(COOK, workplace=3, holder=town.person())  # out of reach
            town.trade(first=10 * DAY)
            self.only_the_first_closes(town)
            town.store.conn.execute("DELETE FROM queue WHERE kind = 'workplace_review'"
                                    " AND subject_id > 1")
            town.advance(69)
            shares = "SELECT workplace_id, occupation, share FROM workplace_need ORDER BY 1, 2"
            before = town.rows(shares)
            self.assertEqual(before, [(1, CLERK, 1000), (1, COOK, 3000), (2, COOK, 1000),
                                      (3, COOK, 1000)])
            town.advance(2)
            self.assertEqual(town.rows(shares),
                             [(2, CLERK, 1000), (2, COOK, 4000), (3, COOK, 1000)])
            town.advance(400)
            self.assertEqual(town.one("SELECT COUNT(*) FROM workplace"), (3,))

    def test_what_it_takes_over_opens_at_its_next_review_and_only_once(self):
        """EMP-39."""
        for town in self.towns(**self.SURE):
            self.shop(town)  # three cooks' posts and a clerk's
            town.post(COOK, workplace=2, holder=town.person())
            town.trade(first=10 * DAY)
            self.only_the_first_closes(town)  # the other has its review on day 300
            town.store.conn.execute("DELETE FROM queue WHERE kind = 'vacancy_close'")
            took = "SELECT occupation, taken_over FROM workplace_need WHERE workplace_id = 2"
            town.advance(100)
            self.assertEqual(town.rows(took + " ORDER BY 1"), sorted([(CLERK, 1000),
                                                                      (COOK, 3000)]))
            change_rules(town.store, demand=town.config.work["demand"] | {"closing": 0.0})
            town.advance(201)
            self.assertEqual(collections.Counter(town.rows(
                "SELECT occupation, since FROM post WHERE workplace_id = 2 AND since > 0")),
                {(COOK, 300 * DAY): 3, (CLERK, 300 * DAY): 1})
            self.assertEqual(town.one("SELECT COUNT(*) FROM vacancy v JOIN post p"
                                      " ON p.id = v.post_id WHERE p.workplace_id = 2"
                                      " AND v.opened_at = ?", 300 * DAY), (4,))
            self.assertEqual({row[1] for row in town.rows(took)}, {0})
            self.sound(town)

    def test_an_allowance_that_was_not_needed_is_gone(self):
        for town in self.towns():
            town.post(COOK, holder=town.person())
            town.trade(first=10 * DAY)
            town.store.conn.execute("UPDATE workplace_need SET taken_over = 5000")
            town.advance(11)
            town.store.conn.execute("UPDATE workplace_need SET share = 6000")
            town.advance(200)
            self.assertEqual(town.one("SELECT COUNT(*) FROM post"), (2,))

    def test_a_new_one_opens_where_nobody_else_can_serve(self):
        for town in self.towns(**self.SURE):
            self.shop(town)
            town.store.conn.execute("UPDATE workplace SET sector = 'Law' WHERE id = 2")
            town.trade(first=10 * DAY)
            self.only_the_first_closes(town)
            town.advance(249)
            self.assertEqual(town.one("SELECT COUNT(*) FROM workplace"), (3,))
            town.advance(2)
            self.assertEqual(town.rows("SELECT region_id, sector, name, closing_at FROM workplace"
                                       " WHERE id = 4"), [(town.near, "Business", "Employer 4",
                                                           None)])
            self.assertEqual(collections.Counter(town.rows(
                "SELECT occupation, holder_id, since FROM post WHERE workplace_id = 4")),
                {(COOK, None, 250 * DAY): 3, (CLERK, None, 250 * DAY): 1})
            self.assertEqual(town.one("SELECT COUNT(*) FROM vacancy WHERE state = 0"), (4,))
            shown = next(item for item in self.view(town).recent()
                         if item["date"] == "2026-09-08")
            self.assertEqual((shown["kind"], shown["detail"], shown["people"]),
                             ("workplace_opened", "Employer 4", []))
            self.sound(town)
            due, = town.one("SELECT due_time FROM queue WHERE kind = 'workplace_review'"
                            " AND subject_id = 4")
            self.assertEqual(due, 250 * DAY + YEAR // 2)

    def test_while_less_than_a_whole_post_is_needed_none_opens(self):
        """EMP-36. It is looked at again 180 days later."""
        for town in self.towns(**self.SURE):
            self.shop(town)
            town.store.conn.execute("UPDATE workplace SET sector = 'Law' WHERE id = 2")
            town.trade(first=10 * DAY)
            self.only_the_first_closes(town)
            town.store.conn.execute("DELETE FROM queue WHERE kind = 'workplace_review'"
                                    " AND subject_id > 1")
            town.advance(100)
            town.store.conn.execute("UPDATE workplace_need SET share = 400 WHERE workplace_id = 1")
            town.advance(329)
            self.assertEqual(town.one("SELECT COUNT(*) FROM workplace"), (3,))
            town.store.conn.execute("UPDATE workplace_need SET share = 600 WHERE workplace_id = 1")
            town.advance(2)
            self.assertEqual(town.one("SELECT COUNT(*) FROM workplace"), (4,))
            self.assertEqual(town.one("SELECT COUNT(*) FROM post WHERE workplace_id = 4"), (1,))

    def test_another_of_its_kind_takes_over_instead_of_a_new_one(self):
        """One that came to be within reach while its people waited."""
        for town in self.towns(**self.SURE):
            self.shop(town)
            town.store.conn.execute("UPDATE workplace SET sector = 'Law' WHERE id = 2")
            town.trade(first=10 * DAY)
            self.only_the_first_closes(town)
            town.store.conn.execute("DELETE FROM queue WHERE kind = 'workplace_review'"
                                    " AND subject_id > 1")
            town.advance(100)
            town.store.conn.execute("UPDATE workplace SET sector = 'Business' WHERE id = 2")
            town.advance(400)
            self.assertEqual(town.one("SELECT COUNT(*) FROM workplace"), (3,))
            self.assertEqual(town.rows("SELECT workplace_id, occupation, share FROM workplace_need"),
                             [(2, CLERK, 1000), (2, COOK, 3000)])

    def test_a_job_lost_to_a_cut_before_the_closure_stays_unexplained(self):
        """Notice of a cut came first, so the closure is not its cause."""
        for town in self.towns():
            self.pupils(town, 4, 10), self.pupils(town, 4, 17.8)
            staff = [town.person() for _ in range(2)]
            for number, who in enumerate(staff):
                town.post(TEACHER, holder=who, since=-(9 - number) * YEAR)
            town.trade(first=100 * DAY)
            town.advance(101)
            change_rules(town.store, **demand(**self.SURE))
            town.store.conn.execute("UPDATE queue SET due_time = ? WHERE kind = 'workplace_review'"
                                    " AND subject_id = 1", (120 * DAY,))
            town.advance(90)
            lost = {who: self.view(town).timeline(who)[-1] for who in staff}
            self.assertEqual([lost[who]["date"] for who in staff], ["2026-06-30", "2026-06-10"])
            self.assertEqual([bool(lost[who]["cause"]) for who in staff], [True, False])
            self.sound(town)


class GivingUp(Case):
    def test_a_post_empty_for_two_years_goes_and_does_not_come_back_for_two(self):
        for town in self.towns():
            for _ in range(3):
                town.post(COOK, holder=town.person())
            town.post(ELECTRICIAN)  # nobody here can do this
            town.trade(first=700 * DAY)
            town.advance(701)
            self.assertEqual(town.one("SELECT cut_at FROM post WHERE id = 4"), (None,))
            town.advance(183)
            gone = 700 * DAY + YEAR // 2
            self.assertEqual(town.rows("SELECT id, cut_at, cut_why, cut_event FROM post"
                                       " WHERE cut_at IS NOT NULL"), [(4, gone, GIVEN_UP, None)])
            town.advance(3 * YEAR // 2 // DAY)
            self.assertEqual(town.one("SELECT COUNT(*) FROM post"), (4,))
            town.advance(YEAR // 2 // DAY + 2)
            self.assertEqual(town.rows("SELECT occupation, since FROM post WHERE id > 4"),
                             [(ELECTRICIAN, gone + 2 * YEAR)])
            self.sound(town)

    def test_a_post_someone_is_about_to_begin_in_is_kept(self):
        for town in self.towns():
            who = town.person(state=OUT)
            town.post(COOK, since=-3 * YEAR)
            town.store.conn.execute("UPDATE post SET openings = 1")
            town.put("vacancy", 1, 1, 1, -DAY, 0, RESERVED, None, who, 9 * DAY, None)
            town.put("application", 1, who, -DAY, "public notice", "", ACCEPTED, 1, 0, 0, None)
            town.put("worker", who, OUT, -YEAR, None, 1)
            town.queue(9 * DAY, hiring.STARTING, "job_start", 1)
            town.trade(first=DAY)
            town.advance(10)
            self.assertEqual(town.rows("SELECT holder_id, cut_at FROM post"), [(who, None)])


class Blind(Case):
    """EMP-32: it follows how old people are, and nothing else about them."""

    def result(self, *, adults, age=30, sex="f"):
        town = Town(self.directory / f"{len(list(self.directory.iterdir()))}.save",
                    rules(**NOBODY, **demand(drift=0.2)))
        self.track(town.store)
        self.pupils(town, 2, 10), self.pupils(town, 5, 5.5)
        for number in range(6):
            state = adults[number % len(adults)]
            who = town.person(sex=sex, age=age, state=state)
        for _ in range(4):
            town.post(TEACHER, holder=town.person(age=40))
            town.post(NURSE, holder=town.person(age=40), workplace=2)
        town.trade(first=30 * DAY)
        town.advance(3 * YEAR // DAY)
        self.sound(town)
        return town.rows("SELECT workplace_id, occupation, since, cut_at FROM post ORDER BY id")

    def test_work_looking_and_identity_change_nothing_and_ages_do(self):
        usual = self.result(adults=(OUT,))
        self.assertGreater(len(usual), 8)
        self.assertEqual(self.result(adults=(LOOKING,)), usual)
        self.assertEqual(self.result(adults=(OUT, LOOKING), sex="m"), usual)
        self.assertNotEqual(self.result(adults=(OUT,), age=79), usual)


class Beginning(StoreCase):
    def test_every_workplace_starts_in_balance(self):
        create_world(self.directory / "w.save", seed=8)
        store = self.track(open_save(self.directory / "w.save"))
        find = store.conn.execute
        self.assertEqual(find(
            "SELECT workplace_id, occupation, share / 1000 FROM workplace_need ORDER BY 1, 2"
            ).fetchall(), find("SELECT workplace_id, occupation, COUNT(*) FROM post"
                               " GROUP BY 1, 2 ORDER BY 1, 2").fetchall())
        self.assertEqual(find("SELECT SUM(number) FROM people_served").fetchone(), (2000,))
        self.assertEqual(find("SELECT COUNT(*), MIN(due_time) > 0, MAX(due_time) <= ? FROM queue"
                              " WHERE kind = 'workplace_review'", (YEAR // 2,)).fetchone(),
                         (find("SELECT COUNT(*) FROM workplace").fetchone()[0], 1, 1))

    def test_every_occupation_has_a_need_for_every_age(self):
        settings = default_config().work["demand"]
        self.assertEqual(set(settings["needs"]) - {"other"} - {
            o.name for o in OCCUPATIONS.values()}, set())
        self.assertTrue(all(len(row) == len(settings["ages"])
                            for row in settings["needs"].values()))
        self.assertEqual(settings["needs"]["Teacher"], [0, 1, 0, 0, 0, 0, 0])

    def test_older_worlds_of_step_a_are_refused_and_not_changed(self):
        for rules_version, made_by, note in ((4, "part 1 of step A.*new world", "demand"),
                                             (5, "part 2 of step A.*new world", "closures"),
                                             (6, "part 2 of step A.*new world", "high school")):
            path = self.directory / f"old{rules_version}.save"
            create_world(path, seed=2)
            store = open_save(path)
            store.conn.execute("UPDATE world_policy SET rules_version = ?", (rules_version,))
            store.close()
            before = path.read_bytes()
            with self.assertRaisesRegex(SaveError, made_by):
                open_save(path)
            self.assertEqual(player.made_before(path), note)
            self.assertEqual(path.read_bytes(), before)
