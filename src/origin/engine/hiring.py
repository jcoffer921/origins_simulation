"""From learning of a vacancy to being hired or refused (N-011, M2B employment).

A post falls empty and is advertised for 30 days. People who look see every open notice within
reach, weigh the best four and may apply. On the closing date applicants are ranked once and the
best gets an offer. One decision covers every offer someone holds. Work starts 14 days after
accepting, and the old job lasts until then. Only then is the round over and summarized.

Everything here runs on a desk (desk.py), fast or plain, with the same result.
"""
import json

from origin.engine import aspirations, beliefs, job_rules, scheduler
from origin.engine.clock import DAY
from origin.engine.desk import Application, Desk, PlainDesk, Vacancy
from origin.engine.job_rules import Person
from origin.engine.occupations import OCCUPATIONS
from origin.engine.results import Result, accepted, once, rejected
from origin.engine.rng import draw
from origin.store import work
from origin.store.db import Store
from origin.store.events import record_event
from origin.store.policy import effective_config
from origin.store.work import (
    ACCEPTED, CHOOSING, CUT, DECLINED, FILLED, GAVE_UP, HIRED, LAPSED, LEFT, LOOKING, LOST, MOVED,
    OFFERED, OPEN, OUT, RESERVED, RETIRED, SENT, STOPPED, UNFILLED, WITHDREW, WORKING)

# Order within one second: cuts, departures, new jobs, notices, closings and passed-on offers,
# answers. Timers (40) come after all of them, then people who look every 28 days.
CUTTING, LEAVING, STARTING, NOTICE, CLOSING, ANSWER, SEEKING = 11, 12, 13, 14, 15, 16, 45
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

    def _event(self, kind: str, npc_id: int, payload: dict, cause: int | None = None) -> int:
        return record_event(self.store, sim_time=self.now, kind=kind, payload=payload,
                            participants=[(npc_id, "subject")], cause_event_id=cause)

    def _later(self, when: int, priority: int, kind: str, subject_id: int) -> None:
        scheduler.schedule(self.store, due_time=when, priority=priority, kind=kind,
                           subject_id=subject_id)

    # Someone's own initiative

    def initiative(self, npc_id: int, occurrence: int, average: int) -> None:
        stands = self.desk.stands(npc_id)
        if stands is None or not job_rules.old_enough(stands[2], self.now):
            return
        self._count("considered")
        chance = job_rules.likely(self.rules, stands, average, self.now)
        roll = draw(self.seed, npc_id, "work", occurrence)
        if roll >= chance * job_rules.MOST:
            return  # not even the most driven person would act
        person = self.desk.person(npc_id)
        if person is None or roll >= min(0.95, chance * job_rules.circumstances(person)):
            return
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

    def _start_looking(self, person: Person) -> None:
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
        retired = self.store.conn.execute(
            "SELECT 1 FROM retirement WHERE npc_id = ? AND retired_at >= ?",
            (person.id, person.since)).fetchone()
        person.state = RETIRED if retired else OUT
        self.desk.save_person(person)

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
        if (post[4] is not None or post[6] is not None or post[9] is not None
                or self.desk.going_on(post_id)):
            return  # held, cut, at a closing workplace, or advertised already
        post[5] += 1
        self.desk.put("post", tuple(post[:7]))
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
        for application in vacancy.applications:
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
        self._count("applicants", len(vacancy.applications))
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
        post[4] = person.id
        self.desk.put("post", tuple(post[:7]))
        job = (person.id, self.now, post[1], post[0], post[2], post[3], None, None, None, None)
        person.job = [*job, vacancy.place]
        self.desk.put("job", job)
        person.state, person.since, person.accepted = WORKING, self.now, None
        person.forget()
        self.desk.save_person(person)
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

    def _leave(self, person: Person, why: int, note: str | None = None) -> int:
        """A job ends. The post opens at once, and those at home are touched by it."""
        job = person.job
        job[8], job[9] = self.now, why
        self.desk.put("job", tuple(job[:-1]))
        skill = person.skills.setdefault(job[4], [0, 0, 0])
        skill[1] += self.now - job[1]
        self.desk.put("proficiency", (person.id, job[4], *skill))
        person.job, person.last_post, person.since = None, job[3], self.now
        person.forget()
        payload = {"why": work.WHY[why]} | ({"load": note} if note else {})
        event = self._event(_EVENT[why], person.id, payload)
        if why != MOVED:
            for other in work.household_of(self.store.conn, person.id):
                self.desk.put("exposure", (event, other))
        post = self.desk.post(job[3])
        post[4] = None
        self.desk.put("post", tuple(post[:7]))
        self.open(post[0], event)
        return event

    def depart(self, npc_id: int, why: int, note: str | None) -> None:
        """Leave with no new job. In the first step only a prepared case or the benchmark
        asks for this: nobody chooses it yet. Looking at once follows the approved shares."""
        person = self.desk.person(npc_id)
        if person is None or person.job is None or person.accepted is not None:
            self._count("departures_skipped")
            return
        started = person.job[1]
        self._leave(person, why, note)
        self._count(f"departed_{work.WHY[why]}")
        if why == STOPPED:
            self.desk.put("retirement", (person.id, self.now))
            person.state = RETIRED
        else:
            person.state = OUT
            chance = self.rules["seek_at_once"][_SEARCH_AFTER[why]] * job_rules.by_age(
                (self.now - person.born) / job_rules.YEAR, self.rules["older"])
            if (job_rules.old_enough(person.born, self.now)
                    and draw(self.seed, person.id, "look at once", started) < chance):
                self._count("searches_at_once")
                return self._start_looking(person)
        self.desk.save_person(person)

    def enter(self, npc_id: int, told: dict) -> None:
        """School or training is over. Until step A only a prepared case or the benchmark says
        so. Looking at once follows the approved share, like leaving a job. Anyone younger
        than 16 waits for that birthday, and is not without work until then."""
        found = self.store.conn.execute(
            "SELECT birth_time FROM npc WHERE id = ? AND death_time IS NULL",
            (npc_id,)).fetchone()
        if self.desk.person(npc_id) or not found:
            return
        rows = [("education", (npc_id, *row)) for row in told.get("education", ())]
        if told.get("skill"):
            rows.append(("proficiency", (npc_id, *told["skill"])))
        if not job_rules.old_enough(found[0], self.now):
            for table, row in rows:
                self.store.conn.execute(work.PUT[table], row)
            return self._later(job_rules.first_working_time(found[0]), LEAVING, "work_entry",
                               npc_id)
        beliefs.form(self.store, npc_id)  # only a save older than the rule at 13 needs this
        self.desk.admit(npc_id, OUT, rows)
        self._count("entered")
        if draw(self.seed, npc_id, "look at once", self.now) < (
                self.rules["seek_at_once"]["education"]):
            self._count("searches_after_education")
            self._start_looking(self.desk.person(npc_id))

    # Posts that disappear

    def cut(self, post_id: int) -> None:
        """An empty post is given up. A hiring that has not started is cancelled today."""
        post = self.desk.post(post_id)
        post[6] = self.now
        self.desk.put("post", tuple(post[:7]))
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

def _desk(store: Store, config) -> Desk:
    if config.hiring_reference or not store.page:
        return PlainDesk(store, config.work)
    if store.desk is None:
        store.desk = Desk(store, config.work)
    return store.desk


def begin_page(store: Store, config, rows: list[tuple]) -> None:
    if config.work and not config.hiring_reference and rows:
        _desk(store, config).prepare(rows)


def on_initiative(store: Store, config, npc_id: int, occurrence: int, average: int) -> None:
    if not config.work:
        return
    if config.hiring_reference:
        with store.page.outside():
            Hiring(store, _desk(store, config)).initiative(npc_id, occurrence, average)
    elif (desk := _desk(store, config)).leads_nowhere(npc_id, occurrence):
        if store.tally is not None and npc_id in desk.standing:
            store.tally["considered"] += 1
    else:
        Hiring(store, desk).initiative(npc_id, occurrence, average)


KINDS = {
    "seek": lambda hiring, item: hiring.seek(item[2]),
    "vacancy_close": lambda hiring, item: hiring.close(item[2]),
    "offer_next": lambda hiring, item: hiring.pass_on(item[2]),
    "post_open": lambda hiring, item: hiring.open(item[2]),
    "reply": lambda hiring, item: hiring.reply(item[2]),
    "job_start": lambda hiring, item: hiring.start(item[2]),
    "job_end": lambda hiring, item: hiring.depart(
        item[2], *(lambda told: (work.WHY_CODE[told["why"]], told.get("load")))(
            json.loads(item[5]))),
    "work_entry": lambda hiring, item: hiring.enter(
        item[2], json.loads(item[5]) if item[5] else {}),
    "post_cut": lambda hiring, item: hiring.cut(item[2]),
}


def handle(store: Store, config, item: tuple) -> None:
    if config.hiring_reference:
        with store.page.outside():
            KINDS[item[4]](Hiring(store, _desk(store, config)), item)
    else:
        KINDS[item[4]](Hiring(store, _desk(store, config)), item)


# ---------------------------------------------------------------- commands

def announce_closure(store: Store, config, *, command_key: str, workplace_id: int,
                     closing_at: int) -> Result:
    """A workplace says it will close: no new vacancies, and those it has end today. What
    becomes of the people working there belongs to step A."""
    def action():
        row = store.conn.execute("SELECT closing_at FROM workplace WHERE id = ?",
                                 (workplace_id,)).fetchone()
        if row is None or row[0] is not None or closing_at <= store.sim_time:
            return rejected("only an open workplace can announce that it will close")
        store.conn.execute("UPDATE workplace SET closing_at = ? WHERE id = ?",
                           (closing_at, workplace_id))
        hiring = Hiring(store, PlainDesk(store, effective_config(store, config).work))
        for post_id, in store.conn.execute(
                "SELECT id FROM post WHERE workplace_id = ? AND holder_id IS NULL"
                " AND cut_at IS NULL ORDER BY id", (workplace_id,)).fetchall():
            hiring.cut(post_id)
        return accepted(record_event(
            store, sim_time=store.sim_time, kind="closure_announced",
            payload={"workplace": workplace_id, "closing_at": closing_at}))

    return once(store, command_key, action)
