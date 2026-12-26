"""Working lives before 2026, from the generator the game uses (src/origin/world/lives.py).

Usage: py -3.14 tools/m2b_lives.py rates|total|samples

rates    Generates 200,000 adults and compares them with published figures.
total    Why more people changed employer in a year than direct moves and re-employment add to.
samples  Five people from a real test world, exactly as the player and developer views show them.
"""
import collections
import concurrent.futures
import pathlib
import sys
import tempfile
import types

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from origin.config import load_config  # noqa: E402
from origin.engine.clock import YEAR as SECONDS  # noqa: E402
from origin.engine.rng import draw  # noqa: E402
from origin.knowledge import developer, player  # noqa: E402
from origin.world import lives, region, working  # noqa: E402

SEED, START, YEAR, NEVER = 2026, 0, 365.25, 10**9
RATES = load_config().work


class Life:
    """One generated life, with open ends as a day that never comes."""

    def __init__(self, life: lives.Life):
        self.made, self.born, self.school_end = life, life.born, life.school_end
        self.trained, self.jobs = life.training, life.jobs
        self.searches = [(a, NEVER if b is None else b, result) for a, b, result in life.searches]
        self.retired = bool(life.retired)

    def job_on(self, day: int):
        return next((j for j in self.jobs if j.start <= day < end(j)), None)

    def looking_on(self, day: int) -> bool:
        return any(start <= day < stop for start, stop, _ in self.searches)


def end(job) -> int:
    return NEVER if job.end is None else job.end


def places() -> lives.Places:
    """The test region's settlements and workplaces, without a save."""
    nowhere = types.SimpleNamespace(seed=SEED, conn=types.SimpleNamespace(
        executemany=lambda *_: None))
    return working.Economy(nowhere, load_config(), [
        (number, 1, name, people, region.SECTORS_FOUND[name])
        for number, (name, people) in enumerate(region.SETTLEMENTS, 1)]).places


# ---------------------------------------------------------------- comparison

# Neither working nor looking, percent: United States 2025, BLS table 3.
OUTSIDE = {(18, 25): 34.8, (25, 35): 16.4, (35, 45): 15.6, (45, 55): 17.5, (55, 60): 25.0,
           (60, 65): 41.3, (65, 70): 66.7, (70, 75): 81.2}
PEOPLE, PARTS = 200_000, 8


def everyone(job: tuple[int, int]) -> list[Life]:
    """Birth dates spread evenly over the ages 18 to 87, homes by the settlements' sizes."""
    (first, count), found, where = job, [], places()
    for n in range(first, first + count):
        home = lives._weighted([(number, size) for number, (_, size) in enumerate(
            region.SETTLEMENTS, 1)], draw(SEED, n, "tool:home", 0))
        born = START - int((18 + 70 * draw(SEED, n, "tool:born", 0)) * YEAR)
        found.append(Life(lives.live(SEED, n, born, home, where, RATES)))
    return found


def tally(job: tuple[int, int]) -> collections.Counter:
    found: collections.Counter = collections.Counter()
    last = START - 365
    for life in everyone(job):
        for problem in lives.problems(life.made):
            found[problem] += 1
        age, now = (START - life.born) / YEAR, START - 1
        job_now, looking = life.job_on(now), life.looking_on(now)
        band = next((b for b in OUTSIDE if b[0] <= age < b[1]), None)
        if band:
            found["people", band] += 1
            found["outside", band] += not (job_now or looking)
            found["looking", band] += looking
            found["never", band] += not life.jobs
        if 55 <= age < 65 and not (job_now or looking):
            found["out 55-64"] += 1
            found["retired 55-64"] += life.retired
        if 50 <= age < 65 and not (job_now or looking) and life.jobs:
            years = (START - end(life.jobs[-1])) / YEAR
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
            gap = following.start - end(j) if following else NEVER
            if last <= end(j) < START:
                found["end", j.why] += 1
                found["end", band, j.why] += 1
                found["lost, no gap"] += j.why == "lost" and gap == 0
            if j.why in ("lost", "left") and gap and last - 5 * 365 <= end(j) < last - 4 * 365:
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
        for begun, ended, result in life.searches:
            found["started looking"] += begun >= last
            if last <= ended < START:
                found["search", result] += 1
                found["search days"] += ended - begun
            if begun >= last and not any(j.end == begun for j in life.jobs) and (
                    begun not in (life.school_end, life.trained and life.trained[2],
                              lives.first_working_day(life.born))):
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
    print("impossible lives:", {k: v for k, v in found.items() if k in PROBLEMS} or "none")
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
    ended = found["search", "hired"] + found["search", "stopped"]
    per = 52_000 / everyone_  # people aged 18 to 64 at 100,000
    print("searches:", {"mean months": round(found["search days"] / ended / 30.4, 1),
                        "given up": percent(found["search", "stopped"], ended),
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


def _changes(job: tuple[int, int]) -> collections.Counter:
    """Each change of employer in the last generated year, by people aged 18 to 64 today."""
    found: collections.Counter = collections.Counter()
    last = START - 365
    for life in everyone(job):
        if not 18 <= (START - life.born) / YEAR < 65:
            continue
        found["employed in the middle"] += life.job_on(START - 183) is not None
        now = life.job_on(START - 1)
        found["employed at the end"] += now is not None
        ways = []
        for before, after in zip(life.jobs, life.jobs[1:]):
            if after.start >= last and before.end >= last:
                ways.append("direct" if before.why == "moved" else "lost, next job at once"
                            if before.end == after.start else "back after a gap")
        for way in ways:
            found["event", way] += 1
        if ways:
            found["people"] += 1
            found["again"] += len(ways) - 1
            found["no longer employed"] += now is None
            if now is not None:
                found["person", ways[-1]] += 1
    return found


def total() -> None:
    """The total is counted in people, the parts in events."""
    size = PEOPLE // PARTS
    with concurrent.futures.ProcessPoolExecutor(PARTS) as pool:
        found = sum(pool.map(_changes, [(n * size, size) for n in range(PARTS)]),
                    collections.Counter())
    base = found["employed at the end"]
    share = lambda number: round(100 * number / base, 2)  # noqa: E731
    print("percent of those employed at the end of the year")
    for kind in ("event", "person"):
        ways = {way: share(found[kind, way]) for way in (
            "direct", "lost, next job at once", "back after a gap")}
        print(f"  {kind}s:", ways, "sum", round(sum(ways.values()), 2))
    print("  second and later changes by one person:", share(found["again"]))
    print("  changed, but out of work at the end:", share(found["no longer employed"]))
    print("  direct events, of those employed in mid-year:",
          round(100 * found["event", "direct"] / found["employed in the middle"], 2))


PROBLEMS = ("two jobs at once", "a job before its earliest year", "a job without its qualification",
            "a job with impossible dates", "counted as looking while employed",
            "retired and working")


# ---------------------------------------------------------------- samples

def _gap(work: dict, test) -> bool:
    return any(test(gap) for gap in work["gaps"] if gap["to"])


WANTED = {
    "A quiet career": lambda age, w: (
        45 <= age < 62 and len(w["jobs"]) == 1 and w["standing"] == "working"
        and w["jobs"][0]["from"] < "2004"),
    "Never worked": lambda age, w: 30 <= age < 60 and not w["jobs"] and not w["gaps"][0]["searches"],
    "A gap with no reason": lambda age, w: (
        28 <= age < 55 and len(w["jobs"]) in (2, 3) and w["standing"] == "working" and _gap(
            w, lambda g: g["reason"] == "not recorded" and g["searches"]
            and g["searches"][0]["from"] > g["from"] and g["from"] > w["jobs"][0]["from"])),
    "A job lost and replaced": lambda age, w: (
        28 <= age < 60 and len(w["jobs"]) == 2 and w["standing"] == "working"
        and _gap(w, lambda g: "lost job" in g["reason"])),
    "Retired": lambda age, w: (66 <= age < 78 and w["standing"] == "retired"
                               and 2 <= len(w["jobs"]) <= 3
                               and w["jobs"][-1]["ended_because"] == "retired"),
}


def samples() -> None:
    with tempfile.TemporaryDirectory() as folder:
        path = pathlib.Path(folder) / "sample.save"
        region.create_world(path, seed=SEED)
        conn = player.open_read(path)
        view = player.PlayerView(conn)
        people = conn.execute("SELECT id, birth_time FROM npc WHERE death_time IS NULL"
                              " ORDER BY id").fetchall()
        for title, wanted in WANTED.items():
            who, work = next((i, w) for i, born in people if -born / SECONDS >= 18
                             if wanted(-born / SECONDS, w := developer.work(conn, i)))
            facts = view.profile(who)
            print(f"\n### {title}: {facts['name']}, aged {facts['age']}\n\n```text\nPLAYER")
            print(f"   Job: {facts['job']}. School: {facts['school']}")
            for item in view.timeline(who):
                if item["kind"] not in ("birth", "partnership", "death", "move"):
                    text = item["kind"].replace("_", " ").capitalize()
                    print("  ", item["date"], text + (f": {item['detail']}" if item["detail"] else "")
                          + (f". {item['reason']}" if item["reason"] else ""))
            print("DEVELOPER adds")
            for job in work["jobs"]:
                why = {"left": "left, reason not recorded", "lost": "job lost, cause not recorded",
                       "moved": "moved straight to the next employer", "retired": "retired",
                       None: "present job"}[job["ended_because"]]
                print("  ", job["from"], f"job, to {job['to'] or 'now'}: {why}")
            for gap in work["gaps"]:
                looked = "; ".join(f"looking {s['from']} to {s['to'] or 'now'}, "
                                   f"{s['result'] or 'still looking'}" for s in gap["searches"])
                print("  ", gap["from"], f"no job, to {gap['to'] or 'now'}; reason: {gap['reason']}; "
                      + (f"{looked}; " if looked else "") + f"other searching: "
                      f"{gap['other_searching']}")
            print("```")
        conn.close()


if __name__ == "__main__":
    tasks = {"rates": rates, "total": total, "samples": samples}
    if len(sys.argv) != 2 or sys.argv[1] not in tasks:
        raise SystemExit(__doc__)
    tasks[sys.argv[1]]()
