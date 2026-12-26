"""Working lives before 2026: school, training, jobs, searches and retirement.

Every life is drawn from the person's own key, with the rates the simulation also uses
(config "work"). Days count from 2026-01-01, so all of them are below zero. A job's end is
the first day without it. What is not known is left out, never invented: a gap has no reason,
and an older search may simply not be recorded.
"""
import dataclasses
import datetime
import functools
import math

from origin.engine.calendar import EPOCH
from origin.engine.clock import DAY
from origin.engine.job_rules import by_age, first_working_time
from origin.engine.occupations import ENTRY, GRADE_YEARS, OCCUPATIONS, TRAINED
from origin.engine.rng import stream

YEAR = 365.25
_ENDS = ((10, 0.25), (11, 0.40), (12, 1.0))  # years of school, cumulative
_NEVER = 10**9


def _weekday(year: int, month: int, day: int, step: int) -> int:
    date = datetime.date(year, month, day)
    while date.weekday() > 4:
        date += datetime.timedelta(days=step)
    return (date - EPOCH).days


@functools.cache
def first_day(year: int) -> int:
    """The shared first day of the school year that begins in `year`."""
    return _weekday(year, 9, 1, 1)


@functools.cache
def last_day(year: int) -> int:
    """The shared last day of the school year that ends in `year`."""
    return _weekday(year, 6, 30, -1)


def _year(day: int) -> int:
    return (EPOCH + datetime.timedelta(days=day)).year


@dataclasses.dataclass(slots=True)
class Job:
    workplace: int
    occupation: int
    start: int
    end: int | None = None
    why: str = ""  # moved, lost, left or retired
    grade: int = 0  # the grade they were hired at
    experienced: int | None = None  # the days they rose
    senior: int | None = None

    def grades(self) -> list[tuple[int, int]]:
        """(grade, day) from the first to the last held."""
        return [(self.grade, self.start)] + [
            (grade, day) for grade, day in ((1, self.experienced), (2, self.senior))
            if day is not None]


@dataclasses.dataclass
class Life:
    born: int
    school_start: int | None = None
    school_end: int | None = None
    training: tuple | None = None  # occupation, start, end or None, completed
    jobs: list[Job] = dataclasses.field(default_factory=list)
    searches: list[tuple] = dataclasses.field(default_factory=list)  # start, end, result
    retired: list[int] = dataclasses.field(default_factory=list)
    state: str = "young"  # young, training, working, looking, out or retired
    since: int = 0  # out of work or education since, or in this job since


class Places:
    """Where each kind of work is found, and which settlements people can travel to."""

    def __init__(self, reach: dict[int, list[tuple[int, float]]],
                 by_trade: dict[tuple[int, int], list[int]]):
        self.reach, self.by_trade = reach, by_trade  # home -> [(settlement, size)]
        self._found: dict[tuple[int, int], list] = {}

    def settlements(self, home: int, occupation: int) -> list[tuple[int, float]]:
        key = home, occupation
        if key not in self._found:
            self._found[key] = [(place, size) for place, size in self.reach[home]
                                if self.by_trade.get((place, occupation))]
        return self._found[key]

    def pick(self, home: int, occupation: int, stay: float, where: float, which: float) -> int:
        """Four jobs in five are at home, if that work is found there."""
        places = self.settlements(home, occupation)
        if stay < 0.8 and any(place == home for place, _ in places):
            place = home
        else:
            place = _weighted(places, where)
        found = self.by_trade[place, occupation]
        return found[int(which * len(found))]


def _weighted(rows, roll: float):
    """rows of (value, weight)."""
    left = roll * sum(weight for _, weight in rows)
    for value, weight in rows:
        left -= weight
        if left < 0:
            return value
    return rows[-1][0]


def live(seed: int, number: int, born: int, home: int, places: Places, rates: dict) -> Life:
    """One life up to 2026-01-01, for someone born on day `born`."""
    roll, life = stream(seed, number, "life"), Life(born)
    ready = _educate(life, roll, home, places, rates, 0)
    if ready:
        day, skill = ready
        # Below 16 nobody is without work. School closes in June and whoever is still 15 then
        # turns 16 by the end of August, so nobody is waiting on the first of January.
        _work(life, roll, max(day, first_working_day(born)), skill, home, places, rates)
    return life


def first_working_day(born: int) -> int:
    return first_working_time(born * DAY) // DAY


def education(seed: int, number: int, born: int, home: int, places: Places,
              rates: dict) -> tuple[Life, int, int | None]:
    """The same person's school and training to its end, whenever that is: (the life, the day
    school or training is over, what they are qualified for). Only the benchmark looks ahead."""
    roll, life = stream(seed, number, "life"), Life(born)
    return life, *_educate(life, roll, home, places, rates, _NEVER)


def _educate(life: Life, roll, home: int, places: Places, rates: dict,
             until: int) -> tuple[int, int | None] | None:
    """School and training as far as day `until`. None if they are still in it by then."""
    born = life.born
    birth = EPOCH + datetime.timedelta(days=born)
    began = birth.year + (6 if (birth.month, birth.day) <= (8, 31) else 7)
    if first_day(began) >= until:
        return None
    life.school_start = first_day(began)
    chosen = roll()
    leaves = began + next(years for years, share in _ENDS if chosen < share)
    if last_day(leaves) >= until:
        return None
    life.school_end = day = last_day(leaves)
    skill = None
    if roll() < rates["trained"]:
        begins = leaves + (roll() >= rates["train_at_once"])
        choices = [(o, OCCUPATIONS[o].weight) for o in TRAINED
                   if begins >= OCCUPATIONS[o].earliest and places.settlements(home, o)]
        skill = _weighted(choices, roll())
        start, length = first_day(begins), OCCUPATIONS[skill].training
        finishes, part = roll() < rates["training_finished"], roll()
        end = (last_day(begins + length) if finishes
               else start + int((0.2 + 0.7 * part) * (last_day(begins + length) - start)))
        if start >= until:  # they mean to, but nothing has happened yet
            skill = None
        else:
            life.training = (skill, start, end if end < until else None,
                             finishes and end < until)
            if end >= until:
                life.state, life.since = "training", start
                return None
            day = end
            if not finishes:
                skill = None
    return day, skill


def taught(life: Life) -> int:
    """Skill from training that has ended, whether or not it was completed."""
    occupation, start, end, completed = life.training
    years = OCCUPATIONS[occupation].training
    if completed:
        return 20 + 4 * years
    return round(20 * min(1, (end - start) / (years * YEAR)))


def _work(life: Life, roll, day: int, skill, home: int, places: Places, rates: dict) -> None:
    never = roll() < rates["never_looks"]
    born, state, since = life.born, "out", day
    looked_from = day
    if not never and roll() < rates["seek_at_once"]["education"]:
        state = "looking"

    def hire(when: int) -> None:
        """The next job. Most people stay in the kind of work they know."""
        last = life.jobs[-1] if life.jobs else None
        if skill and (roll() < 0.85 or last is None):
            work = skill
        elif last and roll() < 0.6:
            work = last.occupation
        else:
            entry = [o for o in ENTRY if places.settlements(home, o)]
            work = entry[int(roll() * len(entry))]
        workplace = places.pick(home, work, roll(), roll(), roll())
        for _ in range(5):  # another employer, where there is one
            if not last or workplace != last.workplace:
                break
            workplace = places.pick(home, work, roll(), roll(), roll())
        # Years already spent in this work count towards the next grade.
        same = [j for j in life.jobs if j.occupation == work]
        before = sum(j.end - j.start for j in same) / YEAR
        job = Job(workplace, work, when)
        ready = GRADE_YEARS[1] + 4 * roll() - before
        if any(j.senior is not None or j.grade == 2 for j in same) and roll() < 0.6:
            job.grade = 2
        else:
            if ready <= 0:
                job.grade = 1
            else:
                job.experienced = when + math.ceil(ready * YEAR) + 1
            if roll() < 0.25:
                job.senior = when + math.ceil(
                    (max(ready, GRADE_YEARS[1] - before, 0) + 4 + 8 * roll()) * YEAR) + 1
        life.jobs.append(job)

    while day < 0:
        age, away = (day - born) / YEAR, (day - since) / YEAR
        # Rates hold until the next birthday, or until the next step of time away.
        limit = born + (int(age) + 1) * YEAR
        if state == "working":
            choices = (("moved", by_age(age, rates["move"])), ("lost", rates["lose"]),
                       ("left", by_age(age, rates["leave"])),
                       ("retired", by_age(age, rates["retire"])))
        elif state == "looking":
            choices = (("hired", rates["hired"]), ("stopped", rates["stop_looking"]))
        else:
            back = 0.0 if never else rates["return_retired"] if state == "retired" else (
                by_age(away, rates["return"]) * by_age(age, rates["older"]))
            choices = (("looks", back),)
            for years, _ in rates["return"]:
                if years > away:
                    limit = min(limit, since + years * YEAR)
                    break
        limit = max(day + 1, int(limit) + 1)
        total = sum(rate for _, rate in choices)
        when = int(day + 1 - math.log1p(-roll()) / total * YEAR) if total else _NEVER
        if when >= limit:
            day = limit
            continue
        day = when
        if day >= 0:
            break
        what = _weighted(choices, roll())
        if state == "working":
            job = life.jobs[-1]
            job.end, job.why = day, what
            _held(job, day)
            if what == "moved" or (what == "lost" and roll() < rates["lost_no_gap"]):
                hire(day)
                continue
            since = day
            if what == "retired":
                life.retired.append(day)
                state = "retired"
            elif roll() < rates["seek_at_once"][what] * by_age(age, rates["older"]):
                state, looked_from = "looking", day
            else:
                state = "out"
        elif state == "looking":
            if day >= -2 * YEAR or roll() < rates["search_recorded"]:
                life.searches.append((looked_from, day, what))
            state = "out"
            if what == "hired":
                state = "working"
                hire(day)
        else:
            state, looked_from = "looking", day
    if state == "looking":
        life.searches.append((looked_from, None, None))
    if state == "working":
        _held(life.jobs[-1], 0)
    if state == "out" and life.jobs and -born / YEAR >= 65:
        # From 65, everyone who has worked and has stopped has a retirement date.
        last = life.jobs[-1].end
        life.retired.append(last if (last - born) / YEAR >= 55 else
                            min(-1, int(born + (60 + 5 * roll()) * YEAR)))
        state = "retired"
    life.state = state
    life.since = life.jobs[-1].start if state == "working" else since


def _held(job: Job, until: int) -> None:
    """Drop grades that would have come after `until`."""
    if job.experienced is not None and job.experienced >= until:
        job.experienced = job.senior = None
    if job.senior is not None and job.senior >= until:
        job.senior = None


def problems(life: Life) -> list[str]:
    """What no life may contain."""
    found = []
    for job, following in zip(life.jobs, life.jobs[1:]):
        if job.end is None or job.end > following.start:
            found.append("two jobs at once")
    trained = life.training
    for job in life.jobs:
        work = OCCUPATIONS[job.occupation]
        if _year(job.start) < work.earliest:
            found.append("a job before its earliest year")
        if work.training and not (trained and trained[0] == work.id and trained[3]
                                  and trained[2] <= job.start):
            found.append("a job without its qualification")
        if job.start < life.school_end or (job.end is not None and (
                not job.why or job.end <= job.start)):
            found.append("a job with impossible dates")
    if any(day < first_working_day(life.born) for day in
           [job.start for job in life.jobs] + [search[0] for search in life.searches]):
        found.append("work or a search before the sixteenth birthday")
    for start, end, _ in life.searches:
        if any(job.start < (end if end is not None else 0)
               and start < (job.end if job.end is not None else 0) for job in life.jobs):
            found.append("counted as looking while employed")
    if life.state == "retired" and life.jobs and life.jobs[-1].end is None:
        found.append("retired and working")
    return found
