"""The two measurements that come before any M2B code. Changes nothing in the engine.

Usage: py -3.14 tools/m2b_measure.py timers|search|outcomes|probe OUT_DIR

timers  M2A with age rates B beside the M1 reference: three runs of each at 100,000 people,
        alternating, then one run at 10,000, 50,000 and 200,000. Leave the computer alone.
search  The job search on invented people and notices: notices sorted once against an
        unsorted search, 25 and 50 notices, and 1, 2 and 4 applications a look.
outcomes  Every search configuration once each way, side by side: whether the choices match,
        refusals and the balance of the job market. Not for timing.
probe   One small, quick search configuration, to check the code.
"""
import concurrent.futures
import hashlib
import json
import pathlib
import random
import sqlite3
import statistics
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import m2a_report  # noqa: E402
from origin.bench import measure  # noqa: E402
from origin.bench.report import judge  # noqa: E402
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

def _bench(out: pathlib.Path, name: str, size: int) -> dict:
    folder = out / name
    source = m2a_report.exported(out) if name == "m1" else ROOT / "src"
    start = ["-m", "origin.bench"] if name == "m1" else ["-c", RUN_B]
    workload = "events" if name == "m1" else "varied"
    m2a_report.python(source, *start, "--size", str(size), "--workload", workload,
                      "--out", str(folder), "--disk", "NVMe", "--settle", "3")
    newest = max(folder.glob(f"result-{size}-*.json"), key=lambda p: p.stat().st_mtime)
    data = json.loads(newest.read_text("utf-8"))
    if data["invariant_failures"]:
        raise SystemExit(f"{name}: {data['invariant_failures']}")
    found = data["metrics"]
    base = next(folder.glob(f"base-{size}-*.save"))
    row = {"run": name, "size": size, "seconds": round(found["seconds"], 2),
           "cpu_seconds": round(found["cpu_seconds"], 2), "items": found["items"],
           "firings": found["timers_initiative"] + found["timers_chance"],
           "microseconds_per_person": round(1e6 * found["seconds"] / size, 1),
           "peak_memory_mb": round(found["peak_memory_bytes"] / 1e6),
           "start_save_mb": round(base.stat().st_size / 1e6),
           "growth_mb": round(found["growth_bytes"] / 1e6, 1),
           "background_percent": round(data["processor"].get("background_during_percent", -1), 1)}
    print(json.dumps(row), flush=True)
    return row


def timers(out: pathlib.Path) -> None:
    print(json.dumps(m2a_report.power()), flush=True)
    rows = [_bench(out, name, 100_000) for name in ("m1", "b") * 3]
    rows += [_bench(out, "b", size) for size in (10_000, 50_000, 200_000)]
    print(json.dumps(m2a_report.power()))
    print(json.dumps(judge([r["seconds"] for r in rows[:6] if r["run"] == "m1"],
                           [r["seconds"] for r in rows[:6] if r["run"] == "b"]), indent=2))


# ---------------------------------------------------------------- task 2

REGION_PEOPLE, OCCUPATIONS, GRADES, PLACES = 5_000, 35, 3, 3
SEEKERS, EMPLOYED = 130, 2_470  # in each region: 5% of 2,600 aged 18-64 look for work
EMPLOYED_LOOKS = 550            # a year in each region
OPEN_DAYS, LOOK_DAYS, REPLY_DAYS, START_DAYS, PAGE_DAYS, YEAR = 30, 28, 7, 14, 30, 365
ENTRY = range(30, 35)           # the five occupations that need no training
KEEN = (1.0, 0.6, 0.35, 0.2)    # people apply to what they like best more often
FACTORS = 9
SEED = 2026


class Person:
    __slots__ = ("id", "place", "fit", "can", "keys", "pay", "travel", "skill", "employed",
                 "job", "since", "accepted", "applied", "next_look", "refused")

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
        self.job = rnd.randrange(60, 130) if employed else 0
        self.accepted, self.applied, self.refused = None, {}, 0
        self.next_look = since + rnd.randrange(LOOK_DAYS)


class Notice:
    __slots__ = ("id", "occupation", "grade", "place", "first", "closes", "applicants",
                 "ranked", "offer", "holder", "starts", "open")

    def __init__(self, number: int, rnd: random.Random, day: int):
        self.id = number
        self.occupation = rnd.choice(ENTRY) if rnd.random() < 0.45 else rnd.randrange(30)
        self.grade = rnd.choices((0, 1, 2), (65, 28, 7))[0]
        self.place = rnd.choices(range(PLACES), (55, 30, 15))[0]
        self.first = day
        self.advertise(day)

    def advertise(self, day: int) -> None:
        self.closes, self.applicants, self.ranked = day + OPEN_DAYS, [], []
        self.offer = self.holder = None
        self.starts, self.open = -1, True


def best_unsorted(person: Person, notices: list, limit: int = 4) -> list:
    """Every open notice is checked, one at a time."""
    can, fit, travel, pay, applied, found = (
        person.can, person.fit, person.travel, person.pay, person.applied, [])
    for n in notices:
        if can.get(n.occupation, -1) >= n.grade and n.id not in applied:
            found.append((-(fit[n.occupation] + pay * n.grade + travel[n.place]), n.id, n))
    return _top(person, found, limit)


def best_sorted(person: Person, index: dict, limit: int = 4) -> list:
    """Only the kinds of post this person could take are looked up."""
    fit, travel, pay, applied, found = (
        person.fit, person.travel, person.pay, person.applied, [])
    get = index.get
    for key in person.keys:
        kind = get(key)
        if kind:
            base = fit[key[0]] + pay * key[1]
            for n in kind:
                if n.id not in applied:
                    found.append((-(base + travel[n.place]), n.id, n))
    return _top(person, found, limit)


def _top(person: Person, found: list, limit: int) -> list:
    """The best few. Equal scores are settled by a keyed draw, never by order."""
    found.sort(key=lambda row: row[0])
    if len(found) > 1 and any(found[i][0] == found[i + 1][0]
                              for i in range(min(limit, len(found) - 1))):
        found.sort(key=lambda row: (row[0], draw(SEED, person.id, "tie", row[1])))
    return [row[2] for row in found[:limit]]


def weigh(person: Person, notice: Notice, chance: float) -> tuple | None:
    """Nine factors, one keyed draw, and the three strongest reasons if they apply."""
    fit = person.fit
    parts = [(fit[(notice.occupation + k) % OCCUPATIONS] * (k + 1) // FACTORS, k)
             for k in range(FACTORS)]
    total = sum(value for value, _ in parts)
    if draw(SEED, person.id, "weigh", notice.id) >= chance:
        return None
    parts.sort(reverse=True)
    return total, parts[0][1], parts[1][1], parts[2][1]


class Market:
    """All regions for one span of days. Regions never touch each other."""

    def __init__(self, folder: pathlib.Path, regions: int, vacancies: int, rate: float,
                 ordered: bool):
        self.rnd = [random.Random(f"{SEED}:{r}") for r in range(regions)]
        self.regions, self.vacancies, self.ordered = regions, vacancies, ordered
        self.rate, self.chance, self.number, self.post = rate, rate / 2, 0, 0
        self.seekers = [[self._person(r, False, 0) for _ in range(SEEKERS)] for r in range(regions)]
        self.workers = [[self._person(r, True, 0) for _ in range(EMPLOYED)] for r in range(regions)]
        self.notices: list[list[Notice]] = [[] for _ in range(regions)]
        self.waiting: list[list[Notice]] = [[] for _ in range(regions)]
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
            "hired_employed", "refusals", "unfilled", "closed", "known"), 0)
        self.per_notice, self.searches, self.most_open, self.tied = [], [], 0, 0
        self.chosen = hashlib.blake2b(digest_size=8)

    def run(self, first: int, days: int) -> None:
        for day in range(first, first + days):
            for region in range(self.regions):
                self._open(region, day)
                self._look(region, day)
                self._hire(region, day)
            if (day + 1) % PAGE_DAYS == 0:
                self._save()
        self._save()

    def _open(self, region: int, day: int) -> None:
        rnd = self.rnd[region]
        for _ in range((day + 1) * self.vacancies // YEAR - day * self.vacancies // YEAR):
            self.post += 1
            self.notices[region].append(Notice(self.post, rnd, day))

    def _look(self, region: int, day: int) -> None:
        looking = [p for p in self.seekers[region]
                   if p.accepted is None and p.next_look <= day]
        rnd, workers = self.rnd[region], self.workers[region]
        some = (day + 1) * EMPLOYED_LOOKS // YEAR - day * EMPLOYED_LOOKS // YEAR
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
            best = [best_sorted(person, index) for person in everyone]
        else:
            best = [best_unsorted(person, notices) for person in everyone]
        middle = time.perf_counter()
        sent = []
        for person, four in zip(everyone, best):
            for place, n in enumerate(four):
                found = weigh(person, n, (self.chance if not person.employed else 0.3)
                              * KEEN[place])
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
                -p.skill[n.occupation], draw(SEED, p.id, "rank", n.id)))
            n.ranked = order
            if not self._offer(n, day):
                self._again(region, n, day)
        for n in list(self.waiting[region]):
            if n.offer and n.offer[1] <= day:
                person = n.offer[0]
                n.offer = None
                likes = 0.95 if not person.employed else 0.7
                if (person.accepted is None and n.id in person.applied
                        and draw(SEED, person.id, "answer", n.id) < likes):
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
                    SEED, n.holder.id, "withdraw", n.id) < 0.05:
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
        if person.employed:
            self.count["hired_employed"] += 1
        else:
            self.count["hired_seekers"] += 1
            self.searches.append((day - person.since, person.refused))
            self.seekers[region].remove(person)
            workers = self.workers[region]
            person.employed, person.refused = True, 0
            workers.append(person)
            workers.pop(0)  # someone retires, so the number of workers holds
            self.seekers[region].append(self._person(region, False, day))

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
             ordered: bool) -> dict:
    market = Market(folder, regions, vacancies, rate, ordered)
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
    market.run(market.day, YEAR)
    after, used = measure.system_times(), time.process_time() - used
    total = after[1] - before[1]
    background = max(0.0, 100 * (after[0] - before[0] - used) / total)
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
        "months_in_search_by_pool": round(12 * SEEKERS * regions / count["hired_seekers"], 1),
        "months_in_search_median": round(statistics.median(waits) / 30.4, 1),
        "months_in_search_mean": round(statistics.mean(waits) / 30.4, 1),
        "searches_over_a_year_percent": round(100 * sum(w > 365 for w in waits) / len(waits), 1),
        "most_open": market.most_open, "choices": market.chosen.hexdigest(), **count}
    market.db.close()
    return result


def search(out: pathlib.Path, regions: int = 20, runs: int = 3,
           rates: tuple = (1, 2, 4), notices: tuple = (300, 600)) -> None:
    print(json.dumps(m2a_report.power()), flush=True)
    for vacancies in notices:
        for rate in rates:
            rows: dict[bool, list] = {False: [], True: []}
            for _ in range(runs):
                for ordered in (False, True):
                    rows[ordered].append(one_year(out, regions, vacancies, rate, ordered))
            same = len({row["choices"] for part in rows.values() for row in part}) == 1
            shown = rows[True][0]
            print(f"## {vacancies * 30 / 365:.0f} notices, {rate} applications a look: "
                  f"same choices = {same}")
            for ordered, part in rows.items():
                print("sorted  " if ordered else "unsorted", json.dumps({
                    key: [row["seconds"][key] for row in part] for key in part[0]["seconds"]}
                    | {"total": [row["total"] for row in part],
                       "background": [row["background"] for row in part]}))
            print(json.dumps({k: v for k, v in shown.items() if k not in (
                "seconds", "total", "background", "choices")}), flush=True)


def _outcome(job: tuple) -> tuple:
    folder, vacancies, rate, ordered = job
    folder = pathlib.Path(folder) / f"{vacancies}-{rate}-{ordered}"
    folder.mkdir(exist_ok=True)
    return one_year(folder, 20, vacancies, rate, ordered)


def outcomes(out: pathlib.Path) -> None:
    jobs = [(str(out), v, r, o) for v in (300, 600) for r in (1, 2, 4) for o in (False, True)]
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        found = list(pool.map(_outcome, jobs))
    for job, plain, ordered in zip(jobs[::2], found[::2], found[1::2]):
        untimed = [{k: v for k, v in row.items() if k not in ("seconds", "total", "background")}
                   for row in (plain, ordered)]
        print(f"## {job[1] * 30 / 365:.0f} notices, {job[2]} a look: same = "
              f"{untimed[0] == untimed[1]}\n{json.dumps(untimed[1])}")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("timers", "search", "outcomes", "probe"):
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[2]).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "timers":
        timers(folder)
    elif sys.argv[1] == "search":
        search(folder)
    elif sys.argv[1] == "outcomes":
        outcomes(folder)
    else:
        search(folder, regions=2, runs=1, rates=(1,), notices=(300,))
