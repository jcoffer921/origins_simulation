"""The two measurements that come before any M2B code. Changes nothing in the engine.

Usage: py -3.14 tools/m2b_measure.py reference|timers|search|outcomes|looks|probe OUT_DIR

reference  The M1 reference alone: three runs at 100,000 people. Run it first. If the median is
           outside 11.07 to 13.53 s, no timing of the session counts.
timers     M2A with age rates B: three runs at each of 10,000, 50,000, 100,000 and 200,000,
           then one profiled run that is not a timing.
search     The job search on invented people: 25 and 50 notices, four and eight weighed, and
           1, 2 and 4 applications a look. Three seeds, sorted and unsorted, then a profile.
outcomes   The same runs side by side, for choices and balance only. Not for timing.
looks      How often employed people look: 11,000, 30,000 and 55,000 a year for 100,000 people,
           at 3,600 departures, and 30,000 at 6,000. Then with the shares proposed for real
           worlds. Four weighed, one application a look, unsorted.
probe      One small, quick search configuration, to check the code.

All but outcomes and probe refuse to run on battery. Leave the computer alone meanwhile.
"""
import collections
import concurrent.futures
import cProfile
import hashlib
import json
import pathlib
import pstats
import random
import sqlite3
import statistics
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import m2a_report  # noqa: E402
from origin.bench import measure  # noqa: E402
from origin.engine.rng import draw  # noqa: E402

# Section 4.17 of the M2 proposal, set B: [from age, initiative, chance].
RATES_B = [[0, 0.5, 1], [6, 0.75, 1], [16, 1.5, 1.25], [30, 1, 1], [60, 1, 1.1], [75, 0.75, 1.25]]
RUN_B = f"""
import sys
from origin.bench import activity
activity.VARIED_RATES = {RATES_B}
from origin.bench.__main__ import main
main(sys.argv[1:])
"""


# ---------------------------------------------------------------- task 1

SIZES = (10_000, 50_000, 100_000, 200_000)
REFERENCE_WINDOW = (11.07, 13.53)


def mains() -> None:
    state = m2a_report.power()
    print(json.dumps(state), flush=True)
    if not state.get("on_mains"):
        raise SystemExit("Not on mains power: no timing was started.")


def _bench(out: pathlib.Path, name: str, size: int, *extra: str) -> dict:
    folder = out / (name + "-profile" if extra else name)
    source = m2a_report.exported(out) if name == "m1" else ROOT / "src"
    start = ["-m", "origin.bench"] if name == "m1" else ["-c", RUN_B]
    workload = "events" if name == "m1" else "varied"
    m2a_report.python(source, *start, "--size", str(size), "--workload", workload,
                      "--out", str(folder), "--disk", "NVMe", "--settle", "3", *extra)
    newest = max(folder.glob(f"result-{size}-*.json"), key=lambda p: p.stat().st_mtime)
    data = json.loads(newest.read_text("utf-8"))
    if data["invariant_failures"]:
        raise SystemExit(f"{name}: {data['invariant_failures']}")
    if extra:
        print("\n".join(data["profile"]))
        return {}
    found = data["metrics"]
    base = next(folder.glob(f"base-{size}-*.save"))
    row = {"run": name, "size": size, "seconds": round(found["seconds"], 2),
           "cpu_seconds": round(found["cpu_seconds"], 2), "items": found["items"],
           "initiative": found["timers_initiative"], "chance": found["timers_chance"],
           "microseconds_per_person": round(1e6 * found["seconds"] / size, 1),
           "items_per_person": round(found["items"] / size, 3),
           "peak_memory_mb": round(found["peak_memory_bytes"] / 1e6),
           "start_save_mb": round(base.stat().st_size / 1e6),
           "growth_mb": round(found["growth_bytes"] / 1e6, 1),
           "background_percent": round(data["processor"].get("background_during_percent", -1), 1)}
    row |= {k: v for k, v in found.items() if "_per_person_" in k or k.endswith("_nobody_yet")}
    print(json.dumps(row), flush=True)
    return row


def reference(out: pathlib.Path) -> None:
    mains()
    median = statistics.median(_bench(out, "m1", 100_000)["seconds"] for _ in range(3))
    mains()
    print(json.dumps({"reference_median": median, "window": REFERENCE_WINDOW,
                      "timings_count": REFERENCE_WINDOW[0] <= median <= REFERENCE_WINDOW[1]}))


def timers(out: pathlib.Path) -> None:
    mains()
    rows = [_bench(out, "b", size) for _ in range(3) for size in SIZES]
    mains()
    each = {size: statistics.median(r["microseconds_per_person"] for r in rows
                                    if r["size"] == size) for size in SIZES}
    for before, size in zip((None, *SIZES), SIZES):
        print(json.dumps({"size": size, "median_microseconds_per_person": each[size],
                          "against_10000_percent": round(100 * each[size] / each[SIZES[0]] - 100, 1),
                          "against_previous_percent":
                          round(100 * each[size] / each[before] - 100, 1) if before else None}))
    print("## profile at 100,000, not a timing")
    _bench(out, "b", 100_000, "--profile")


# ---------------------------------------------------------------- task 2

REGION_PEOPLE, OCCUPATIONS, GRADES, PLACES = 5_000, 35, 3, 3
SEEKERS, EMPLOYED = 130, 2_470  # in each region: 5% of 2,600 aged 18-64 have no job
WORKING_AGE = SEEKERS + EMPLOYED
BAND = (4.0, 6.0)               # percent of them who may be without a job
EMPLOYED_LOOKS = 550            # a year in each region
OPEN_DAYS, LOOK_DAYS, REPLY_DAYS, START_DAYS, PAGE_DAYS, YEAR = 30, 28, 7, 14, 30, 365
ENTRY = range(30, 35)           # the five occupations that need no training
KEEN = (1.0, 0.6, 0.35, 0.2, 0.12, 0.08, 0.05, 0.03)  # people apply to what they like best more often
FACTORS = 9
SEEDS = (2026, 2027, 2028)
# Jobs less workers never changes, so people without a job less empty posts never does either.
# Scheduled openings a year in each region, and the posts that start empty. Both were found by
# trial, so that people see about 25 or 50 notices and seekers stay near 5%. Posts left by people
# changing jobs, and posts advertised again, come on top. Fixed across all combinations.
NOTICES = {180: 25, 330: 50}
EMPTY_AT_START = {180: 38, 330: 78}
# The same for each rate of looking: (departures, employed looks) a year in each region, and the
# posts that start empty. More job changes keep more posts empty at once. Found by trial.
LOOKS = {(180, 550): 38, (180, 1500): 55, (180, 2750): 65, (300, 1500): 95}
# The same with the shares proposed for real worlds: about 22% of people aged 18 to 64 neither
# work nor look, so fewer are employed. In each region: (looking, employed).
FULL_MIX, REAL_MIX = (SEEKERS, EMPLOYED), (106, 1_913)
REAL_LOOKS = {(180, 1150): 58, (180, 1500): 64}


class Person:
    __slots__ = ("id", "place", "fit", "can", "keys", "pay", "travel", "skill", "employed",
                 "post", "left", "since", "accepted", "applied", "next_look", "refused")

    def __init__(self, number: int, rnd: random.Random, employed: bool, since: int):
        own = rnd.randrange(30) if rnd.random() < 0.6 else rnd.choice(ENTRY)
        grade = rnd.choices((0, 1, 2), (45, 40, 15))[0]
        self.id, self.place, self.employed, self.since = number, rnd.randrange(PLACES), employed, since
        # One combined weight for each occupation, as the aspirations file proposes.
        self.fit = [rnd.randrange(60) for _ in range(OCCUPATIONS)]
        self.can = {occupation: 0 for occupation in ENTRY}      # highest grade allowed
        self.can |= {rnd.randrange(30): 0 for _ in range(8)}    # trainee posts open to them
        # Two related occupations, and another workplace may hire at a higher grade.
        self.can |= {rnd.randrange(30): grade for _ in range(2)}
        self.can[own] = min(2, grade + (rnd.random() < 0.5))
        self.fit[own] += 40
        self.keys = [(occupation, g) for occupation, top in self.can.items() for g in range(top + 1)]
        self.pay = rnd.randrange(5, 25)
        self.travel = [0 if place == self.place else -rnd.randrange(5, 30) for place in range(PLACES)]
        self.skill = [rnd.randrange(20, 90) if o in self.can else 0 for o in range(OCCUPATIONS)]
        self.post = (own, min(grade, self.can[own]), self.place)  # what they do, or used to
        self.left = 0  # the job they left, which they do not ask for again
        self.accepted, self.applied, self.refused = None, {}, 0
        self.next_look = since + rnd.randrange(LOOK_DAYS)


class Notice:
    __slots__ = ("id", "job", "occupation", "grade", "place", "first", "closes", "applicants",
                 "ranked", "offer", "holder", "starts", "open")

    def __init__(self, number: int, post: tuple, day: int):
        self.id = self.job = number
        self.occupation, self.grade, self.place = post
        self.first = day
        self.advertise(day)

    def advertise(self, day: int) -> None:
        self.closes, self.applicants, self.ranked = day + OPEN_DAYS, [], []
        self.offer = self.holder = None
        self.starts, self.open = -1, True


def best_unsorted(person: Person, notices: list, limit: int, seed: int) -> list:
    """Every open notice is checked, one at a time."""
    can, fit, travel, pay, applied, left, found = (
        person.can, person.fit, person.travel, person.pay, person.applied, person.left, [])
    for n in notices:
        if can.get(n.occupation, -1) >= n.grade and n.id not in applied and n.job != left:
            found.append((-(fit[n.occupation] + pay * n.grade + travel[n.place]), n.id, n))
    return _top(person, found, limit, seed)


def best_sorted(person: Person, index: dict, limit: int, seed: int) -> list:
    """Only the kinds of post this person could take are looked up."""
    fit, travel, pay, applied, left, found = (
        person.fit, person.travel, person.pay, person.applied, person.left, [])
    get = index.get
    for key in person.keys:
        kind = get(key)
        if kind:
            base = fit[key[0]] + pay * key[1]
            for n in kind:
                if n.id not in applied and n.job != left:
                    found.append((-(base + travel[n.place]), n.id, n))
    return _top(person, found, limit, seed)


def _top(person: Person, found: list, limit: int, seed: int) -> list:
    """The best few. Equal scores are settled by a keyed draw, never by order."""
    found.sort(key=lambda row: row[0])
    if len(found) > 1 and any(found[i][0] == found[i + 1][0]
                              for i in range(min(limit, len(found) - 1))):
        found.sort(key=lambda row: (row[0], draw(seed, person.id, "tie", row[1])))
    return [row[2] for row in found[:limit]]


def weigh(person: Person, notice: Notice, chance: float, seed: int) -> tuple | None:
    """Nine factors, one keyed draw, and the three strongest reasons if they apply."""
    fit = person.fit
    parts = [(fit[(notice.occupation + k) % OCCUPATIONS] * (k + 1) // FACTORS, k)
             for k in range(FACTORS)]
    total = sum(value for value, _ in parts)
    if draw(seed, person.id, "weigh", notice.id) >= chance:
        return None
    parts.sort(reverse=True)
    return total, parts[0][1], parts[1][1], parts[2][1]


class Market:
    """All regions for one span of days. Regions never touch each other."""

    def __init__(self, folder: pathlib.Path, regions: int, vacancies: int, rate: float,
                 ordered: bool, limit: int, seed: int, looks: int, empty: int,
                 mix: tuple = FULL_MIX):
        self.limit, self.seed, self.looks, self.empty = limit, seed, looks, empty
        seekers, self.employed = mix
        self.people = sum(mix)
        self.rnd = [random.Random(f"{seed}:{r}") for r in range(regions)]
        self.regions, self.vacancies, self.ordered = regions, vacancies, ordered
        self.rate, self.chance, self.number, self.post = rate, rate / 2, 0, 0
        self.seekers = [[self._person(r, False, 0) for _ in range(seekers)] for r in range(regions)]
        self.workers = [[self._person(r, True, 0) for _ in range(self.employed)] for r in range(regions)]
        self.notices: list[list[Notice]] = [[] for _ in range(regions)]
        self.waiting: list[list[Notice]] = [[] for _ in range(regions)]
        for region, rnd in enumerate(self.rnd):  # posts already empty, their notices staggered
            for _ in range(empty):
                self.post += 1
                self.notices[region].append(
                    Notice(self.post, Person(0, rnd, True, 0).post, -rnd.randrange(OPEN_DAYS)))
        path = folder / "search.db"
        for old in folder.glob("search.db*"):
            old.unlink()
        self.db = sqlite3.connect(path)
        self.db.executescript(
            "PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;"
            "CREATE TABLE application(post INTEGER, person INTEGER, day INTEGER, score INTEGER,"
            " why TEXT, PRIMARY KEY(post, person)) WITHOUT ROWID;"
            "CREATE TABLE answer(post INTEGER, person INTEGER, day INTEGER, kind TEXT);"
            "CREATE TABLE refused(person INTEGER PRIMARY KEY, times INTEGER, days TEXT);")
        self.rows: dict[str, list] = {"application": [], "answer": [], "refused": [], "done": []}
        self.reset()

    def _person(self, region: int, employed: bool, day: int) -> Person:
        self.number += 1
        return Person(self.number, self.rnd[region], employed, day)

    def reset(self) -> None:
        self.time = dict.fromkeys(("choosing", "weighing", "hiring", "saving"), 0.0)
        self.count = dict.fromkeys((
            "seeker_looks", "employed_looks", "weighed", "seeker_weighed", "seeker_applications",
            "employed_applications", "offers", "declined", "withdrawn", "hired_seekers",
            "hired_employed", "refusals", "unfilled", "closed", "known", "scheduled", "cascading"), 0)
        self.shares, self.region_shares, self.looking = [], [], []
        self.per_notice, self.searches, self.most_open, self.tied = [], [], 0, 0
        self.chosen = hashlib.blake2b(digest_size=8)

    def run(self, first: int, days: int) -> None:
        for day in range(first, first + days):
            for region in range(self.regions):
                self._open(region, day)
                self._look(region, day)
                self._hire(region, day)
            without = [len(people) for people in self.seekers]
            self.shares.append(100 * sum(without) / self.people / self.regions)
            self.region_shares += (100 * min(without) / self.people, 100 * max(without) / self.people)
            self.looking.append(100 * sum(p.accepted is None for people in self.seekers
                                          for p in people) / self.people / self.regions)
            if (day + 1) % PAGE_DAYS == 0:
                self._save()
        self._save()

    def _open(self, region: int, day: int) -> None:
        rnd = self.rnd[region]
        for _ in range((day + 1) * self.vacancies // YEAR - day * self.vacancies // YEAR):
            workers = self.workers[region]
            place = rnd.randrange(len(workers))
            while workers[place].accepted is not None:  # already leaving for another job
                place = rnd.randrange(len(workers))
            workers[place], workers[-1] = workers[-1], workers[place]
            person = workers.pop()  # they leave, their post opens and they start looking
            person.employed, person.since, person.refused = False, day, 0
            person.next_look = day + rnd.randrange(LOOK_DAYS)
            self.seekers[region].append(person)
            self._empty(region, person, day)
            self.count["scheduled"] += 1

    def _empty(self, region: int, person: Person, day: int) -> None:
        self.post += 1
        person.left = self.post
        self.notices[region].append(Notice(self.post, person.post, day))

    def _look(self, region: int, day: int) -> None:
        looking = [p for p in self.seekers[region]
                   if p.accepted is None and p.next_look <= day]
        rnd, workers = self.rnd[region], self.workers[region]
        some = (day + 1) * self.looks // YEAR - day * self.looks // YEAR
        busy = [p for p in rnd.sample(workers, some) if p.accepted is None]
        for person in looking:
            person.next_look = day + LOOK_DAYS
        everyone, notices = looking + busy, self.notices[region]
        self.count["seeker_looks"] += len(looking)
        self.count["employed_looks"] += len(busy)
        self.count["known"] += len(notices) * len(everyone)
        start = time.perf_counter()
        if self.ordered:
            index: dict = {}
            for n in notices:
                index.setdefault((n.occupation, n.grade), []).append(n)
            best = [best_sorted(person, index, self.limit, self.seed) for person in everyone]
        else:
            best = [best_unsorted(person, notices, self.limit, self.seed) for person in everyone]
        middle = time.perf_counter()
        sent = []
        for person, four in zip(everyone, best):
            for place, n in enumerate(four):
                found = weigh(person, n, (self.chance if not person.employed else 0.3)
                              * KEEN[place], self.seed)
                if found:
                    sent.append((person, n, found))
        end = time.perf_counter()
        self.time["choosing"] += middle - start
        self.time["weighing"] += end - middle
        for person, four in zip(everyone, best):
            self.count["weighed"] += len(four)
            self.count["seeker_weighed"] += 0 if person.employed else len(four)
            self.chosen.update(f"{person.id}:{[n.id for n in four]}".encode())
        start = time.perf_counter()
        for person, n, (score, *why) in sent:
            person.applied[n.id] = n
            n.applicants.append(person)
            self.rows["application"].append((n.id, person.id, day, score, "%d,%d,%d" % tuple(why)))
            self.most_open = max(self.most_open, len(person.applied))
            self.count["employed_applications" if person.employed else "seeker_applications"] += 1
        self.time["weighing"] += time.perf_counter() - start

    def _refuse(self, person: Person, day: int) -> None:
        person.refused += 1
        self.count["refusals"] += 1
        self.rows["refused"].append((person.id, str(day)))

    def _offer(self, n: Notice, day: int) -> bool:
        while n.ranked:
            person = n.ranked.pop(0)
            if n.id in person.applied:  # still interested
                n.offer = (person, day + REPLY_DAYS)
                self.count["offers"] += 1
                return True
        return False

    def _end(self, n: Notice) -> None:
        """The round is over: applications are dropped, leaving the summaries."""
        for person in n.applicants:
            person.applied.pop(n.id, None)
        self.rows["done"].append((n.id,))

    def _again(self, region: int, n: Notice, day: int) -> None:
        self.count["unfilled"] += 1
        self._end(n)
        n.offer = n.holder = None
        n.starts = day + (-(day - n.first) % 30 or 30)  # the next fixed 30-day mark

    def _hire(self, region: int, day: int) -> None:
        start = time.perf_counter()
        rnd = self.rnd[region]
        for n in [n for n in self.notices[region] if n.closes <= day]:
            self.notices[region].remove(n)
            self.waiting[region].append(n)
            n.open = False
            self.count["closed"] += 1
            self.per_notice.append(len(n.applicants))
            order = sorted(n.applicants, key=lambda p: (
                -p.skill[n.occupation], draw(self.seed, p.id, "rank", n.id)))
            n.ranked = order
            if not self._offer(n, day):
                self._again(region, n, day)
        for n in list(self.waiting[region]):
            if n.offer and n.offer[1] <= day:
                person = n.offer[0]
                n.offer = None
                likes = 0.95 if not person.employed else 0.7
                if (person.accepted is None and n.id in person.applied
                        and draw(self.seed, person.id, "answer", n.id) < likes):
                    person.accepted, n.holder, n.starts = n, person, day + START_DAYS
                    self.rows["answer"].append((n.id, person.id, day, "accepted"))
                    for other in n.applicants:
                        if other is not person and n.id in other.applied:
                            self._refuse(other, day)
                else:
                    self.count["declined"] += 1
                    self.rows["answer"].append((n.id, person.id, day, "declined"))
                    if not self._offer(n, day + 1):
                        self._again(region, n, day)
            elif n.holder and n.starts <= day + 1 and draw(
                    self.seed, n.holder.id, "withdraw", n.id) < 0.05:
                self.count["withdrawn"] += 1
                self.rows["answer"].append((n.id, n.holder.id, day, "withdrew"))
                n.holder.accepted = None
                n.holder.applied.pop(n.id, None)
                n.holder = None
                if not self._offer(n, day + 1):
                    self._again(region, n, day)
            elif n.holder and n.starts <= day:
                self._start(region, n, day)
            elif n.holder is None and n.offer is None and n.starts <= day:
                self.waiting[region].remove(n)
                self.post += 1
                n.id = self.post
                n.advertise(day)
                self.notices[region].append(n)
        self.time["hiring"] += time.perf_counter() - start

    def _start(self, region: int, n: Notice, day: int) -> None:
        person = n.holder
        self.waiting[region].remove(n)
        self._end(n)
        person.accepted = None
        for other in list(person.applied.values()):  # the search is over
            person.applied.pop(other.id, None)
        if person.employed:  # the post they leave opens in turn
            self.count["hired_employed"] += 1
            self.count["cascading"] += 1
            self._empty(region, person, day)
        else:
            self.count["hired_seekers"] += 1
            self.searches.append((day - person.since, person.refused))
            self.seekers[region].remove(person)
            self.workers[region].append(person)
            person.employed, person.refused = True, 0
        person.post = (n.occupation, n.grade, n.place)

    def check(self) -> None:
        """Nobody and no post was added or lost."""
        for region in range(self.regions):
            people = len(self.seekers[region]) + len(self.workers[region])
            empty = len(self.notices[region]) + len(self.waiting[region])
            posts = len(self.workers[region]) + empty
            if (people, posts) != (self.people, self.employed + self.empty):
                raise SystemExit(f"region {region} is out of balance: {people} people, {posts} posts")

    def _save(self) -> None:
        start = time.perf_counter()
        with self.db:
            self.db.executemany("INSERT OR IGNORE INTO application VALUES (?, ?, ?, ?, ?)",
                                self.rows["application"])
            self.db.executemany("INSERT INTO answer VALUES (?, ?, ?, ?)", self.rows["answer"])
            self.db.executemany(
                "INSERT INTO refused VALUES (?, 1, ?) ON CONFLICT(person) DO UPDATE SET"
                " times = times + 1, days = days || ',' || excluded.days", self.rows["refused"])
            self.db.executemany("DELETE FROM application WHERE post = ?", self.rows["done"])
        for rows in self.rows.values():
            rows.clear()
        self.time["saving"] += time.perf_counter() - start


def one_year(folder: pathlib.Path, regions: int, vacancies: int, rate: float,
             ordered: bool, limit: int, seed: int, profiler=None,
             looks: int = EMPLOYED_LOOKS, empty: int | None = None,
             mix: tuple = FULL_MIX) -> dict:
    market = Market(folder, regions, vacancies, rate, ordered, limit, seed, looks,
                    EMPTY_AT_START[vacancies] if empty is None else empty, mix)
    for _ in range(3):  # settle first: hiring reaches its usual level, and so does the rate
        market.reset()
        market.run(getattr(market, "day", 0), YEAR)
        market.day = getattr(market, "day", 0) + YEAR
        found = market.count
        sent = found["seeker_applications"] / max(1, found["seeker_looks"])
        market.chance = min(5.0, market.chance * rate / max(sent, 0.01))
    market.reset()
    before = measure.system_times()
    used = time.process_time()
    if profiler:
        profiler.enable()
    market.run(market.day, YEAR)
    if profiler:
        profiler.disable()
    after, used = measure.system_times(), time.process_time() - used
    total = after[1] - before[1]
    background = max(0.0, 100 * (after[0] - before[0] - used) / total)
    market.check()
    count = market.count
    waits = sorted(days for days, _ in market.searches)
    refusals = [r for _, r in market.searches]
    looks = count["seeker_looks"] + count["employed_looks"]
    applications = count["seeker_applications"] + count["employed_applications"]
    result = {
        "seconds": {k: round(v, 3) for k, v in market.time.items()},
        "total": round(sum(market.time.values()), 3), "background": round(background, 1),
        "known_per_look": round(count["known"] / looks, 1),
        "weighed_per_seeker_look": round(count["seeker_weighed"] / count["seeker_looks"], 2),
        "sent_per_seeker_look": round(count["seeker_applications"] / count["seeker_looks"], 2),
        "applications": applications,
        "applicants_per_notice_median": statistics.median(market.per_notice),
        "refused_percent": round(100 * count["refusals"] / applications, 1),
        "refusals_per_completed_search": round(statistics.mean(refusals), 1),
        "working_age": sum(mix) * regions,
        "without_job_percent": [round(min(market.shares), 2), round(max(market.shares), 2)],
        "without_job_percent_one_region": [round(min(market.region_shares), 2),
                                           round(max(market.region_shares), 2)],
        "still_looking_percent": [round(min(market.looking), 2), round(max(market.looking), 2)],
        "in_band": BAND[0] <= min(market.shares) and max(market.shares) <= BAND[1],
        "months_in_search_median": round(statistics.median(waits) / 30.4, 1),
        "months_in_search_mean": round(statistics.mean(waits) / 30.4, 1),
        "searches_over_a_year_percent": round(100 * sum(w > 365 for w in waits) / len(waits), 1),
        "most_open": market.most_open, "choices": market.chosen.hexdigest(), **count}
    market.db.close()
    return result


COMBINATIONS = [(vacancies, limit, rate) for vacancies in NOTICES for limit in (4, 8)
                for rate in (1, 2, 4)]
TIMING = ("seconds", "total", "background")


def _show(key: tuple, rows: list) -> None:
    """`rows` holds (seed, ordered, result)."""
    vacancies, limit, rate = key
    by_seed = collections.defaultdict(list)
    for seed, _, row in rows:
        by_seed[seed].append({k: v for k, v in row.items() if k not in TIMING})
    same = all(part[0] == other for part in by_seed.values() for other in part)
    print(f"## {NOTICES[vacancies]} notices, {limit} weighed, {rate} a look: "
          f"sorted matches unsorted = {same}")
    for ordered in (False, True):
        part = [row for _, way, row in rows if way == ordered]
        print("sorted  " if ordered else "unsorted", json.dumps(
            {k: [row["seconds"][k] for row in part] for k in part[0]["seconds"]}
            | {"total": [row["total"] for row in part],
               "median": statistics.median(row["total"] for row in part),
               "background": [row["background"] for row in part]}))
    for seed, part in by_seed.items():
        print(seed, json.dumps({k: v for k, v in part[0].items() if k != "choices"}), flush=True)


def search(out: pathlib.Path, regions: int = 20, seeds: tuple = SEEDS,
           combinations: list = COMBINATIONS) -> None:
    found = collections.defaultdict(list)
    for seed in seeds:  # every combination once before any is repeated
        for key in combinations:
            for ordered in (False, True):
                vacancies, limit, rate = key
                found[key].append((seed, ordered, one_year(
                    out, regions, vacancies, rate, ordered, limit, seed)))
        print(f"seed {seed} done", json.dumps(m2a_report.power()), flush=True)
    for key, rows in found.items():
        _show(key, rows)


def looks(out: pathlib.Path) -> None:
    mains()
    found = collections.defaultdict(list)
    for seed in SEEDS:
        for mix, table in ((FULL_MIX, LOOKS), (REAL_MIX, REAL_LOOKS)):
            for (departures, rate), empty in table.items():
                found[mix, departures, rate].append(one_year(
                    out, 20, departures, 1, False, 4, seed, looks=rate, empty=empty, mix=mix))
    mains()
    for (mix, departures, rate), rows in found.items():
        print(json.dumps({"employed": 20 * mix[1], "departures": 20 * departures,
                          "employed_looks": 20 * rate, "direct_moves_percent": [
                              round(5 * row["hired_employed"] / mix[1], 1) for row in rows],
                          "median": statistics.median(row["total"] for row in rows)}))
        for row in rows:
            print("  ", json.dumps({k: v for k, v in row.items() if k != "choices"}), flush=True)


def search_profile(out: pathlib.Path) -> None:
    print("## profile: 25 notices, 4 weighed, 1 a look, sorted. Not a timing")
    profiler = cProfile.Profile()
    one_year(out, 20, 180, 1, True, 4, SEEDS[0], profiler)
    ranked = sorted(pstats.Stats(profiler).stats.items(), key=lambda x: x[1][2], reverse=True)
    for (file, line, name), (_, calls, own, cumulative, _) in ranked[:15]:
        print(f"{own:8.3f}s own {cumulative:8.3f}s in all {calls:>9} {pathlib.Path(file).name}:{line} {name}")


def _outcome(job: tuple) -> tuple:
    folder, (vacancies, limit, rate), ordered, seed = job
    folder = pathlib.Path(folder) / f"{vacancies}-{limit}-{rate}-{ordered}-{seed}"
    folder.mkdir(exist_ok=True)
    return seed, ordered, one_year(folder, 20, vacancies, rate, ordered, limit, seed)


def outcomes(out: pathlib.Path, seeds: tuple = SEEDS) -> None:
    jobs = [(str(out), key, ordered, seed) for key in COMBINATIONS for seed in seeds
            for ordered in (False, True)]
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        found = list(pool.map(_outcome, jobs))
    for key in COMBINATIONS:
        _show(key, [row for job, row in zip(jobs, found) if job[1] == key])


if __name__ == "__main__":
    tasks = ("reference", "timers", "search", "outcomes", "looks", "probe")
    if len(sys.argv) != 3 or sys.argv[1] not in tasks:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[2]).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "search":
        mains()
        search(folder)
        mains()
        search_profile(folder)
    elif sys.argv[1] == "probe":
        search(folder, regions=2, seeds=SEEDS[:1], combinations=[(180, 4, 1), (330, 8, 4)])
    else:
        {"reference": reference, "timers": timers, "outcomes": outcomes, "looks": looks}[sys.argv[1]](folder)
