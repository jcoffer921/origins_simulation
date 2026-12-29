"""From learning of a vacancy to being hired or refused (N-011, M2B employment).

A post falls empty and is advertised for 30 days. People who look see every open notice within
reach, weigh the best four and may apply. On the closing date applicants are ranked once and the
best gets an offer. One decision covers every offer someone holds. Work starts 14 days after
accepting, and the old job lasts until then. Only then is the round over and summarized.

Everything here runs on a desk (desk.py), fast or plain, with the same result.
"""
import json
import math

from origin.engine import aspirations, beliefs, calendar, education, job_rules, scheduler, workplaces
from origin.engine.changed import Changed
from origin.engine.clock import DAY
from origin.engine.desk import Application, Desk, PlainDesk, Vacancy
from origin.engine.job_rules import Person
from origin.engine.occupations import GRADES, OCCUPATIONS
from origin.engine.rng import draw
from origin.store import work
from origin.store.db import Store
from origin.store.events import record_event
from origin.store.work import (
    ACCEPTED, CHANGED, CHOOSING, CUT, DECLINED, DIED, DIED_LOOKING, FILLED, GAVE_UP, HIRED, LAPSED, LEFT, LOOKING, LOST,
    MOVED, OFFERED, OPEN, OUT, RESERVED, RETIRED, SENT, STOPPED, UNFILLED, WITHDREW, WORKING)

# Order within one second: workplaces (11), departures, new jobs, notices, closings and passed-on offers,
# answers. Timers (40) come after all of them, then people who look every 28 days.
LEAVING, STARTING, NOTICE, CLOSING, ANSWER, SEEKING = 12, 13, 14, 15, 16, 45
MARK = 30 * DAY  # a post is advertised again only at a fixed 30-day mark
_SOURCE = "public notice"  # household word of mouth adds nothing in M2, and is not recorded
_EVENT = {MOVED: "left_job", LEFT: "left_job", LOST: "job_loss", STOPPED: "retirement"}
_SEARCH_AFTER = {LOST: "lost", LEFT: "left"}


class Hiring:
    def __init__(self, store: Store, desk: Desk):
        self.store, self.desk, self.rules, self.seed = store, desk, desk.rules, store.seed
        self.now = store.sim_time

    def _count(self, name: str, number: int = 1) -> None:
        if self.store.tally is not None:
            self.store.tally[name] += number

    def _event(self, kind: str, npc_id: int | None, payload: dict, cause: int | None = None,
               staff=()) -> int:
        people = [] if npc_id is None else [(npc_id, "subject")]
        return record_event(self.store, sim_time=self.now, kind=kind, payload=payload,
                            participants=people + [(who, "staff") for who in staff],
                            cause_event_id=cause)

    def _later(self, when: int, priority: int, kind: str, subject_id: int,
               payload: dict | None = None) -> None:
        scheduler.schedule(self.store, due_time=when, priority=priority, kind=kind,
                           subject_id=subject_id, payload=payload)

    # Someone's own initiative

    def initiative(self, npc_id: int, occurrence: int, average: int) -> bool:
        """Whether work used this moment."""
        stands = self.desk.stands(npc_id)
        if stands is None or not job_rules.old_enough(stands[2], self.now):
            return False
        self._count("considered")
        roll = draw(self.seed, npc_id, "work", occurrence)
        turn = job_rules.may_act(self.rules, stands, average, self.now, roll)
        person = turn and self.desk.person(npc_id)
        if not person:
            return False  # not even the most driven person would act
        if turn == "leave":
            why = job_rules.leaving(person, self.now)
            if roll >= 1 - job_rules.leaves(self.rules, stands, average, self.now) * (
                    job_rules.tilt(why, self.rules["leave_usual"])):
                self.depart(npc_id, LEFT, reasons=job_rules.strongest(why))
                return True
            return False
        chance = job_rules.likely(self.rules, stands, average, self.now)
        if roll >= min(0.95, chance * job_rules.circumstances(person)):
            return False
        if person.accepted is not None:
            self.look(person)
            self._think_again(person, occurrence)
        elif person.state == WORKING:
            self.look(person)
        elif person.state == LOOKING:
            self._stop_looking(person)
        else:
            self._count("searches_on_initiative")
            self._start_looking(person)
        return True

    def _start_looking(self, person: Person) -> None:
        if person.state == RETIRED:  # once a year they may think of retiring again
            scheduler.cancel(self.store, "retire", person.id)
            self._next_birthday(person)
        person.state, person.searching = LOOKING, self.now
        self.desk.put("search", (person.id, self.now, None, None))
        self.desk.save_person(person)
        self._count("searches_started")
        self._later(self.now + self.rules["look_days"] * DAY, SEEKING, "seek", person.id)
        self.look(person)

    def _end_search(self, person: Person, result: int) -> None:
        if person.searching is not None:
            self.desk.put("search", (person.id, person.searching, self.now, result))
            self._count("search_seconds", self.now - person.searching)
            self._count("searches_ended")
            person.searching = None
            scheduler.cancel(self.store, "seek", person.id)

    def _stop_looking(self, person: Person) -> None:
        self._end_search(person, GAVE_UP)
        self._count("gave_up")
        person.state = RETIRED if self._retired(person) else OUT
        self.desk.save_person(person)

    def _retired(self, person: Person) -> bool:
        """Whether they have retired and had no job since."""
        return self.store.conn.execute(
            "SELECT 1 FROM retirement WHERE npc_id = ? AND retired_at >= ?",
            (person.id, person.since)).fetchone() is not None

    # Looking

    def seek(self, npc_id: int) -> None:
        """Someone looking for work looks again."""
        person = self.desk.person(npc_id)
        if person is None or person.state != LOOKING or person.accepted is not None:
            return
        self._later(self.now + self.rules["look_days"] * DAY, SEEKING, "seek", npc_id)
        self.look(person)

    def look(self, person: Person) -> None:
        """See every public notice within reach, weigh the best few and perhaps apply."""
        if not job_rules.old_enough(person.born, self.now):
            return  # only an older save has anyone so young among those looking
        four, known = self.desk.best(person, self.rules["vacancies_weighed"], self.now)
        who = "employed" if person.state == WORKING else "seeker"
        self._count(f"{who}_looks")
        self._count("known", known)
        self._count("weighed", len(four))
        if not four:
            return
        bar = job_rules.bar(self.seed, person, self.rules, self.now)
        for vacancy in four:
            if self.desk.worth(person, vacancy, self.now) + job_rules.feeling(self.seed, person.id, vacancy.key) < bar:
                continue
            self.desk.send(person, vacancy, Application((
                vacancy.id, person.id, self.now, _SOURCE, self._reasons(person, vacancy), SENT,
                None, None, None, None)))
            self._count(f"{who}_applications")
        if self.store.tally is not None:
            self.store.tally["most_open"] = max(self.store.tally["most_open"], sum(
                a.state in (SENT, OFFERED) for a in person.applied.values()))

    def _reasons(self, person: Person, vacancy: Vacancy) -> str:
        """Worked out only once someone acts, from the same parts as the score."""
        return job_rules.strongest(job_rules.parts(
            person, vacancy.occupation, vacancy.grade, vacancy.place != person.home, self.now))

    def _worth(self, person: Person, vacancy: Vacancy) -> int:
        return (self.desk.worth(person, vacancy, self.now)
            + job_rules.feeling(self.seed, person.id, vacancy.key)
            + int(draw(self.seed, person.id, "answer", vacancy.key) * 17) - 8)

    # The employer

    def open(self, post_id: int, cause: int | None = None) -> None:
        post = self.desk.post(post_id)
        if post[4] is not None or post[6] is not None or self.desk.going_on(post_id):
            return  # held, at its end, or advertised already
        post[5] += 1
        self.desk.save_post(post)
        vacancy = self.desk.new_vacancy(post, self.now, cause)
        self._count("opened")
        self._later(vacancy.closes, CLOSING, "vacancy_close", vacancy.id)

    def close(self, vacancy_id: int) -> None:
        """The deadline: rank everyone who applied, once."""
        vacancy = self.desk.vacancy(vacancy_id)
        if vacancy is None or vacancy.state != OPEN:
            return
        self.desk.load([a.npc_id for a in vacancy.applications])
        ranked = []
        sent = [a for a in vacancy.applications if a.state == SENT]
        for application in sent:
            person = self.desk.person(application.npc_id)
            if person and job_rules.meets(person, vacancy.occupation, vacancy.grade, self.now):
                points = job_rules.ranking(person, vacancy.occupation, self.now)
                ranked.append((-points, draw(self.seed, person.id, "rank", vacancy.key),
                               draw(self.seed, person.id, "rank again", vacancy.key),
                               person.id, application))
        ranked.sort(key=lambda row: row[:4])
        for place, row in enumerate(ranked, 1):
            row[4].place = place
        for application in vacancy.applications:
            self.desk.put("application", application.row())
        self._count("closed")
        self._count("applicants", len(sent))
        vacancy.state = CHOOSING
        self.desk.save(vacancy)
        self._offer_next(vacancy)

    def pass_on(self, vacancy_id: int) -> None:
        vacancy = self.desk.vacancy(vacancy_id)
        if vacancy and vacancy.state == CHOOSING and not any(
                a.state == OFFERED for a in vacancy.applications):
            self._offer_next(vacancy)

    def _offer_next(self, vacancy: Vacancy) -> None:
        for application in sorted((a for a in vacancy.applications
                                   if a.state == SENT and a.place), key=lambda a: a.place):
            person = self.desk.person(application.npc_id)
            if person is None or not job_rules.meets(
                    person, vacancy.occupation, vacancy.grade, self.now):
                application.state = LAPSED
                self.desk.put("application", application.row())
                continue
            reply_by = self.now + self.rules["reply_days"] * DAY
            if person.accepted is not None:  # answered before the accepted job starts
                starts = self.desk.vacancy(person.accepted).starts
                reply_by = min(reply_by, max(self.now + 1, starts - DAY))
            application.state, application.offered = OFFERED, self.now
            application.reply_by = reply_by
            self.desk.put("application", application.row())
            self._count("offers")
            self._later(reply_by, ANSWER, "reply", person.id)
            return
        self._unfilled(vacancy)

    def _unfilled(self, vacancy: Vacancy) -> None:
        vacancy.state, vacancy.ended = UNFILLED, self.now
        self._count("unfilled")
        self._summarize(vacancy)
        marks = (self.now - vacancy.closes) // MARK + 1
        self._later(vacancy.closes + marks * MARK, NOTICE, "post_open", vacancy.post)

    def _summarize(self, vacancy: Vacancy) -> None:
        """The round is over: applications become short dated rows."""
        self.desk.load([a.npc_id for a in vacancy.applications])
        for application in vacancy.applications:
            if application.npc_id != vacancy.holder or vacancy.state != FILLED:
                if application.state == SENT and application.refused is None:
                    self._refuse(application, vacancy)
                self.desk.put("refusal", (
                    application.npc_id, vacancy.id, application.applied, application.refused,
                    self.now, application.state))
            self.desk.forget(application)
        vacancy.applications = []
        self.desk.save(vacancy)

    # Refusals

    def _refuse(self, application: Application, vacancy: Vacancy) -> None:
        application.refused = self.now
        self.desk.put("application", application.row())
        self._count("refusals")
        person = self.desk.person(application.npc_id)
        if person is None:
            return
        concerns = self.concerns(person, vacancy)
        if not concerns:
            return
        search = person.searching if person.searching is not None else (
            person.job[1] if person.job else person.since)
        marked = self.desk.marked(person.id, search)
        fresh = [concern for concern in concerns if concern not in marked]
        if fresh:
            event = self._event("refusal", person.id, {"vacancy": vacancy.id, "concerns": fresh,
                                                       "reasons": application.reasons})
            self._count("significant_refusals")
            for concern in fresh:
                marked.add(concern)
                self.desk.put("refusal_mark", (person.id, search, concern, event))

    def concerns(self, person: Person, vacancy: Vacancy) -> list[int]:
        """Why this refusal matters: 0 for long preparation, or the aspirations it touches."""
        skill = person.skills.get(vacancy.occupation)
        long = OCCUPATIONS[vacancy.occupation].training >= self.rules["significant_training_years"]
        found = [0] if long and skill and skill[2] else []
        return found + [
            number for number, entry, target, importance, _ in person.aspirations
            if importance >= self.rules["significant_importance"]
            and aspirations.step(entry, target, vacancy.occupation, vacancy.grade) > 0]

    # The answer

    def reply(self, npc_id: int) -> None:
        """One decision covers every offer held, and a job already accepted."""
        person = self.desk.person(npc_id)
        if person is None:
            return self._gone(npc_id)
        held = [(self.desk.vacancy(a.vacancy), a) for a in person.applied.values()
                if a.state == OFFERED]
        if not held or min(a.reply_by for _, a in held) > self.now:
            return
        held.sort(key=lambda row: row[0].id)
        options = [(self._worth(person, vacancy), -vacancy.id, vacancy, application)
                   for vacancy, application in held]
        stay = job_rules.bar(self.seed, person, self.rules, self.now) - self.rules["offer_ease"]
        current = None
        if person.accepted is not None:
            current = self.desk.vacancy(person.accepted)
            stay = max(stay, self._worth(person, current))
        best = max(options, key=lambda row: row[:2])
        chosen = best if (best[0] >= stay
                          and job_rules.old_enough(person.born, self.now)) else None
        for option in options:
            if option is not chosen:
                self._count("declined")
                self._end_offer(option[2], option[3], DECLINED)
        if chosen:
            if current:
                self._withdraw(person, current, "another offer")
            self._accept(person, chosen[2], chosen[3])

    def _gone(self, npc_id: int) -> None:
        """Whoever held these offers can no longer answer."""
        for application in sorted(self.desk._applications(npc_id).values(),
                                  key=lambda application: application.vacancy):
            if application.state == OFFERED:
                self._end_offer(self.desk.vacancy(application.vacancy), application, LAPSED)

    def _end_offer(self, vacancy: Vacancy, application: Application, how: int) -> None:
        application.state = how
        self.desk.put("application", application.row())
        self._later(self.now + DAY, CLOSING, "offer_next", vacancy.id)

    def _accept(self, person: Person, vacancy: Vacancy, application: Application) -> None:
        application.state = ACCEPTED
        self.desk.put("application", application.row())
        vacancy.state, vacancy.holder = RESERVED, person.id
        vacancy.starts = self.now + self.rules["start_days"] * DAY
        self.desk.save(vacancy)
        person.accepted = vacancy.id
        self.desk.save_person(person)
        self._count("accepted")
        scheduler.cancel(self.store, "seek", person.id)
        self._later(vacancy.starts, STARTING, "job_start", vacancy.id)
        self.desk.load([a.npc_id for a in vacancy.applications])
        for other in vacancy.applications:  # told no more than that they were not chosen
            if other.state == SENT and other.refused is None:
                self._refuse(other, vacancy)

    def _think_again(self, person: Person, occurrence: int) -> None:
        """Their own initiative, between accepting and starting."""
        vacancy = self.desk.vacancy(person.accepted)
        if vacancy.starts - self.now <= DAY:
            return
        doubt = int(draw(self.seed, person.id, "doubt", occurrence) * 41) - 20
        if self._worth(person, vacancy) + doubt < job_rules.bar(
                self.seed, person, self.rules, self.now):
            self._withdraw(person, vacancy, "thought again")
            if person.state == LOOKING:
                self._later(self.now + self.rules["look_days"] * DAY, SEEKING, "seek", person.id)

    def _withdraw(self, person: Person, vacancy: Vacancy, why: str) -> None:
        reasons = self._reasons(person, vacancy)
        self._event("job_withdrawal", person.id,
                    {"vacancy": vacancy.id, "why": why, "reasons": reasons})
        self._count("withdrawn")
        person.accepted = None
        self.desk.save_person(person)
        self._release(vacancy, person.applied[vacancy.id], WITHDREW)

    def _release(self, vacancy: Vacancy, application: Application, how: int) -> None:
        vacancy.state, vacancy.holder, vacancy.starts = CHOOSING, None, None
        self.desk.save(vacancy)
        self._end_offer(vacancy, application, how)

    # Starting and leaving

    def start(self, vacancy_id: int) -> None:
        vacancy = self.desk.vacancy(vacancy_id)
        if vacancy is None or vacancy.state != RESERVED or vacancy.starts != self.now:
            return
        person = self.desk.person(vacancy.holder)
        if person is None:
            mine = next(a for a in vacancy.applications if a.npc_id == vacancy.holder)
            return self._release(vacancy, mine, LAPSED)
        if not job_rules.old_enough(person.born, self.now):  # accepted in an older save
            person.accepted = None
            self.desk.save_person(person)
            if person.state == LOOKING:
                self._later(self.now + self.rules["look_days"] * DAY, SEEKING, "seek", person.id)
            return self._release(vacancy, person.applied[vacancy.id], LAPSED)
        who = "employed" if person.job else "seeker"
        left = person.job
        if left:
            self._leave(person, MOVED)
        self._end_search(person, HIRED)
        post = self.desk.post(vacancy.post)
        post[4], post[7] = person.id, self.now
        self.desk.save_post(post)
        job = (person.id, self.now, post[1], post[0], post[2], post[3], None, None, None, None)
        person.job = [*job, vacancy.place]
        self.desk.put("job", job)
        person.state, person.since, person.accepted = WORKING, self.now, None
        person.forget()
        self.desk.save_person(person)
        self._next_offer(person)
        if post[6] is None:
            self._drop_lower(person)
        mine = person.applied[vacancy.id]
        rivals = sum(a.place is not None for a in vacancy.applications) - 1
        self._event("hiring", person.id, {"vacancy": vacancy.id, "reasons": mine.reasons,
                                          "applied": mine.applied, "source": mine.source,
                                          "other_qualified_applicants": rivals})
        self._count(f"hired_{who}")
        if left and left[2] != post[1]:
            self._count("changed_employer")
        vacancy.state, vacancy.ended = FILLED, self.now
        self._summarize(vacancy)

    def _drop_lower(self, person: Person) -> None:
        """Whoever starts a job gives up older applications for a lower grade in the same
        occupation (CONFIRMED, 2026-12-28). Not in a world made before this rule, nor for a job
        that already has notice of ending. They count as no applicant of that round any more."""
        if not self.rules.get("drop_lower_applications"):
            return
        for number, application in sorted(person.applied.items()):
            vacancy = self.desk.vacancy(number)
            if (application.state not in (SENT, OFFERED) or vacancy.occupation != person.job[4]
                    or vacancy.grade >= person.job[5]):
                continue
            application.place = None
            if application.state == OFFERED:
                self._end_offer(vacancy, application, CHANGED)  # and the next is asked
            else:
                application.state = CHANGED
                self.desk.put("application", application.row())
            self._count("dropped")

    # Rising in the same post, from the initial grade to the experienced

    def _next_offer(self, person: Person) -> None:
        if job_rules.held_grade(person.job) == 0:
            skill = person.skills.get(person.job[4])
            worked = (skill[1] if skill else 0) + self.now - person.job[1]
            self._later(job_rules.next_offer(worked, self.now), scheduler.CIRCUMSTANCE,
                        "promotion", person.id)

    def promotion(self, npc_id: int) -> None:
        """Another whole year in the occupation. The employer may offer the experienced grade, and
        the person may decline. Nobody is offered one in a post that is ending or on the way to
        another job."""
        person = self.desk.person(npc_id)
        if person is None or person.job is None or job_rules.held_grade(person.job):
            return
        job, answer = person.job, None
        if self.desk.post(job[3])[6] is None and person.accepted is None:
            answer = job_rules.promotion(
                self.seed, self.rules, npc_id, job[4], job_rules.years(person, job[4], self.now),
                person.means, person.beliefs, person.aspirations)
        if answer and answer[0]:
            job[6] = self.now
            self.desk.put("job", tuple(job[:-1]))
            person.forget()
            self._event("grade", npc_id, {"grade": GRADES[1], "reasons": answer[1]})
            return self._count("promoted")
        if answer:
            self._event("promotion_declined", npc_id, {
                "reasons": answer[1], "years": job_rules.years(person, job[4], self.now)})
            self._count("promotions_declined")
        self._next_offer(person)

    def _touched(self, event: int, npc_id: int) -> None:
        for other in work.household_of(self.store.conn, npc_id):
            self.desk.put("exposure", (event, other))

    def _leave(self, person: Person, why: int, note: str | None = None,
               reasons: str | None = None) -> int:
        """A job ends. Those at home are touched by it, and the post opens at once, unless it is
        at its end too. A lost job names the cut or the closure behind it."""
        post = self._end_job(person, why)
        payload = ({"why": work.WHY[why]} | ({"load": note} if note else {})
                   | ({} if reasons is None else {"reasons": reasons}))
        event = self._event(_EVENT[why], person.id, payload, post[9] if why == LOST else None)
        if why != MOVED:
            self._touched(event, person.id)
        self._vacate(post, event)
        return event

    def _end_job(self, person: Person, why: int) -> list:
        """The job and what was learned in it. Returns the post, which still names them."""
        job, post = person.job, self.desk.post(person.job[3])
        if job_rules.held_grade(job) == 0:
            scheduler.cancel(self.store, "promotion", person.id)
        # Only a death can come in the first second of a job, and the save has none so short.
        job[8], job[9] = max(self.now, job[1] + 1), why
        self.desk.put("job", tuple(job[:-1]))
        skill = person.skills.setdefault(job[4], [0, 0, 0])
        skill[1] += self.now - job[1]
        self.desk.put("proficiency", (person.id, job[4], *skill))
        person.job, person.last_post, person.since = None, job[3], self.now
        person.forget()
        return post

    def _vacate(self, post: list, event: int) -> None:
        post[4], post[7] = None, self.now
        self.desk.save_post(post)
        self.open(post[0], event)

    def died(self, person: Person, event: int) -> tuple[list[int], list[int]]:
        """Everything about work ends at once, and their post is advertised (N-016). The death says
        it all: no page and no event tells of a job left or lost. Always on a plain desk, by the
        command that records the death. Returns the vacancies and posts it changed."""
        vacancies, posts = [], []
        for number, application in sorted(person.applied.items()):
            if application.state not in (SENT, OFFERED, ACCEPTED):
                continue
            vacancy, state = self.desk.vacancy(number), application.state
            application.place = None  # they count as no applicant of that round any more
            vacancies.append(number)
            if state == ACCEPTED:
                self._release(vacancy, application, LAPSED)
            elif state == OFFERED:
                self._end_offer(vacancy, application, LAPSED)
            else:
                application.state = LAPSED
                self.desk.put("application", application.row())
        self._end_search(person, DIED_LOOKING)
        person.accepted = None
        if person.state != RETIRED:
            person.state = OUT
        if person.job:
            post = self._end_job(person, DIED)
            self._vacate(post, event)
            posts.append(post[0])
            if vacancy := self.desk.going_on(post[0]):
                vacancies.append(vacancy.id)
        self.desk.save_person(person)
        return vacancies, posts

    def depart(self, npc_id: int, why: int, note: str | None = None, post: int | None = None,
               reasons: str | None = None) -> None:
        """Leave with no new job. Looking at once follows the approved shares. `post` is one that
        ends today: whoever has left it meanwhile loses nothing."""
        person = self.desk.person(npc_id)
        if (person is None or person.job is None or (
                person.accepted is not None if post is None else person.job[3] != post) or (
                why == STOPPED and not self._may_retire(person))):
            self._count("departures_skipped")
            return
        started = person.job[1]
        self._leave(person, why, note, reasons)
        self._count(f"departed_{work.WHY[why]}")
        if why == STOPPED:
            self.desk.put("retirement", (person.id, self.now))
            person.state = RETIRED
        else:
            if person.accepted is not None:  # between two jobs, with the next one arranged
                person.state, person.searching = LOOKING, self.now
                self.desk.put("search", (person.id, self.now, None, None))
                self._count("searches_started")
                return self.desk.save_person(person)
            person.state = OUT
            if why == LOST and self._may_retire(person) and self._retires(
                    person, f"retire on losing a job {self.now}"):
                return
            chance = self.rules["seek_at_once"][_SEARCH_AFTER[why]] * job_rules.by_age(
                (self.now - person.born) / job_rules.YEAR, self.rules["older"])
            if (job_rules.old_enough(person.born, self.now)
                    and draw(self.seed, person.id, "look at once", started) < chance):
                self._count("searches_at_once")
                return self._start_looking(person)
        self.desk.save_person(person)

    # Retiring: from 60, always a choice

    def _may_retire(self, person: Person) -> bool:
        return job_rules.old_enough(person.born, self.now, job_rules.RETIRES_FROM)

    def _next_birthday(self, person: Person) -> None:
        self._later(job_rules.next_thought_of_retiring(person.born, self.now),
                    scheduler.CIRCUMSTANCE, "retire", person.id)

    def birthday(self, npc_id: int) -> None:
        """From 60, each birthday is a moment to think of retiring, until they have."""
        person = self.desk.person(npc_id)
        if person is None or person.state == RETIRED or not self._may_retire(person):
            return
        # Jobs start at midnight and so may a birthday: nobody gives one up in its first second.
        if person.accepted is None and person.since != self.now and self._retires(
                person, f"retire at {calendar.age(person.born, self.now)}"):
            return
        self._next_birthday(person)

    def _retires(self, person: Person, purpose: str) -> bool:
        """Whether they choose to, and if so, everything that follows. Someone who had retired
        and only looked for work again just stops looking."""
        self._count("thought_of_retiring")
        why = job_rules.retiring(person, self.now)
        a_year = job_rules.by_age((self.now - person.born) / job_rules.YEAR, self.rules["retire"])
        chance = -math.expm1(-a_year * job_rules.tilt(why, self.rules["retire_usual"]))
        if draw(self.seed, person.id, purpose, 0) >= chance:
            return False
        reasons = job_rules.strongest(why)
        if person.state == WORKING:
            self.depart(person.id, STOPPED, reasons=reasons)
            return True
        if person.state == LOOKING:
            self._stop_looking(person)
        if person.state != RETIRED:
            event = self._event("retirement", person.id,
                                {"why": work.WHY[STOPPED], "reasons": reasons})
            self._touched(event, person.id)
            self._count("retired_out_of_work")
            self.desk.put("retirement", (person.id, self.now))
            person.state = RETIRED
        self.desk.save_person(person)
        return True

    def study(self, kind: str, subject: int) -> None:
        """School and training, whose rules are in education.py."""
        found = education.step(self.store.conn, self.seed, self.rules, self.now, kind, subject)
        for name, npc_id, payload in found.events:
            self._event(name, npc_id, json.loads(payload))
        for when, priority, following, npc_id in found.later:
            self._later(when, priority, following, npc_id)
        for npc_id in found.entering:
            self.enter(npc_id)

    def enter(self, npc_id: int) -> None:
        """School or training is over. Looking at once follows the approved share, like leaving
        a job. Anyone younger than 16 waits for that birthday, and is not without work until
        then."""
        found = self.store.conn.execute(
            "SELECT birth_time FROM npc WHERE id = ? AND death_time IS NULL",
            (npc_id,)).fetchone()
        if self.desk.person(npc_id) or not found:
            return
        if not job_rules.old_enough(found[0], self.now):
            return self._later(job_rules.first_working_time(found[0]), LEAVING, "work_entry",
                               npc_id)
        beliefs.form(self.store, npc_id)  # only a save older than the rule at 13 needs this
        self.desk.admit(npc_id, OUT)
        self._count("entered")
        if draw(self.seed, npc_id, "look at once", self.now) < (
                self.rules["seek_at_once"]["education"]):
            self._count("searches_after_education")
            self._start_looking(self.desk.person(npc_id))

    # Workplaces, whose rules are in workplaces.py

    def workplace(self, kind: str, place: int) -> None:
        self.desk.settle(place)
        found = workplaces.step(self.store.conn, self.seed, self.rules, self.now,
                                self.desk.served(), kind, place)
        events = [self._event(name, npc_id, json.loads(payload), staff=staff)
                  for name, npc_id, payload, staff in found.events]
        for post_id, why, event in found.cut:
            self.cut(post_id, why, None if event is None else events[event])
        for post_id, holder, ends, why, event in found.notices:
            post = self.desk.post(post_id)
            post[6], post[8], post[9] = ends, why, events[event]
            self.desk.save_post(post)
            self._count("notices_given")
            self._later(ends, LEAVING, "job_end", holder, {"post": post_id, "why": work.WHY[LOST]})
        for post_id in found.opened:
            self._count("posts_opened")
            self.open(post_id)
        for when, priority, following, subject in found.later:
            self._later(when, priority, following, subject)

    def cut(self, post_id: int, why: int, event: int | None) -> None:
        """An empty post ends. A hiring that has not started is cancelled today."""
        self._count("empty_posts_cut")
        post = self.desk.post(post_id)
        post[6], post[8], post[9] = self.now, why, event
        self.desk.save_post(post)
        vacancy = self.desk.going_on(post_id)
        if vacancy is None:
            return
        for application in vacancy.applications:
            if application.state in (OFFERED, ACCEPTED):
                if application.state == ACCEPTED and vacancy.holder == application.npc_id:
                    person = self.desk.person(application.npc_id)
                    if person:
                        person.accepted = None
                        self.desk.save_person(person)
                        self._event("hiring_cancelled", person.id, {"vacancy": vacancy.id})
                        if person.state == LOOKING:
                            self._later(self.now + self.rules["look_days"] * DAY, SEEKING,
                                        "seek", person.id)
                application.state = LAPSED
        vacancy.state, vacancy.ended, vacancy.holder, vacancy.starts = CUT, self.now, None, None
        self._summarize(vacancy)


# ---------------------------------------------------------------- the scheduler's side

class WorkingLife:
    """Somebody's, read just before they die, while they still count as living."""

    def __init__(self, store: Store, rules: dict, npc_id: int):
        self.store, self.npc_id = store, npc_id
        self.desk = PlainDesk(store, rules)
        self.person = self.desk.person(npc_id)

    def end(self, event: int) -> tuple[list[int], list[int]]:
        """What the death changed: (vacancies, posts)."""
        self.store.conn.execute("DELETE FROM applicant WHERE npc_id = ?", (self.npc_id,))
        return Hiring(self.store, self.desk).died(self.person, event) if self.person else ([], [])


def _desk(store: Store, config) -> Desk:
    if config.hiring_reference or not store.page:
        return PlainDesk(store, config.work)
    if store.desk is None:
        store.desk = Desk(store, config.work)
    return store.desk


def begin_page(store: Store, config, rows: list[tuple]) -> None:
    if config.work and not config.hiring_reference and rows:
        _desk(store, config).prepare(rows)


def on_initiative(store: Store, config, npc_id: int, occurrence: int, average: int) -> bool:
    """Whether work used this moment. If not, it is free for something else."""
    if not config.work:
        return False
    if config.hiring_reference:
        with store.page.outside():
            return Hiring(store, _desk(store, config)).initiative(npc_id, occurrence, average)
    elif (desk := _desk(store, config)).leads_nowhere(
            npc_id, occurrence, average, store.sim_time):
        if store.tally is not None and npc_id in desk.standing:
            store.tally["considered"] += 1
        return False
    return Hiring(store, desk).initiative(npc_id, occurrence, average)


def on_sixtieth_birthday(store: Store, config, npc_id: int) -> None:
    handle(store, config, (store.sim_time, scheduler.CIRCUMSTANCE, npc_id, 0, "retire", None))


def told(payload: str) -> tuple[int, str | None, int | None]:
    """What a dated end of a job says: (why, the label of a test's load, the post that ends)."""
    found = json.loads(payload)
    return work.WHY_CODE[found["why"]], found.get("load"), found.get("post")


KINDS = {
    "seek": lambda hiring, item: hiring.seek(item[2]),
    "vacancy_close": lambda hiring, item: hiring.close(item[2]),
    "offer_next": lambda hiring, item: hiring.pass_on(item[2]),
    "post_open": lambda hiring, item: hiring.open(item[2]),
    "reply": lambda hiring, item: hiring.reply(item[2]),
    "job_start": lambda hiring, item: hiring.start(item[2]),
    "job_end": lambda hiring, item: hiring.depart(item[2], *told(item[5])),
    "work_entry": lambda hiring, item: hiring.enter(item[2]),
    "retire": lambda hiring, item: hiring.birthday(item[2]),
    "promotion": lambda hiring, item: hiring.promotion(item[2]),
} | {kind: lambda hiring, item: hiring.study(item[4], item[2]) for kind in education.KINDS
     } | {kind: lambda hiring, item: hiring.workplace(item[4], item[2]) for kind in workplaces.KINDS}


def handle(store: Store, config, item: tuple) -> None:
    if config.hiring_reference:
        with store.page.outside():
            KINDS[item[4]](Hiring(store, _desk(store, config)), item)
    else:
        KINDS[item[4]](Hiring(store, _desk(store, config)), item)
