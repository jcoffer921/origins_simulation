"""Thefts at work (J2a.2a), for review. Nothing here changes a world that anybody plays.

Usage: py -3.14 tools/theft_report.py TASK OUT_DIR

worlds    Seeds 31 to 33 and 101 to 120 over ten years, with the chance in config/prototype-values.json and with a chance
          of 100%: thefts and provable cases a year, reasons, places, people on duty, repeat thieves. Every case is also
          solved by trying every story. Ends with an error if one has another answer. About a minute.
kinds     Step K1: how varied the cases are, in the same worlds, before its rules and with them. Every provable case is solved
          by trying every story here too. About a minute.
read      Ten thefts to read: the newest one of the first ten of seeds 101 and up that have any, with the usual
          settings. Nobody chose them. Writes thefts.html.
timed     Seconds and megabytes a year at 2,000 people, with and without thefts, one at a time.
"""
import collections
import concurrent.futures
import contextlib
import dataclasses
import functools
import itertools
import json
import pathlib
import random
import re
import statistics
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src")]

from origin.config import default_config  # noqa: E402
from origin.engine import theft, theft_proof, versions  # noqa: E402
from origin.engine.clock import DAY, YEAR  # noqa: E402
from origin.engine.population import check_invariants  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.knowledge import developer  # noqa: E402
from origin.knowledge.player import PlayerView  # noqa: E402
from origin.store.db import discard, open_save  # noqa: E402
from origin.web import pages  # noqa: E402
from origin.world.region import create_world  # noqa: E402

OUTSIDE = theft.PARTS.index("outside")
SEEDS, YEARS, AT_ONCE = (31, 32, 33, *range(101, 121)), 10, 16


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


def tried_with_two(case, accused: int) -> bool:
    """The same for worlds with harmless lies: whether `accused` can be the thief, alone or with one innocent person who lied about a
    quarter that they spent outside. It uses everything that can be asked, and shares nothing with the checker in the engine."""
    people, start, end = list(case.paths), case.window[0] + 1, case.window[1]
    talk = [who for who in people if who not in case.silent]
    heard = {(who, at): says(case.paths, who, at) for who in talk for at in range(4)}
    for who, story in case.stories.items():
        heard[who, story.quarter] = story.claimed, frozenset()

    def clash(one, other, at) -> bool:
        return (heard[one, at][0] == heard[other, at][0]) != (one in heard[other, at][1]) or (heard[one, at][0] == heard[other, at][0]) != (other in heard[one, at][1])

    gave_in = {who: story for who, story in case.stories.items() if story.admits and any(clash(who, other, story.quarter) for other in talk if other != who)}

    @functools.cache
    def fits(at: int, thief: int | None, liar: int | None) -> bool:
        known = {who: heard[who, at][0] for who in talk if who not in (thief, liar)}
        if thief is not None:
            if (thief, at) in heard and heard[thief, at][0] == case.kept:
                return False
            known[thief] = case.kept
        if liar is not None:
            known[liar] = OUTSIDE
        rest = [who for who in people if who not in known]
        for parts in itertools.product(range(5), repeat=len(rest)):
            stood = {who: {at: part} for who, part in (known | dict(zip(rest, parts))).items()}
            if thief is not None and sum(where[at] == case.kept for where in stood.values()) > 1:
                continue
            if all(says(stood, who, at) == heard[who, at] for who in talk if who not in (thief, liar)) and (
                    liar not in gave_in or says(stood, liar, at) == gave_in[liar].then):
                return True
        return False

    def returned() -> bool:
        if case.back is None:
            return True
        there, quiet = case.back.paths, case.back.quiet
        if accused not in there:
            return accused in case.silent
        rest = [who for who in there if who in quiet and who != accused]
        for at in range(max(0, case.back.window[0] + 1), min(4, case.back.window[1])):
            for parts in itertools.product(range(5), repeat=len(rest)):
                stood = {who: {at: there[who][at]} for who in there if who not in quiet} | {who: {at: part} for who, part in zip(rest, parts)}
                stood[accused] = {at: case.kept}
                if sum(where[at] == case.kept for where in stood.values()) == 1 and all(says(stood, who, at) == says(there, who, at) for who in there if who not in quiet):
                    return True
        return False

    if not returned():
        return False
    for when in range(max(0, start), min(4, end)):
        for liar, then in [(None, None), *((who, at) for who in talk if who != accused for at in range(4))]:
            if any((who, story.quarter) not in ((accused, when), (liar, then)) for who, story in gave_in.items()):
                continue
            if liar is not None and start <= then < end and not any(heard[who, then][0] == OUTSIDE and liar in heard[who, then][1]
                                                                     for who in talk if who != liar and (who, then) != (accused, when)):
                continue
            if all(fits(at, accused if at == when else None, liar if at == then else None) for at in range(4)):
                return True
    return False


def stretches(paths: dict) -> dict:
    """In how many different stretches each person spent the hour. A new room or new company begins another."""
    return {who: 1 + sum(says(paths, who, quarter) != says(paths, who, quarter - 1) for quarter in range(1, 4)) for who in paths}


def lived(job: tuple) -> dict:
    out, name, seed, changes = job
    path = pathlib.Path(out) / f"{name}-{seed}.save"
    discard(path)
    config = settings(**changes)
    create_world(path, seed=seed, config=config)
    store = open_save(path)
    advance(store, default_config(), YEARS * YEAR)
    conn = store.conn
    found = {"name": name, "seed": seed, "failed": check_invariants(store), "answers": collections.Counter(), "cases": 0, "why not": collections.Counter(),
             "noticed by kind": collections.Counter(), "cases by kind": collections.Counter(), "stretches": collections.Counter()}
    rows = conn.execute("SELECT t.id, t.thief_id, t.reason, t.thing, t.noticed, k.kind, t.kind, (SELECT COUNT(*) FROM theft_there h WHERE h.theft_id = t.id)"
                        " FROM theft t JOIN workplace_kind k USING (workplace_id)").fetchall()
    for number, _, _, _, noticed, _, what, _ in rows:
        case = theft_proof.load(conn, number)
        found["stretches"].update(stretches(case.paths).values())
        if noticed is None:
            continue
        verdict = theft_proof.judge(case)
        found["cases"] += verdict.proven
        found["noticed by kind"][theft.KINDS[what]] += 1
        found["cases by kind"][theft.KINDS[what]] += verdict.proven
        if verdict.proven:
            those = [who for who in case.paths if (tried(case, who) if case.stories is None else tried_with_two(case, who))]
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
    found = many(folder, [(name, seed, {"chance": chance}) for name, chance in (("usual", usual), ("certain", 1.0)) for seed in SEEDS])
    for name, rows in found.items():
        told(f"{name} (chance {usual if name == 'usual' else 1.0:.0%})", rows)
        for what in ("reasons", "things", "places", "on duty", "fates", "stretches", "why not", "answers"):
            total = sum((collections.Counter(row[what]) for row in rows), collections.Counter())
            print(f"  {what}: " + ", ".join(f"{key} {number}" for key, number in (sorted(total.items()) if what in ("on duty", "stretches") else total.most_common())))
        print(f"  worlds without any provable case in ten years: {sum(not row['cases'] for row in rows)} of {len(rows)}; all SOUND")


KINDS = ("innocent liar", "returned thing", "trail", "false story")


def misled(case, number: int, orders: int = 40) -> float:
    """How often the first contradiction somebody comes across is about the innocent person's story, asking in any order."""
    said, chance, wrong = theft_proof.accounts(case), random.Random(number), 0
    for _ in range(orders):
        asked = []
        for who in chance.sample(sorted(said), len(said)):
            asked.append(who)
            if len(asked) > 1 and (broken := theft_proof._broken(case, {one: said[one] for one in asked})):
                wrong += case.thief not in broken
                break
    return wrong / orders


REACTIONS = ("gives in", "stands by it", "leaves it out", "seen putting something away")


def clashes(said: dict, one: int, other: int, quarter: int) -> bool:
    """Whether the two statements about that quarter cannot both be true."""
    (mine, with_me), (theirs, with_them) = said[one][quarter], said[other][quarter]
    return (mine == theirs) != (one in with_them) or (mine == theirs) != (other in with_me)


def reacts(conn, number: int, case) -> dict[str, set]:
    """Who shows each reaction to somebody who asks everything. Honest people stand by their word too."""
    said, found = theft_proof.accounts(case), {what: set() for what in REACTIONS}
    for one in said:
        if any(clashes(said, one, other, quarter) for other in said if other != one for quarter in range(4)):
            found["gives in" if one in case.stories and case.stories[one].admits else "stands by it"].add(one)
    found["leaves it out"] = {who for who, in conn.execute("SELECT npc_id FROM theft_return_there WHERE theft_id = ? AND talks = ?", (number, theft.LEAVES_OUT))
                              if who in case.paths}
    found["seen putting something away"] = {who for who, witness in [
        *conn.execute("SELECT npc_id, witness_id FROM theft_stored WHERE theft_id = ?", (number,)),
        *((case.thief, witness) for witness, in conn.execute("SELECT witness_id FROM theft_fate WHERE theft_id = ? AND what = ?", (number, theft.HIDDEN)))]
        if witness in said}
    return found


def varied(job: tuple) -> dict:
    """One world: what its provable cases are like."""
    out, name, seed, changes = job
    path = pathlib.Path(out) / f"{name}-{seed}.save"
    discard(path)
    config = default_config()
    rules = json.loads((ROOT / "tools/diner_case/theft.json").read_text("utf-8")) if changes.pop("before", False) else config.work["theft"]
    create_world(path, seed=seed, config=dataclasses.replace(config, work=config.work | {"theft": rules | changes}))
    found = collections.Counter()
    with contextlib.closing(open_save(path)) as store:
        advance(store, config, YEARS * YEAR)
        find = store.conn.execute
        for number, thief, noticed in find("SELECT id, thief_id, noticed FROM theft").fetchall():
            case = theft_proof.load(store.conn, number)
            found["thefts"] += 1
            stories = case.stories or {}
            other = next((who for who in stories if who != thief), None)
            found["with a harmless lie"] += other is not None
            stored = find("SELECT witness_id FROM theft_stored WHERE theft_id = ?", (number,)).fetchall()
            hidden = find("SELECT witness_id FROM theft_fate WHERE theft_id = ? AND what = ? AND witness_id IS NOT NULL", (number, theft.HIDDEN)).fetchall()
            talks = [who for who in case.paths if who not in case.silent]
            found["seen: thief"] += any(who in talks for who, in hidden)
            found["seen: innocent"] += any(who in talks for who, in stored)
            if noticed is None:
                continue
            verdict = theft_proof.judge(case)
            found["noticed"] += 1
            found["noticed, with a harmless lie"] += other is not None
            if other is not None and other in verdict.broken:
                found["noticed, harmless lie shows"] += 1
            if other is not None and not verdict.proven:
                found["lost with a harmless lie"] += 1
            for who in verdict.broken:
                found[("gives in: " if stories[who].admits else "stands by it: ") + ("thief" if who == thief else "innocent")] += 1
            if not verdict.proven:
                continue
            found["cases"] += 1
            if not verdict.traced:
                check = tried if case.stories is None else tried_with_two
                found["WRONG"] += [who for who in case.paths if check(case, who)] != [thief]
            liar, back = other is not None and other in verdict.broken, case.back is not None
            has = {"innocent liar": liar, "returned thing": back, "trail": verdict.traced, "false story": not (liar or back or verdict.traced)}
            for kind in KINDS:
                found[f"has: {kind}"] += has[kind]
            found["kind: " + next(kind for kind in KINDS if has[kind])] += 1
            found["a harmless lie in it"] += other is not None
            found["proven only by what follows"] += not verdict.traced and verdict.questions > len(case.paths)
            found["needs the trail"] += verdict.traced and theft_proof.judge(case._replace(told=None)).proven is False
            found["misled"] += misled(case, number) if other is not None else 0
            found["questions"] += verdict.questions
            for what, those in (reacts(store.conn, number, case) if case.stories is not None else {}).items():
                if those:  # somebody who names one of them at random, and somebody who names anybody at all
                    found[f"{what}: cases"] += 1
                    found[f"{what}: right"] += (thief in those) / len(those)
                    found[f"{what}: by chance"] += 1 / len(case.paths)
                    found[f"{what}: people"] += len(those)
                    found[f"{what}: thieves"] += thief in those
            found["Q1"] += len(case.paths)
            found["Q1, nothing"] += len(case.silent)
            tells = {who for who, in (*stored, *hidden) if who in talks} | ({case.told[0]} & set(talks) if case.told else set())
            found["Q2"] += len(case.paths)
            found["Q2, nothing"] += len(case.paths) - len(tells)
            if back:
                there = {*case.paths, *case.back.paths}
                found["Q5"] += len(there)
                found["Q5, nothing"] += sum(who in case.back.quiet or who not in case.back.paths and who in case.silent for who in there)
    discard(path)
    return {"name": name, "seed": seed, "found": found}


def kinds(folder: pathlib.Path) -> None:
    ways = {"before K1": {"before": True}, "now": {}, "before K1, certain": {"before": True, "chance": 1.0}, "now, certain": {"chance": 1.0}}
    total = {name: collections.Counter() for name in ways}
    with concurrent.futures.ProcessPoolExecutor(AT_ONCE) as pool:
        for row in pool.map(varied, [(str(folder), name, seed, dict(changes)) for name, changes in ways.items() for seed in SEEDS]):
            total[row["name"]].update(row["found"])
    for name, found in total.items():
        cases, years = max(1, found["cases"]), YEARS * len(SEEDS)

        def share(what: str, of: float) -> str:
            return f"{100 * found[what] / max(1, of):.0f}%"

        print(f"{name}: {found['thefts']} thefts, {found['noticed']} noticed, {found['cases']} provable, {found['cases'] / years:.2f} a year"
              + (f"  WRONG ANSWERS: {found['WRONG']}" if found["WRONG"] else ""))
        print("  solved as: " + ", ".join(f"{kind} {share(f'kind: {kind}', cases)} (in {share(f'has: {kind}', cases)})" for kind in KINDS))
        print(f"  harmless lie in {share('with a harmless lie', found['thefts'])} of thefts, {share('noticed, with a harmless lie', found['noticed'])} of noticed, "
              f"{share('a harmless lie in it', cases)} of provable; it shows in {found['noticed, harmless lie shows']} noticed; {found['lost with a harmless lie']} of them not provable")
        print(f"  first contradiction misleads: {share('misled', cases)}; needs what follows: {share('proven only by what follows', cases)}; needs the trail: {share('needs the trail', cases)}; "
              f"questions in the middle {found['questions'] / cases:.1f}")
        asked = sum(found[f"Q{n}"] for n in (1, 2, 5))
        print("  tells nothing new: " + ", ".join(f"Q{n} {share(f'Q{n}, nothing', found[f'Q{n}'])}" for n in (1, 2, 5)) + f", all {100 * sum(found[f'Q{n}, nothing'] for n in (1, 2, 5)) / max(1, asked):.0f}%, "
              f"without Q2 {100 * (found['Q1, nothing'] + found['Q5, nothing']) / max(1, found['Q1'] + found['Q5']):.0f}%")
        print("  the thief among whoever " + ", ".join(f"{what}: {100 * found[f'{what}: thief'] / max(1, found[f'{what}: thief'] + found[f'{what}: innocent']):.0f}% of {found[f'{what}: thief'] + found[f'{what}: innocent']}"
                                                         for what in ("gives in", "stands by it", "seen")))
        print("  naming by reaction alone: " + ", ".join(f"{what} {share(f'{what}: right', found[f'{what}: cases'])} (by chance {share(f'{what}: by chance', found[f'{what}: cases'])}, in "
                                                         f"{found[f'{what}: cases']} cases)" for what in REACTIONS), flush=True)
    if any(found["WRONG"] for found in total.values()):
        raise SystemExit("a case has another answer")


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
    {"worlds": worlds, "kinds": kinds, "read": read, "timed": timed}[sys.argv[1]](out)
