"""One complete choice about work, case by case (qa/design-acceptance.md, EMP and HIST).

Every case runs on the simple desk and on the fast one.
"""
import json
import random
from unittest import mock

from origin.engine import aspirations, job_rules, lifecycle
from origin.engine.clock import DAY, YEAR
from origin.engine.desk import Desk, PlainDesk
from origin.engine.hiring import CLOSING, LEAVING, Hiring
from origin.engine.population import check_invariants
from origin.store.people import add_region
from origin.store.work import (
    ACCEPTED, CHANGED, CUT, DECLINED, FILLED, LAPSED, LOOKING, OFFERED, OPEN, OUT, PUT, RETIRED, SENT,
    UNFILLED, WITHDREW, WORKING)
from tests.helpers import StoreCase
from tests.town import CLERK, COOK, NURSE, PHYSICIAN, Town, rules

KEEN = {"seeker_bar": -100}        # whoever looks applies, and takes what is offered
HAPPY = {"stay_bonus": 1000}       # nobody leaves the job they have
EXPERT = (CLERK, 60, 0, 0)         # ranks above anyone without it


def both(test):
    """Run a case on each desk, in a town of its own."""
    def run(self):
        for reference in (False, True):
            with self.subTest(reference=reference):
                self.number = getattr(self, "number", 0) + 1
                self.reference = reference
                test(self)
    run.__doc__, run.__name__ = test.__doc__, test.__name__
    return run


class Case(StoreCase):
    reference = False
    number = 0

    def town(self, seed=1, **work) -> Town:
        self.number += 1
        town = Town(self.directory / f"{self.number}-{seed}.save",
                    rules(reference=self.reference, **(KEEN | work)), seed)
        self.track(town.store)
        return town

    def sound(self, town):
        self.assertEqual(check_invariants(town.store), [])

    def hiring(self, town):
        return Hiring(town.store, PlainDesk(town.store, town.config.work))

    def state(self, town, who):
        return town.one("SELECT state FROM worker WHERE npc_id = ?", who)[0]

    def vacancy(self, town, number=1):
        return town.one("SELECT state, holder_id FROM vacancy WHERE id = ?", number)


class Hired(Case):
    @both
    def test_from_notice_to_first_day(self):
        town = self.town()
        who = town.person(state=LOOKING)
        post = town.post(closes=5 * DAY)
        town.advance(2)  # looks after a day
        self.assertEqual(town.one("SELECT npc_id, state, source FROM application"),
                         (who, SENT, "public notice"))
        town.advance(4)  # closed on day 5, offered at once
        self.assertEqual(town.one("SELECT state, place, reply_by FROM application"),
                         (OFFERED, 1, 12 * DAY))
        town.advance(7)
        self.assertEqual(self.vacancy(town), (2, who))
        self.assertEqual(self.state(town, who), LOOKING)  # not working until the first day
        self.sound(town)
        town.advance(14)
        self.assertEqual(self.vacancy(town), (FILLED, who))
        self.assertEqual(town.one("SELECT post_id, started, ended FROM job"),
                         (post, 26 * DAY, None))
        self.assertEqual(town.one("SELECT ended, result FROM search"), (26 * DAY, 1))
        payload = json.loads(town.one("SELECT payload FROM event WHERE kind = 'hiring'")[0])
        self.assertEqual((payload["applied"], payload["other_qualified_applicants"]), (DAY, 0))
        self.assertTrue(payload["reasons"])
        self.assertEqual(town.rows("SELECT * FROM application"), [])  # summarized
        self.sound(town)

    @both
    def test_the_best_qualified_is_chosen_and_the_rest_are_refused_when_it_is_taken(self):
        town = self.town()
        plain, expert = town.person(state=LOOKING), town.person(state=LOOKING, skills=[EXPERT])
        town.post(closes=5 * DAY)
        town.advance(27)
        self.assertEqual(self.vacancy(town), (FILLED, expert))
        self.assertEqual(town.rows("SELECT npc_id, refused_at, ended_at, outcome FROM refusal"),
                         [(plain, 12 * DAY, 26 * DAY, SENT)])
        payload = json.loads(town.one("SELECT payload FROM event WHERE kind = 'hiring'")[0])
        self.assertEqual(payload["other_qualified_applicants"], 1)

    @both
    def test_moving_ends_the_old_job_on_the_first_day_of_the_new_one(self):
        town = self.town(stay_bonus=-1000)
        mover = town.person()
        old = town.post(COOK, holder=mover)
        new = town.post(closes=5 * DAY, workplace=2)
        with town.store.transaction():
            hiring = self.hiring(town)
            hiring.look(hiring.desk.person(mover))
        town.advance(27)
        self.assertEqual(town.rows("SELECT post_id, started, ended, why FROM job ORDER BY started"),
                         [(old, -YEAR // 2, 26 * DAY, 1), (new, 26 * DAY, None, None)])
        self.assertEqual(town.one("SELECT opened_at, state FROM vacancy WHERE post_id = ?", old),
                         (26 * DAY, OPEN))  # the post left behind opens in turn
        self.assertEqual([row[0] for row in town.rows(
            "SELECT kind FROM event WHERE kind IN ('left_job', 'hiring') ORDER BY id")],
            ["left_job", "hiring"])
        self.sound(town)

    @both
    def test_a_notice_nobody_answers_comes_back_at_its_fixed_mark(self):
        town = self.town()
        town.post(closes=5 * DAY)
        town.advance(34)
        self.assertEqual(town.rows("SELECT opening, opened_at, state FROM vacancy"),
                         [(1, -DAY, UNFILLED)])
        town.advance(2)
        self.assertEqual(town.rows("SELECT opening, opened_at, state FROM vacancy ORDER BY id"),
                         [(1, -DAY, UNFILLED), (2, 35 * DAY, OPEN)])


class Withdrawn(Case):
    def accepted(self, **work):
        """An expert has accepted; someone else also applied."""
        town = self.town(**work)
        other, expert = town.person(state=LOOKING), town.person(state=LOOKING, skills=[EXPERT])
        town.post(closes=5 * DAY)
        town.advance(13)
        self.assertEqual(self.vacancy(town), (2, expert))
        return town, expert, other

    @both
    def test_someone_thinks_again_and_the_next_gets_the_offer_the_day_after(self):
        """EMP-01, EMP-02, EMP-03."""
        town, expert, other = self.accepted()
        with town.store.transaction():
            hiring = self.hiring(town)
            person = hiring.desk.person(expert)
            hiring._withdraw(person, hiring.desk.vacancy(1), "thought again")
            hiring._later(hiring.now + 28 * DAY, 45, "seek", expert)
        self.assertEqual(self.vacancy(town), (1, None))  # the post is free again
        payload = json.loads(town.one("SELECT payload FROM event WHERE kind = 'job_withdrawal'")[0])
        self.assertEqual(payload["why"], "thought again")
        self.assertTrue(payload["reasons"])
        self.assertIsNotNone(town.one("SELECT refused_at FROM application WHERE npc_id = ?",
                                      other)[0])  # told only that they were not chosen
        town.advance(1)
        self.assertEqual(town.one("SELECT state, offered_at FROM application WHERE npc_id = ?",
                                  other), (OFFERED, 14 * DAY))
        self.sound(town)
        town.advance(7 + 14)
        self.assertEqual(self.vacancy(town), (FILLED, other))
        self.assertEqual(town.one("SELECT outcome FROM refusal WHERE npc_id = ?", expert),
                         (WITHDREW,))
        self.assertEqual(self.state(town, expert), LOOKING)
        self.sound(town)

    @both
    def test_a_second_offer_after_accepting_is_answered_before_the_first_job_starts(self):
        """EMP-21, EMP-07."""
        town, expert, _ = self.accepted()
        better = town.post(CLERK, grade=2, closes=9 * DAY, workplace=2)
        town.put("application", better, expert, town.store.sim_time, "public notice", "3:9", SENT,
                 None, None, None, None)
        town.store.conn.execute("UPDATE proficiency SET worked = ? WHERE npc_id = ?",
                                (9 * YEAR, expert))
        town.advance(9.5)  # offered on day 22, and the first job would start on day 26
        self.assertEqual(town.one("SELECT reply_by FROM application WHERE vacancy_id = ?", better),
                         (25 * DAY,))
        town.advance(40)
        self.assertEqual(town.rows("SELECT COUNT(*) FROM job WHERE npc_id = ? AND ended IS NULL",
                                   expert), [(1,)])
        self.sound(town)

    @both
    def test_a_closure_cancels_a_hiring_that_has_not_started(self):
        """EMP-04, EMP-22: a seeker goes on looking."""
        town, expert, other = self.accepted()
        town.announce_closure(1)
        self.assertEqual(self.vacancy(town)[0], CUT)
        self.assertEqual(self.state(town, expert), LOOKING)
        self.assertEqual(town.rows("SELECT outcome FROM refusal ORDER BY npc_id"),
                         [(SENT,), (LAPSED,)])
        self.sound(town)
        town.advance(120)
        self.assertEqual(town.rows("SELECT COUNT(*) FROM vacancy"), [(1,)])  # none opened again
        self.assertEqual(town.rows("SELECT * FROM job"), [])

    @both
    def test_someone_still_in_the_old_job_keeps_it_when_the_new_one_disappears(self):
        """EMP-05."""
        town = self.town(stay_bonus=-1000)
        mover = town.person()
        old = town.post(COOK, holder=mover, workplace=2)
        town.post(closes=5 * DAY)
        with town.store.transaction():
            hiring = self.hiring(town)
            hiring.look(hiring.desk.person(mover))
        town.advance(13)
        self.assertEqual(self.vacancy(town, 2), (2, mover))
        town.announce_closure(1)
        town.advance(30)
        self.assertEqual(town.rows("SELECT post_id, ended FROM job"), [(old, None)])
        self.assertEqual(self.state(town, mover), WORKING)
        self.sound(town)

    @both
    def test_a_death_passes_the_offer_or_the_post_on(self):
        for day, who_dies in ((6, "offered"), (13, "accepted")):
            town = self.town()
            other, expert = town.person(state=LOOKING), town.person(state=LOOKING, skills=[EXPERT])
            town.post(closes=5 * DAY)
            town.advance(day)
            lifecycle.record_death(town.store, command_key="d", npc_id=expert, reversible=False,
                                   config=town.config)
            town.advance(60)
            self.assertEqual(town.one("SELECT npc_id FROM job"), (other,), who_dies)

    @both
    def test_an_offer_can_be_declined(self):
        """EMP-10: a promotion offered to someone who would rather stay."""
        town = self.town(stay_bonus=-1000)
        who = town.person(skills=[(CLERK, 0, 9 * YEAR, 0)])
        old = town.post(holder=who)
        town.post(grade=2, closes=5 * DAY)
        with town.store.transaction():
            hiring = self.hiring(town)
            hiring.look(hiring.desk.person(who))
        town.advance(6)
        self.assertEqual(town.one("SELECT state FROM application"), (OFFERED,))
        from origin.bench.jobs import change_rules
        change_rules(town.store, **HAPPY)
        town.advance(7)
        self.assertEqual(town.one("SELECT outcome FROM refusal"), (DECLINED,))
        self.assertEqual(town.rows("SELECT post_id FROM job WHERE ended IS NULL"), [(old,)])
        self.sound(town)


class Dropped(Case):
    """Older applications for a lower grade in the same occupation, once a job begins."""
    SENIOR = (CLERK, 0, 9 * YEAR, 1)

    def begun(self, *others, notice=False, **work):
        """Someone who starts a senior post as a clerk on day 26, having applied for that and for
        `others` on day 0: (occupation, grade, the second its round closes)."""
        town = self.town(**(HAPPY | work))
        who = town.person(state=OUT, skills=[self.SENIOR, (COOK, 0, 9 * YEAR, 1)])
        rounds = [(CLERK, 2, 5 * DAY), *others]
        for occupation, grade, closes in rounds:
            post = town.post(occupation, grade=grade, closes=closes, workplace=2)
            self.apply(town, post, who)
        if notice:
            town.store.conn.execute("UPDATE post SET cut_at = ? WHERE id = 1", (90 * DAY,))
        return town, who

    def apply(self, town, post, who):
        town.put("application", post, who, 0, "public notice", "3:9", SENT, None, None, None, None)

    def states(self, town, who):
        return dict(town.rows("SELECT vacancy_id, state FROM application WHERE npc_id = ?", who))

    @both
    def test_only_a_lower_grade_in_the_same_occupation_is_dropped(self):
        town, who = self.begun((CLERK, 1, 45 * DAY), (CLERK, 0, 45 * DAY), (CLERK, 2, 45 * DAY),
                               (COOK, 0, 45 * DAY))
        town.advance(25)
        self.assertEqual(set(self.states(town, who).values()), {SENT, ACCEPTED})
        town.advance(2)
        self.assertEqual(self.vacancy(town), (FILLED, who))
        self.assertEqual(self.states(town, who), {2: CHANGED, 3: CHANGED, 4: SENT, 5: SENT})
        self.sound(town)
        before = town.store.tally["applicants"]
        town.advance(19)  # the rounds close: a round without them has no applicant
        self.assertEqual(town.store.tally["applicants"] - before, 2)
        self.assertEqual(town.rows("SELECT vacancy_id, refused_at, outcome FROM refusal"
                                   " WHERE vacancy_id IN (2, 3) ORDER BY 1"),
                         [(2, None, CHANGED), (3, None, CHANGED)])
        self.assertEqual(self.vacancy(town, 2)[0], UNFILLED)
        self.sound(town)

    @both
    def test_a_higher_grade_stays(self):
        town = self.town(**HAPPY)
        who = town.person(state=OUT, skills=[self.SENIOR])
        for grade, closes in ((1, 5), (2, 45), (0, 45)):
            self.apply(town, town.post(CLERK, grade=grade, closes=closes * DAY), who)
        town.advance(27)
        self.assertEqual(self.states(town, who), {2: SENT, 3: CHANGED})

    @both
    def test_a_round_being_decided_goes_on_without_them(self):
        town, who = self.begun((CLERK, 1, 20 * DAY))
        best = town.person(state=OUT, skills=[(CLERK, 60, 9 * YEAR, 1)])
        self.apply(town, 2, best)
        town.advance(25)
        self.assertEqual(town.rows("SELECT npc_id, place FROM application WHERE vacancy_id = 2"
                                   " ORDER BY 1"), [(who, 2), (best, 1)])
        town.advance(2)
        self.assertEqual(town.one("SELECT state, place FROM application WHERE npc_id = ?", who),
                         (CHANGED, None))
        town.advance(20)
        self.assertEqual(self.vacancy(town, 2), (FILLED, best))
        payload = json.loads(town.one("SELECT payload FROM event WHERE kind = 'hiring'"
                                      " ORDER BY id DESC LIMIT 1")[0])
        self.assertEqual(payload["other_qualified_applicants"], 0)
        self.sound(town)

    @both
    def test_an_offer_in_the_last_second_passes_to_the_next(self):
        town, who = self.begun((CLERK, 1, 26 * DAY - 1))
        next_best = town.person(state=OUT, skills=[(CLERK, 0, 5 * YEAR, 1)])
        self.apply(town, 2, next_best)
        town.advance(26)
        self.assertEqual(self.states(town, who), {2: CHANGED})
        town.advance(2)
        self.assertEqual(self.states(town, next_best), {2: OFFERED})
        town.advance(30)
        self.assertEqual(self.vacancy(town, 2), (FILLED, next_best))
        self.sound(town)

    @both
    def test_nothing_is_dropped_for_a_job_that_already_has_notice(self):
        town, who = self.begun((CLERK, 1, 45 * DAY), notice=True)
        town.advance(27)
        self.assertEqual(self.states(town, who), {2: SENT})

    @both
    def test_a_world_without_the_rule_keeps_every_application(self):
        config = rules(reference=self.reference, **(KEEN | HAPPY))
        del config.work["drop_lower_applications"]
        with mock.patch(f"{__name__}.rules", return_value=config):
            town, who = self.begun((CLERK, 1, 45 * DAY))
        town.advance(27)
        self.assertEqual(self.states(town, who), {2: SENT})


class Looking(Case):
    @both
    def test_four_are_weighed_however_many_are_known(self):
        """EMP-11, EMP-24. The number is a setting."""
        for weighed in (4, 8):
            town = self.town(vacancies_weighed=weighed)
            town.person(state=LOOKING)
            for _ in range(12):
                town.post(closes=20 * DAY)
            town.advance(2)
            self.assertEqual((town.store.tally["known"], town.store.tally["weighed"]),
                             (12, weighed))
            self.assertEqual(town.one("SELECT COUNT(*) FROM application"), (weighed,))

    @both
    def test_better_vacancies_take_the_place_of_weaker_ones_at_the_next_look(self):
        """EMP-12, EMP-13."""
        town = self.town()
        town.person(state=LOOKING, skills=[(CLERK, 60, 9 * YEAR, 0)], beliefs=(50, 0) * 5)
        for _ in range(4):
            town.post(COOK, closes=60 * DAY)
        town.advance(2)
        first = town.rows("SELECT * FROM application ORDER BY vacancy_id")
        self.assertEqual([row[0] for row in first], [1, 2, 3, 4])
        for _ in range(4):
            town.post(COOK, closes=60 * DAY)
        for _ in range(4):
            town.post(CLERK, grade=2, closes=60 * DAY)
        town.advance(28)
        after = town.rows("SELECT * FROM application ORDER BY vacancy_id")
        self.assertEqual(after[:4], first)  # what was already sent is unaffected
        self.assertEqual([row[0] for row in after[4:]], [9, 10, 11, 12])

    @both
    def test_only_vacancies_within_reach(self):
        """EMP-15: another settlement of the same region is within reach; another region is not."""
        town = self.town()
        who = town.person(state=LOOKING)
        beside = add_region(town.store, "Beside", town.near)
        town.store.conn.execute("INSERT INTO workplace VALUES (4, ?, 'Business', 'Employer 4',"
                                " NULL)", (beside,))
        town.post(workplace=3, closes=20 * DAY)
        town.post(workplace=4, closes=20 * DAY)
        town.advance(2)
        self.assertEqual(town.rows("SELECT vacancy_id, npc_id FROM application"), [(2, who)])

    @both
    def test_nobody_applies_without_the_qualification(self):
        """HIST-15. Training left early gives skill but not the qualification."""
        town = self.town()
        half = town.person(state=LOOKING, skills=[(NURSE, 12, 0, 0)])
        nurse = town.person(state=LOOKING, skills=[(NURSE, 32, 0, 1)])
        town.post(NURSE, closes=20 * DAY)
        town.post(NURSE, grade=1, closes=20 * DAY)
        town.advance(30)
        self.assertEqual(town.rows("SELECT DISTINCT npc_id FROM application"), [(nurse,)])
        self.assertNotEqual(half, nurse)

    def test_the_order_notices_are_kept_in_changes_nothing(self):
        """EMP-14, on the four themselves; whole worlds are compared elsewhere."""
        town = self.town()
        who = town.person(state=LOOKING, skills=[(CLERK, 30, 3 * YEAR, 0)])
        for number in range(30):
            town.post((CLERK, COOK)[number % 2], grade=0, closes=20 * DAY)
        chosen, mixed = set(), random.Random(5)
        for desk in [PlainDesk(town.store, town.config.work)] + [
                Desk(town.store, town.config.work) for _ in range(6)]:
            for kinds in desk.notices.values():
                for trades in kinds.values():
                    for kind, notices in trades.items():
                        shuffled = list(notices.items())
                        mixed.shuffle(shuffled)
                        trades[kind] = dict(shuffled)
            four, known = desk.best(desk.person(who), 4, 0)
            self.assertEqual(known, 30)
            chosen.add(frozenset(vacancy.id for vacancy in four))
        self.assertEqual(len(chosen), 1)

    @both
    def test_identity_changes_no_outcome(self):
        """EMP-20."""
        outcomes = []
        for sexes in ("fm", "mf"):
            town = self.town()
            for sex in sexes:
                town.person(state=LOOKING, sex=sex)
            for _ in range(3):
                town.post(closes=9 * DAY)
            town.advance(60)
            outcomes.append((town.rows("SELECT * FROM job"), town.rows("SELECT * FROM refusal")))
        self.assertEqual(*outcomes)
        self.assertTrue(outcomes[0][0])

    def test_ranking_never_reads_age_and_ties_are_settled_by_the_draw(self):
        winners = set()
        for seed in range(12):
            town = self.town(seed=seed)
            for age in (20, 60):
                town.person(state=LOOKING, age=age, skills=[(CLERK, 100, 9 * YEAR, 0)])
            desk = PlainDesk(town.store, town.config.work)
            desk.load([1, 2])
            for person in (desk.person(1), desk.person(2)):
                person.aptitude = bytes(36)
            self.assertEqual(*(job_rules.ranking(desk.person(n), CLERK, 0) for n in (1, 2)))
            town.post(closes=9 * DAY)
            town.advance(17)
            winners.add(town.one("SELECT holder_id FROM vacancy")[0])
        self.assertEqual(winners, {1, 2})


class Leaving(Case):
    def left(self, why, seek, **who):
        town = self.town(seek_at_once={"lost": seek, "left": seek, "education": seek})
        person = town.person(**who)
        post = town.post(holder=person)
        town.queue(10 * DAY, LEAVING, "job_end", person, {"why": why, "load": "test"})
        town.advance(11)
        self.sound(town)
        return town, person, post

    @both
    def test_who_looks_at_once_follows_the_approved_share(self):
        for why, code in (("lost", 2), ("left", 3)):
            for seek, state in ((1, LOOKING), (0, OUT)):
                town, person, post = self.left(why, seek)
                self.assertEqual(self.state(town, person), state)
                self.assertEqual(town.one("SELECT ended, why FROM job"), (10 * DAY, code))
                self.assertEqual(town.one("SELECT worked FROM proficiency"),
                                 (10 * DAY + YEAR // 2,))
                self.assertEqual(town.one("SELECT state, opened_at FROM vacancy"),
                                 (OPEN, 10 * DAY))
                # Whoever has just left does not apply for the same post.
                self.assertEqual(town.rows("SELECT * FROM application"), [])
        town, person, _ = self.left("retired", 1, age=61)
        self.assertEqual(self.state(town, person), RETIRED)
        self.assertEqual(town.rows("SELECT * FROM retirement"), [(person, 10 * DAY)])

    def test_departure_and_start_in_the_same_second_leave_one_commitment(self):
        """EMP-07: whoever has accepted a job is not made to leave as well."""
        for self.reference in (False, True):
            town = self.town(stay_bonus=-1000)
            mover = town.person()
            town.post(COOK, holder=mover)
            town.post(closes=5 * DAY, workplace=2)
            with town.store.transaction():
                hiring = self.hiring(town)
                hiring.look(hiring.desk.person(mover))
            town.queue(26 * DAY, LEAVING, "job_end", mover, {"why": "left"})
            town.advance(27)
            self.assertEqual(town.rows("SELECT ended, why FROM job ORDER BY started"),
                             [(26 * DAY, 1), (None, None)])
            self.sound(town)

    @both
    def test_the_household_is_touched_but_takes_no_part(self):
        """HIST-04: stored once, exposure private. A move touches nobody."""
        town = self.town(seek_at_once={"lost": 0, "left": 0, "education": 0})
        worker = town.person()
        home, = town.one("SELECT household_id FROM npc WHERE id = ?", worker)
        partner = town.person(household=home)
        town.person()
        town.post(holder=worker)
        town.queue(10 * DAY, LEAVING, "job_end", worker, {"why": "lost"})
        town.advance(11)
        event, = town.one("SELECT id FROM event WHERE kind = 'job_loss'")
        self.assertEqual(town.rows("SELECT * FROM exposure"), [(event, partner)])
        self.assertEqual(town.rows("SELECT npc_id FROM event_participant WHERE event_id = ?",
                                   event), [(worker,)])


class Refused(Case):
    def refused(self, occupation, *, skills=(), wants=(), rounds=1):
        """`rounds` refusals in one search, against an expert who takes every post."""
        town = self.town()
        who = town.person(state=LOOKING, skills=skills, aspirations=wants)
        for number in range(rounds):
            town.person(state=LOOKING, skills=[(occupation, 100, 9 * YEAR, 1)])
            town.post(occupation, closes=(5 + number) * DAY)
        town.advance(27 if rounds == 1 else 60)
        self.assertEqual(town.one("SELECT COUNT(*) FROM refusal WHERE npc_id = ?", who), (rounds,))
        self.sound(town)
        return town, [json.loads(row[0])["concerns"] for row in town.rows(
            "SELECT e.payload FROM event e JOIN event_participant p ON p.event_id = e.id"
            " WHERE e.kind = 'refusal' AND p.npc_id = ? ORDER BY e.id", who)]

    @both
    def test_only_at_the_limits_does_a_refusal_become_significant(self):
        """HIST-10."""
        one_year, two_years = 11, 17  # police officer, carpenter
        for occupation, expected in ((one_year, []), (two_years, [[0]])):
            _, found = self.refused(occupation, skills=[(occupation, 24, 0, 1)])
            self.assertEqual(found, expected)
        for importance, expected in ((69, []), (70, [[1]])):
            _, found = self.refused(CLERK, wants=[(aspirations.MASTER, CLERK, importance)])
            self.assertEqual(found, expected)

    @both
    def test_one_search_has_at_most_one_for_each_concern(self):
        _, found = self.refused(PHYSICIAN, skills=[(PHYSICIAN, 48, 0, 1)], rounds=3,
                                wants=[(aspirations.HEALTHCARE, 0, 90)])
        self.assertEqual(found, [[0, 1]])
