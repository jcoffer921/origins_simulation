"""Thefts at work (J2a.2a), for review. Nothing here changes a world that anybody plays.

Usage: py -3.14 tools/theft_report.py TASK OUT_DIR

worlds    Seeds 31 to 33 and 101 to 120 over ten years, with the chance in config/prototype-values.json and with a chance
          of 100%: thefts and provable cases a year, reasons, places, people on duty, repeat thieves. Every case is also
          solved by trying every story. Ends with an error if one has another answer. About a minute.
options   What gives more cases: more places, more occasions, or both, in six seeds. EXPERIMENTS: none of them is in the
          game. About a minute.
read      Ten thefts to read: the newest one of the first ten of seeds 101 and up that have any, with the usual
          settings. Nobody chose them. Writes thefts.html.
timed     Seconds and megabytes a year at 2,000 people, with and without thefts, one at a time.
"""
import collections
import concurrent.futures
import contextlib
import dataclasses
import itertools
import json
import pathlib
import re
import statistics
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src")]

from origin.config import default_config  # noqa: E402
from origin.engine import theft, theft_proof, versions  # noqa: E402
from origin.engine.clock import DAY, YEAR  # noqa: E402
from origin.engine.occupations import OCCUPATIONS  # noqa: E402
from origin.engine.population import check_invariants  # noqa: E402
from origin.engine.rng import draw  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.knowledge import developer  # noqa: E402
from origin.knowledge.player import PlayerView  # noqa: E402
from origin.store.db import discard, open_save  # noqa: E402
from origin.web import pages  # noqa: E402
from origin.world.region import create_world  # noqa: E402

SEEDS, YEARS, AT_ONCE = (31, 32, 33, *range(101, 121)), 10, 16
SHOPS = ("pharmacy", "grocery", "hardware store", "clothing store", "convenience store", "general store", "farm supply", "garage",
         "tractor repair", "crop farm", "livestock farm")


def settings(**changes):
    """The usual settings with other values for thefts, or without any if `changes` says off."""
    config = default_config()
    work = dict(config.work)
    if changes.pop("off", False):
        del work["theft"]
    else:
        work["theft"] = work["theft"] | changes
    return dataclasses.replace(config, work=work)


def says(paths: dict, who: int, quarter: int) -> tuple:
    return paths[who][quarter], frozenset(other for other in paths if other != who and paths[other][quarter] == paths[who][quarter])


def tried(case, accused: int) -> bool:
    """Whether some way of standing about gives exactly what was said, if `accused` is the one who lied. It tries every way,
    and shares nothing with the checker in the engine."""
    heard = {(who, quarter): (case.claimed, frozenset()) if (who, quarter) == (case.thief, case.taken) else says(case.paths, who, quarter)
             for who in case.paths if who not in case.silent for quarter in range(4)}

    def fits(quarter: int, lying: bool) -> bool:
        known = {who: heard[who, quarter][0] for who in case.paths if (who, quarter) in heard}
        if lying:
            if known.get(accused) == case.kept:
                return False
            known[accused] = case.kept
        rest = [who for who in case.paths if who not in known]
        for parts in itertools.product(range(5), repeat=len(rest)):
            stood = {who: {quarter: part} for who, part in (known | dict(zip(rest, parts))).items()}
            if lying and any(where[quarter] == case.kept for who, where in stood.items() if who != accused):
                continue
            if all(says(stood, who, quarter) == heard[who, quarter] for who in known
                   if (who, quarter) in heard and not (lying and who == accused)):
                return True
        return False

    return any(fits(at, True) and all(fits(other, False) for other in range(4) if other != at)
               for at in range(4) if case.window[0] < at < case.window[1])


def monthly(rules: dict):
    """EXPERIMENT: everybody who works at one of the places thinks of it once in 30 days, instead of only in the free moments
    they have. Gives the step the other occasions."""
    last, places = [0], frozenset(rules["places"])

    def thoughts(step) -> list[tuple]:
        since, last[0], found = last[0], step.until, []
        social = step.store.social
        if social is None:
            return found
        for who, in step.conn.execute("SELECT DISTINCT j.npc_id FROM job j JOIN workplace_kind k ON k.workplace_id = j.workplace_id"
                                      " WHERE j.ended IS NULL").fetchall():
            for month in range(max(0, since // (30 * DAY) - 1), step.until // (30 * DAY) + 1):
                at = (month * 30 + who % 30) * DAY + who % DAY
                if since < at <= step.until and social.kinds.kinds.get(social.memory.job(who, at)) in places \
                        and draw(step.seed, who, "theft", 10**6 + month) < 3 * rules["chance"]:
                    found.append((at, who, 10**6 + month))
        return found
    return thoughts


def lived(job: tuple) -> dict:
    out, name, seed, changes, often, solve = job
    path = pathlib.Path(out) / f"{name}-{seed}.save"
    discard(path)
    config = settings(**changes)
    create_world(path, seed=seed, config=config)
    usual = theft._Step._thoughts
    if often:
        theft._Step._thoughts = monthly(config.work["theft"])
    try:
        store = open_save(path)
        advance(store, default_config(), YEARS * YEAR)
    finally:
        theft._Step._thoughts = usual
    conn = store.conn
    found = {"name": name, "seed": seed, "failed": check_invariants(store), "answers": collections.Counter(), "cases": 0, "why not": collections.Counter(),
             "noticed by kind": collections.Counter(), "cases by kind": collections.Counter()}
    rows = conn.execute("SELECT t.id, t.thief_id, t.reason, t.thing, t.noticed, k.kind, t.kind, (SELECT COUNT(*) FROM theft_there h WHERE h.theft_id = t.id)"
                        " FROM theft t JOIN workplace_kind k USING (workplace_id)").fetchall()
    for number, _, _, _, noticed, _, what, _ in rows:
        if noticed is None:
            continue
        case = theft_proof.load(conn, number)
        verdict = theft_proof.judge(case)
        found["cases"] += verdict.proven
        found["noticed by kind"][theft.KINDS[what]] += 1
        found["cases by kind"][theft.KINDS[what]] += verdict.proven
        if verdict.proven and solve:
            those = [who for who in case.paths if tried(case, who)]
            if verdict.traced:  # somebody saw the thing itself with the thief. That decides between those whom the accounts leave
                found["answers"]["one, by the thing" if case.thief in those else "WRONG"] += 1
            else:
                found["answers"]["one" if those == [case.thief] else "WRONG"] += 1
        elif not verdict.proven:
            found["why not"]["nobody contradicts the thief" if not verdict.breaks else "it could be somebody else"] += 1
    found |= {"thefts": len(rows), "noticed": sum(row[4] is not None for row in rows),
              "reasons": collections.Counter(theft.REASONS[row[2]] for row in rows), "things": collections.Counter(theft.THINGS[row[3]] for row in rows),
              "places": collections.Counter(row[5] for row in rows), "on duty": collections.Counter(row[7] for row in rows), "kinds": collections.Counter(theft.KINDS[row[6]] for row in rows),
              "again": len(rows) - len({row[1] for row in rows}),
              "fates": collections.Counter(theft.FATES[what] for what, in conn.execute(
                  "SELECT what FROM theft_fate f WHERE number = (SELECT MAX(number) FROM theft_fate g WHERE g.theft_id = f.theft_id)"))}
    store.close()
    discard(path)
    return found


def told(name: str, rows: list[dict]) -> None:
    years = YEARS * len(rows)
    each = {what: [row[what] / YEARS for row in rows] for what in ("thefts", "noticed", "cases")}
    share = 100 * sum(row["cases"] for row in rows) / max(1, sum(row["noticed"] for row in rows))
    print(f"{name:52} a year: {statistics.mean(each['thefts']):.2f} thefts, {statistics.mean(each['noticed']):.2f} noticed, "
          f"{statistics.mean(each['cases']):.2f} provable cases ({min(each['cases']):.1f} to {max(each['cases']):.1f}); {share:.0f}% of the noticed "
          f"ones provable; {sum(row['again'] for row in rows)} thefts in {years} years by somebody who had done it before")
    total = {what: sum((collections.Counter(row[what]) for row in rows), collections.Counter()) for what in ("kinds", "noticed by kind", "cases by kind")}
    print(f"  {total['kinds']['item'] / max(1, total['kinds']['money']):.1f} items for each money theft; provable: " + ", ".join(
        f"{kind} {100 * total['cases by kind'][kind] / max(1, total['noticed by kind'][kind]):.0f}% of {total['noticed by kind'][kind]}" for kind in theft.KINDS))


def many(folder: pathlib.Path, jobs: list[tuple]) -> dict[str, list[dict]]:
    found = collections.defaultdict(list)
    with concurrent.futures.ProcessPoolExecutor(AT_ONCE) as pool:
        for row in pool.map(lived, [(str(folder), *job) for job in jobs]):
            found[row["name"]].append(row)
    if faults := [f"{row['name']}, seed {row['seed']}: {row['failed'] or 'a case with another answer'}" for rows in found.values() for row in rows
                  if row["failed"] or row["answers"]["WRONG"]]:
        raise SystemExit("\n".join(faults))
    return found


def worlds(folder: pathlib.Path) -> None:
    usual = default_config().work["theft"]["chance"]
    found = many(folder, [(name, seed, {"chance": chance}, False, True) for name, chance in (("usual", usual), ("certain", 1.0)) for seed in SEEDS])
    for name, rows in found.items():
        told(f"{name} (chance {usual if name == 'usual' else 1.0:.0%})", rows)
        for what in ("reasons", "things", "places", "on duty", "fates", "why not", "answers"):
            total = sum((collections.Counter(row[what]) for row in rows), collections.Counter())
            print(f"  {what}: " + ", ".join(f"{key} {number}" for key, number in (sorted(total.items()) if what == "on duty" else total.most_common())))
        print(f"  worlds without any provable case in ten years: {sum(not row['cases'] for row in rows)} of {len(rows)}; all SOUND")


def options(folder: pathlib.Path) -> None:
    rules = default_config().work["theft"]
    # A guess for shops, good enough to count with: nobody has thought about their rooms yet.
    parts = {one.name: {"front": 5, "storeroom": 2, "office": 1, "kitchen": 0.5, "outside": 1} for one in OCCUPATIONS.values()} | rules["parts"]
    more = {"places": [*rules["places"], *SHOPS], "parts": parts}
    kinds = default_config().work["places"]["kinds"]
    every = more | {"places": list(kinds)}
    cases = [(f"{where}, {'every month' if often else 'free moments'}, chance {chance:.0%}", changes | {"chance": chance}, often)
             for where, changes in (("the eight places", {}), ("with shops, garages and farms", more), ("every workplace", every))
             for often, chances in ((False, (.3, 1.0)), (True, (.05, .1, .3))) for chance in chances if not (often and where == "every workplace")]
    found = many(folder, [(name.replace("%", ""), seed, changes, often, False) for name, changes, often in cases for seed in SEEDS[:6]])
    for name, _, _ in cases:
        told(name, found[name.replace("%", "")])


def _newest(job: tuple) -> dict | None:
    out, seed = job
    path = pathlib.Path(out) / f"read-{seed}.save"
    discard(path)
    create_world(path, seed=seed)
    store = open_save(path)
    advance(store, default_config(), YEARS * YEAR)
    data = developer.thefts(PlayerView(store.conn), 1)
    store.close()
    discard(path)
    return data["thefts"][0] | {"seed": seed} if data["thefts"] else None


def read(folder: pathlib.Path) -> None:
    with concurrent.futures.ProcessPoolExecutor(AT_ONCE) as pool:
        some = [one for one in pool.map(_newest, [(str(folder), seed) for seed in range(101, 117)]) if one][:10]
    for one in some:
        one["place"] += f" (seed {one['seed']})"
    page = pages.developer_thefts("EXAMPLE", {"number": len(some), "thefts": some})
    page = re.sub(r"<a [^>]*>(.*?)</a>", r"\1", page)  # there is no world behind this file to open
    page = page.replace(f"{len(some)} so far. The newest {len(some)} are here.", f"The newest theft of each of {len(some)} worlds. Nobody chose them.")
    page = page.replace("</head>", "<style>body{font:16px/1.45 system-ui,sans-serif;max-width:62rem;margin:2rem auto;padding:0 1rem}section{border-top:"
                        "1px solid #bbb;margin-top:2rem}dl{display:grid;grid-template-columns:11rem 1fr;gap:.2rem 1rem}dt{font-weight:600}dd{margin:0}"
                        "table{border-collapse:collapse;margin-top:1rem}caption{text-align:left;font-weight:600}td,th{border:1px solid #ccc;padding:.25rem"
                        " .6rem;text-align:left}</style></head>", 1)
    (folder / "thefts.html").write_text(page, "utf-8")
    (folder / "thefts.json").write_text(json.dumps(some, indent=1), "utf-8")
    print(f"{len(some)} thefts from seeds {', '.join(str(one['seed']) for one in some)}: {folder / 'thefts.html'}")


def timed(folder: pathlib.Path) -> None:
    print(versions.start())
    for name, changes in (("without", {"off": True}), ("with", {}), ("with, chance 100%", {"chance": 1.0})) * 2:
        taken, grown = [], []
        for seed in (31, 32, 33):
            path = folder / f"timed-{seed}.save"
            discard(path)
            create_world(path, seed=seed, config=settings(**changes))
            size = path.stat().st_size
            with contextlib.closing(open_save(path)) as store:
                start = time.perf_counter()
                advance(store, default_config(), YEARS * YEAR)
                taken.append((time.perf_counter() - start) / YEARS)
            grown.append((path.stat().st_size - size) / 1e6 / YEARS)
        print(f"{name:20} {statistics.median(taken):.4f} s a year in the middle, {statistics.mean(grown):.3f} MB a year", [round(one, 4) for one in taken], flush=True)


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    {"worlds": worlds, "options": options, "read": read, "timed": timed}[sys.argv[1]](out)
