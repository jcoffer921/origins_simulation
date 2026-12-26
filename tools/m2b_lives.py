"""Proposed working lives before 2026, tried out before the starting world is built.

Usage: py -3.14 tools/m2b_lives.py rates|samples

rates    Generates many adults from the proposed rates and compares them with published figures.
samples  Five people, each as the player and as a developer would see them.

A PROTOTYPE of the rates only. It writes no save and is not the generator: places are invented,
and family, traits, means, aspirations and exposure are left out.
"""
import collections
import concurrent.futures
import dataclasses
import datetime
import json
import pathlib
import random
import statistics
import sys

SEED = 2026
START = datetime.date(2026, 1, 1).toordinal()
YEAR = 365.25
NEVER = 10**9


def by_age(age: float, table: tuple) -> float:
    """The value for the last starting age reached."""
    return next(value for since, value in reversed(table) if age >= since)


# ---------------------------------------------------------------- proposed rates, a year

MOVE = ((0, 0.080), (30, 0.056), (45, 0.025))  # straight to another employer
LOSE = 0.03
LOST_NO_GAP = 0.23                               # of losses: the next job starts the next day
LEAVE = ((0, 0.13), (25, 0.060), (35, 0.045), (45, 0.040))  # without a job to go to
RETIRE = ((0, 0.0), (55, 0.02), (60, 0.07), (65, 0.25), (70, 0.22))
SEEK_AT_ONCE = {"lost": 0.80, "left": 0.35, "education": 0.80}
# Starting to look again, by years since they last worked or studied.
RETURN = ((0, 1.50), (1, 0.70), (2, 0.32), (5, 0.05))
OLDER = ((0, 1.0), (45, 0.75), (55, 0.5))         # both ways of starting to look, by age
RETURN_RETIRED = 0.015
HIRED, GIVE_UP = 1.75, 0.35                      # for someone looking
NEVER_LOOKS = 0.04                               # adults who never start looking
SEARCH_RECORDED = 0.5                            # of searches that ended before 2024
TRAINED = 0.62                                   # start training after school
# occupation: years of training it requires. The five entry occupations need none.
TRAINING = {
    "Physician": 7, "Pharmacist": 5, "Attorney": 5, "Teacher": 4, "Nurse": 3, "Accountant": 3,
    "Software engineer": 3, "Social worker": 3, "Librarian": 3, "Paramedic": 2, "Electrician": 3,
    "Plumber": 3, "Carpenter": 2, "Mechanic": 2, "Chef": 2, "Baker": 1, "Police officer": 1,
    "Firefighter": 1, "Truck driver": 1, "Farmer": 1, "Construction worker": 1}
ENTRY = ("Retail worker", "Cleaner", "Warehouse worker", "Office clerk", "Food service worker")
EARLIEST = {"Software engineer": 1960, "Paramedic": 1970}
TOWNS = (("Millbrook", 11), ("Harbour", 6), ("Fernhollow", 3))


@dataclasses.dataclass
class Job:
    employer: str
    work: str
    start: int
    end: int = NEVER
    why: str = ""  # moved, lost, left or retired
    grades: list = dataclasses.field(default_factory=list)


@dataclasses.dataclass
class Life:
    number: int
    born: int
    school_end: int = 0
    trained: tuple | None = None  # occupation, start, end, completed
    jobs: list = dataclasses.field(default_factory=list)
    searches: list = dataclasses.field(default_factory=list)  # start, end, result, recorded
    retired: int = NEVER

    def age(self, day: int) -> float:
        return (day - self.born) / YEAR

    def job_on(self, day: int) -> Job | None:
        return next((job for job in self.jobs if job.start <= day < job.end), None)

    def looking_on(self, day: int) -> bool:
        return any(start <= day < end for start, end, _, _ in self.searches)


def live(number: int, born: int) -> Life:
    """One life from school to 2026-01-01."""
    rnd = random.Random(f"{SEED}:life:{number}")
    life = Life(number, born)
    home = rnd.choices([name for name, _ in TOWNS], [size for _, size in TOWNS])[0]

    def later(day: float) -> int:
        return min(int(day), START)

    life.school_end = later(born + rnd.choices((16, 17, 18), (25, 15, 60))[0] * YEAR
                            + rnd.randrange(120))
    day, skill = life.school_end, None
    if day < START and rnd.random() < TRAINED:
        year = datetime.date.fromordinal(day).year
        skill = rnd.choice([w for w in TRAINING if year >= EARLIEST.get(w, 0)])
        finished = rnd.random() < 0.8
        length = TRAINING[skill] * (1 if finished else rnd.uniform(0.2, 0.9))
        begun, day = day, later(day + length * YEAR)
        life.trained = (skill, begun, day if day < START else NEVER, finished and day < START)
        if not life.trained[3]:
            skill = None
    never = rnd.random() < NEVER_LOOKS

    def hire(when: int) -> Job:
        """The next job. Most people stay in the kind of work they know."""
        last = life.jobs[-1].work if life.jobs else None
        if skill and (last is None or rnd.random() < 0.85):
            work = skill
        else:
            work = last if last and rnd.random() < 0.6 else rnd.choice(ENTRY)
        town = home if rnd.random() < 0.8 else rnd.choice(TOWNS)[0]
        while (employer := f"{town} employer {rnd.randrange(1, 60)}") == (
                life.jobs[-1].employer if life.jobs else None):
            pass
        job = Job(employer, work, when, grades=[(when, "initial")])
        # Years already spent in this work count towards the next grade.
        before = sum(min(j.end, when) - j.start for j in life.jobs if j.work == work) / YEAR
        ready = max(0, rnd.uniform(2, 6) - before)
        job.grades[0] = (when, "experienced") if not ready else job.grades[0]
        if ready:
            job.grades.append((int(when + ready * YEAR), "experienced"))
        if rnd.random() < 0.25:
            job.grades.append((int(when + (ready + rnd.uniform(4, 12)) * YEAR), "senior"))
        life.jobs.append(job)
        return job

    state, since, why = "out", day, "education"
    if day < START and not never and rnd.random() < SEEK_AT_ONCE[why]:
        state = "looking"
    looked_from = day
    while day < START:
        age = life.age(day)
        away = (day - since) / YEAR
        # Rates hold until the next birthday, or until the next step of time away.
        limit = born + (int(age) + 1) * YEAR
        if state == "working":
            rates = {"moved": by_age(age, MOVE), "lost": LOSE, "left": by_age(age, LEAVE),
                     "retired": by_age(age, RETIRE)}
        elif state == "looking":
            rates = {"hired": HIRED, "gave up": GIVE_UP}
        else:
            back = by_age(away, RETURN) * by_age(age, OLDER)
            back = 0.0 if never else RETURN_RETIRED if life.retired < NEVER else back
            rates = {"looks": back}
            limit = min([limit] + [since + years * YEAR for years, _ in RETURN if years > away])
        limit = max(day + 1, int(limit) + 1)
        total = sum(rates.values())
        when = int(day + 1 + rnd.expovariate(total) * YEAR) if total else NEVER
        if when >= limit:
            day = limit
            continue
        day = when
        if day >= START:
            break
        what = rnd.choices(list(rates), list(rates.values()))[0]
        if state == "working":
            job = life.jobs[-1]
            job.end, job.why = day, what
            job.grades = [grade for grade in job.grades if grade[0] < day]
            if what == "moved" or (what == "lost" and rnd.random() < LOST_NO_GAP):
                hire(day)
                continue
            since, state = day, "out"
            if what == "retired":
                life.retired = day
            elif rnd.random() < SEEK_AT_ONCE[what] * by_age(age, OLDER):
                state, looked_from = "looking", day
        elif state == "looking":
            _searched(life, rnd, looked_from, day, what)
            state = "out"
            if what == "hired":
                state = "working"
                life.retired = NEVER
                hire(day)
        else:
            state, looked_from = "looking", day
    if state == "looking" and looked_from < START:
        life.searches.append((looked_from, NEVER, "still looking", True))
    for job in life.jobs:
        job.grades = [grade for grade in job.grades if grade[0] < min(job.end, START)]
    _retirement(life, rnd, state)
    return life


def _searched(life: Life, rnd: random.Random, begun: int, ended: int, result: str) -> None:
    recent = ended >= START - 2 * YEAR  # the last two years must be complete for the comparison
    life.searches.append((begun, ended, result, recent or rnd.random() < SEARCH_RECORDED))


def _retirement(life: Life, rnd: random.Random, state: str) -> None:
    """From 65, everyone who has worked and has stopped has a retirement date."""
    if state != "out" or life.retired < NEVER or not life.jobs or life.age(START) < 65:
        return
    last = life.jobs[-1].end
    if life.age(last) >= 55:
        life.retired = last
    else:  # they stopped earlier: retirement is a later date of its own
        life.retired = min(START - 1, int(life.born + rnd.uniform(60, 65) * YEAR))


def problems(life: Life) -> list[str]:
    """What no life may contain."""
    found = []
    for job, following in zip(life.jobs, life.jobs[1:]):
        if job.end > following.start:
            found.append("two jobs at once")
    for job in life.jobs:
        year = datetime.date.fromordinal(job.start).year
        if year < EARLIEST.get(job.work, 1950):
            found.append("a job before its earliest year")
        if job.work in TRAINING and not (life.trained and life.trained[0] == job.work
                                         and life.trained[3] and life.trained[2] <= job.start):
            found.append("a job without its qualification")
        if job.start < life.school_end or (job.end != NEVER and not job.why):
            found.append("a job with impossible dates")
    for begun, ended, _, _ in life.searches:
        if any(job.start < ended and begun < job.end for job in life.jobs):
            found.append("counted as looking while employed")
    if life.retired < NEVER and life.job_on(START - 1):
        found.append("retired and working")
    return found


# ---------------------------------------------------------------- comparison

# Neither working nor looking, percent: United States 2025, BLS table 3.
OUTSIDE = {(18, 25): 34.8, (25, 35): 16.4, (35, 45): 15.6, (45, 55): 17.5, (55, 60): 25.0,
           (60, 65): 41.3, (65, 70): 66.7, (70, 75): 81.2}
PEOPLE, PARTS = 200_000, 8


def everyone(job: tuple[int, int]) -> list[Life]:
    """Birth dates spread evenly over the ages 18 to 87."""
    first, count = job
    return [live(n, START - int((18 + 70 * random.Random(f"{SEED}:born:{n}").random()) * YEAR))
            for n in range(first, first + count)]


def tally(job: tuple[int, int]) -> collections.Counter:
    found: collections.Counter = collections.Counter()
    last = START - 365
    for life in everyone(job):
        for problem in problems(life):
            found[problem] += 1
        age, now = life.age(START), START - 1
        job_now, looking = life.job_on(now), life.looking_on(now)
        band = next((b for b in OUTSIDE if b[0] <= age < b[1]), None)
        if band:
            found["people", band] += 1
            found["outside", band] += not (job_now or looking)
            found["looking", band] += looking
            found["never", band] += not life.jobs
        if 55 <= age < 65 and not (job_now or looking):
            found["out 55-64"] += 1
            found["retired 55-64"] += life.retired < NEVER
        if 50 <= age < 65 and not (job_now or looking) and life.jobs:
            years = (START - life.jobs[-1].end) / YEAR
            found["out 50-64"] += 1
            for name, low, high in (("under 1", 0, 1), ("1 to 2", 1, 2), ("over 5", 5, 99)):
                found["since", name] += low <= years < high
        if not 18 <= age < 65:
            continue
        found["working age"] += 1
        found["working"] += job_now is not None
        found["seekers"] += looking
        middle = life.job_on(START - 183)
        found["worked"] += middle is not None
        band = "18-29" if age < 30 else "30-44" if age < 45 else "45-64"
        found["worked", band] += middle is not None
        for number, j in enumerate(life.jobs):
            following = life.jobs[number + 1] if number + 1 < len(life.jobs) else None
            gap = following.start - j.end if following else NEVER
            if last <= j.end < START:
                found["end", j.why] += 1
                found["end", band, j.why] += 1
                found["lost, no gap"] += j.why == "lost" and gap == 0
            if j.why in ("lost", "left") and gap and last - 5 * 365 <= j.end < last - 4 * 365:
                found["gaps", j.why] += 1  # followed for five years
                for name, days in (("3 months", 91), ("6 months", 183), ("1 year", 365),
                                   ("2 years", 730), ("5 years", 1826)):
                    found["back", j.why, name] += gap <= days
        found["changed employer in the year"] += bool(
            job_now and job_now.start >= last and life.jobs[0] is not job_now
            and life.jobs[life.jobs.index(job_now) - 1].end >= last)
        found["back in a year"] += bool(
            job_now and job_now.start >= last and life.jobs[0] is not job_now
            and last <= life.jobs[life.jobs.index(job_now) - 1].end < job_now.start)
        found["first jobs"] += bool(life.jobs and life.jobs[0].start >= last)
        found["hired from no job"] += sum(
            j.start >= last and (n == 0 or life.jobs[n - 1].end < j.start)
            for n, j in enumerate(life.jobs))
        for begun, ended, result, _ in life.searches:
            found["started looking"] += begun >= last
            if last <= ended < START:
                found["search", result] += 1
                found["search days"] += ended - begun
            if begun >= last and not any(j.end == begun for j in life.jobs) and (
                    begun not in (life.school_end, life.trained and life.trained[2])):
                found["on their own initiative"] += 1
        out = not life.job_on(last) and not life.looking_on(last) and age >= 19
        found["out a year ago"] += out
    return found


def rates() -> None:
    size = PEOPLE // PARTS
    with concurrent.futures.ProcessPoolExecutor(PARTS) as pool:
        found = sum(pool.map(tally, [(n * size, size) for n in range(PARTS)]),
                    collections.Counter())
    percent = lambda part, whole: round(100 * part / max(1, whole), 1)  # noqa: E731
    print("impossible lives:", {k: v for k, v in found.items()
                                if isinstance(k, str) and k in PROBLEMS and v} or "none")
    print("age: neither %, published %, looking %, never worked %")
    for band, published in OUTSIDE.items():
        people = found["people", band]
        print(f"  {band[0]}-{band[1] - 1}: {percent(found['outside', band], people)}, {published}, "
              f"{percent(found['looking', band], people)}, {percent(found['never', band], people)}")
    everyone_, worked = found["working age"], found["worked"]
    outside = everyone_ - found["working"] - found["seekers"]
    print("aged 18-64:", {"working": percent(found["working"], everyone_),
                          "looking": percent(found["seekers"], everyone_),
                          "neither": percent(outside, everyone_),
                          "looking, of working or looking":
                          percent(found["seekers"], found["seekers"] + found["working"])})
    print("last generated year, percent of employed:", {
        why: percent(found["end", why], worked) for why in ("moved", "lost", "left", "retired")}
        | {"lost with no gap": percent(found["lost, no gap"], worked),
           "back with another employer after a gap": percent(found["back in a year"],
                                                            found["working"]),
           "changed employer, all ways": percent(found["changed employer in the year"],
                                                 found["working"])})
    for band in ("18-29", "30-44", "45-64"):
        print(f"  {band}:", {why: percent(found["end", band, why], found["worked", band])
                             for why in ("moved", "lost", "left", "retired")})
    for why in ("lost", "left"):
        print(f"back at work after a gap that began when they {why}:", {
            name: percent(found["back", why, name], found["gaps", why])
            for name in ("3 months", "6 months", "1 year", "2 years", "5 years")})
    print("out of work, aged 50-64, by years since the last job:", {
        name: percent(found["since", name], found["out 50-64"])
        for name in ("under 1", "1 to 2", "over 5")})
    print("neither, aged 55-64, with a retirement date:",
          percent(found["retired 55-64"], found["out 55-64"]))
    ended = found["search", "hired"] + found["search", "gave up"]
    per = 52_000 / everyone_  # people aged 18 to 64 at 100,000
    print("searches:", {"mean months": round(found["search days"] / ended / 30.4, 1),
                        "given up": percent(found["search", "gave up"], ended),
                        "of those outside, start on their own initiative in a year":
                        percent(found["on their own initiative"], found["out a year ago"])})
    print("a year at 100,000 people:", {name: round(per * count) for name, count in (
        ("working", found["working"]), ("looking", found["seekers"]), ("neither", outside),
        ("moved", found["end", "moved"]), ("lost", found["end", "lost"]),
        ("left", found["end", "left"]), ("retired before 65", found["end", "retired"]),
        ("hired from no job", found["hired from no job"]), ("first jobs", found["first jobs"]),
        ("started looking", found["started looking"]),
        ("started on their own initiative", found["on their own initiative"]))})


PROBLEMS = ("two jobs at once", "a job before its earliest year", "a job without its qualification",
            "a job with impossible dates", "counted as looking while employed",
            "retired and working")


# ---------------------------------------------------------------- samples

def date(day: int) -> str:
    return datetime.date.fromordinal(day).isoformat()


def public(life: Life) -> list[tuple[str, str]]:
    """Only what Stage 1A section 6.2 makes public."""
    rows = [(date(int(life.born + 6 * YEAR)), "Started school"),
            (date(life.school_end), "Finished school")]
    if life.trained:
        work, begun, ended, completed = life.trained
        rows.append((date(begun), f"Started training: {work}"))
        if ended < NEVER:
            rows.append((date(ended), f"Completed training: {work}" if completed
                         else f"Left training: {work}. Reason unknown"))
    for number, job in enumerate(life.jobs):
        before = life.jobs[number - 1] if number else None
        moved = before and before.end == job.start
        rows.append((date(job.start), f"{'Changed job' if moved else 'Hired'}: {job.work} "
                                      f"({job.grades[0][1]}), {job.employer}"))
        rows += [(date(day), f"Now {name} grade") for day, name in job.grades[1:]]
        if job.end < NEVER and job.why not in ("moved", "retired"):
            rows.append((date(job.end), {"lost": f"Lost job at {job.employer}. Reason unknown",
                                         "left": f"Left job at {job.employer}. Reason unknown"
                                         }[job.why]))
    if life.retired < NEVER:
        last = life.jobs[-1]
        rows.append((date(life.retired), f"Retired from {last.employer}"
                     if last.end == life.retired else "Retired"))
    return sorted(rows, key=lambda row: row[0])


def developer(life: Life) -> list[tuple[str, str]]:
    """The private records behind it. Every row is marked as initialization."""
    rows = []
    for number, job in enumerate(life.jobs):
        end = "" if job.end == NEVER else date(job.end)
        why = {"": "present job", "moved": "moved straight to the next employer",
               "lost": "job lost, cause not recorded", "left": "left, reason not recorded",
               "retired": "retired"}[job.why]
        rows.append((date(job.start), f"job {number + 1}, to {end or 'now'}: {why}"))
    edges = [life.trained[2] if life.trained else life.school_end]
    edges += [job.end for job in life.jobs]
    starts = [job.start for job in life.jobs] + [NEVER]
    for begun, ended in zip(edges, starts):
        if begun >= START or ended <= begun:
            continue
        months = round((min(ended, START) - begun) / 30.44, 1)
        inside = [s for s in life.searches if begun <= s[0] and s[1] <= ended]
        text = f"no job, to {date(ended) if ended < NEVER else 'now'} ({months} months)"
        if ended == NEVER and life.retired < NEVER:
            text += f"; retired {date(life.retired)}"
        else:
            text += "; reason not recorded"
            if any(job.end == begun and job.why == "lost" for job in life.jobs):
                text += " beyond the lost job"
        known = [s for s in inside if s[3]]
        for start, end, result, _ in known:
            text += f"; looking {date(start)} to {date(end) if end < NEVER else 'now'}, {result}"
        if ended == NEVER and not life.looking_on(START - 1):
            text += "; not looking on 2026-01-01"
        covered = sum(min(end, START) - start for start, end, _, _ in known)
        if covered < min(ended, START) - begun:
            text += "; other searching not recorded" if known else "; searching not recorded"
        rows.append((date(begun), text))
    return sorted(rows, key=lambda row: row[0])


def gaps(life: Life) -> list[tuple[int, int, Job]]:
    return [(b.start - a.end, n, a) for n, (a, b) in enumerate(zip(life.jobs, life.jobs[1:]))
            if b.start > a.end]


def later_search(life: Life) -> bool:
    """A gap left with no reason, whose recorded search began only later."""
    return any(job.why == "left" and 240 < length < 900 and any(
        job.end + 60 < s[0] < job.end + length and s[3] for s in life.searches)
        for length, _, job in gaps(life))


WANTED = {
    "A quiet career": lambda a: (45 <= a.age(START) < 62 and len(a.jobs) == 1
                                 and (not a.trained or a.trained[3])
                                 and a.jobs[0].end == NEVER and START - a.jobs[0].start > 22 * YEAR),
    "Never worked": lambda a: 30 <= a.age(START) < 55 and not a.jobs and not a.searches,
    "A gap with no reason": lambda a: (30 <= a.age(START) < 50 and len(a.jobs) == 2
                                       and a.jobs[-1].end == NEVER and later_search(a)),
    "A job lost and replaced": lambda a: (30 <= a.age(START) < 55 and len(a.jobs) == 2
                                          and a.jobs[-1].end == NEVER and any(
        job.why == "lost" and 60 < length < 300 for length, _, job in gaps(a))),
    "Retired": lambda a: 66 <= a.age(START) < 76 and a.retired < NEVER and 2 <= len(a.jobs) <= 3
    and a.jobs[-1].why == "retired",
}


def samples() -> None:
    lives = everyone((0, 8_000))
    for title, wanted in WANTED.items():
        life = next(life for life in lives if wanted(life))
        assert not problems(life)
        print(f"\n### {title}: person {life.number}, aged {int(life.age(START))}")
        for name, rows in (("PLAYER", public(life)), ("DEVELOPER adds", developer(life))):
            print(name)
            for row in rows:
                print("  ", *row)


if __name__ == "__main__":
    tasks = {"rates": rates, "samples": samples}
    if len(sys.argv) != 2 or sys.argv[1] not in tasks:
        raise SystemExit(__doc__)
    tasks[sys.argv[1]]()
