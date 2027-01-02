"""Friends, as the engine makes them (step 3 of the friends plan).

Usage: py -3.14 tools/friends_report.py counts | meetings | timed | cost | large | lives | changed <folder> [SEED]

counts    Six worlds of 2,000 people for ten years: how much happens beside what the plan expected, and how many
          adults have no friend.
meetings  Help and arguments at meetings (2027-01-02): before, the first trial, and now that friends may make up first. Six
          worlds for ten years and world 21 for 30.
          Arguments between friends, and how many of those friendships go on.
timed     What friends cost a year at 2,000 people, in both versions: worlds 21 and 22, three runs each, with and
          without in turn, between two M1 references.
cost      The same for help and arguments at meetings: with friends either way, before and after.
large     A first measurement at 100,000 people: one year with and without, in both versions, one run each.
lives     Three friendships of world 2612 with every saved reason.
changed   One more, in which a quarrel at a meeting changed something later, and one in which they made up.

Two people are FRIENDS here if each of them counts the other as one: affection of 60 and knowing each other 50. It is looked
at once a year. A friendship ENDED BY FALLING OUT if the two argued in the year in which it ended, and DRIFTED APART if not.

An argument is BETWEEN FRIENDS if both counted each other as one just before it. The friendship SURVIVED it if they still do at
the first look at least a year later, and then at least five. They are looked at four times a year for that.

The rule for the three lives, written before the first world was looked at. World 2612, ten years. Of two people who were
both grown and friends when the world began, and who met regularly then, the first two by their numbers of whom this is true:
LASTED: they are friends at every look, and still meet regularly in the end.
FADED: they are friends no more in the end, and no argument between them is saved.
CHANGED (written on 2027-01-02 before any was looked at): at a meeting the two argued, one of them stopped coming because of
it, and later the other asked why.
MADE UP (written on 2027-01-02 before any was looked at): one of them apologized at a meeting for a quarrel between the two, the
other accepted it, and they are friends and meet regularly in the end.
BROKE: one of them stopped coming because of a quarrel between the two, and they are friends no more in the end.
"""
import collections
import concurrent.futures
import dataclasses
import functools
import json
import os
import pathlib
import shutil
import statistics
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

from origin.config import default_config  # noqa: E402
from origin.engine import calendar, friends, social, versions  # noqa: E402
from origin.engine.clock import YEAR  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.store import encounters  # noqa: E402
from origin.store.db import create_save, discard, open_save  # noqa: E402
from origin.world import lines  # noqa: E402
from origin.world.region import create_world  # noqa: E402

SEEDS, YEARS, CHOSEN = (21, 22, 23, 24, 25, 26), 10, 2612
ACT = {act: number for number, act in enumerate(lines.ACTS)}


def settings(with_friends: bool = True):
    config = default_config()
    return config if with_friends else dataclasses.replace(
        config, social={name: value for name, value in config.social.items() if name != "friends"})


def only_meeting(trial: bool = False):
    """As at b2edcce: friends meet, and nothing else comes of it there. Or as in the first trial, before they could make up first."""
    config = default_config()
    rates = {name: value for name, value in config.social["friends"].items() if name != "at meetings"}
    if trial:
        rates["at meetings"] = {"regular, a year": 1}
    return dataclasses.replace(config, social=config.social | {"friends": rates})


ARMS = {"before": only_meeting, "first trial": functools.partial(only_meeting, True), "now": default_config}


def look(store) -> tuple[dict, dict]:
    """How everybody with a bond stands today, and how many friends each has in their own view. Reads only."""
    step = social.Social(store, default_config(), store.sim_time)
    step._read_facts(store.sim_time, store.sim_time)
    step._load(None)
    own, pairs, counted = step.friends, {}, collections.Counter()
    for pair in own.bonds:
        stand, *felt, _ = own._stand(pair, store.sim_time)
        views = tuple(own.counts(fond, stand.known) for fond in stand.fond)
        pairs[pair] = views, stand, tuple(one >> 14 & 127 for one in felt), own._together(*pair)
        counted.update(who for who, yes in zip(pair, views) if yes)
    return pairs, counted


def argued(conn, since: int, until: int) -> set:
    found = collections.defaultdict(list)
    for number, who in conn.execute("SELECT e.id, s.npc_id FROM encounter e JOIN encounter_side s ON s.encounter_id = e.id WHERE e.act = ?"
                                    " AND e.at > ? AND e.at <= ? AND s.role < 2", (ACT["argue"], since, until)):
        found[number].append(who)
    return {tuple(sorted(two)) for two in found.values()}


def world(job: tuple) -> dict:
    folder, seed = job
    path = pathlib.Path(folder) / f"friends-{seed}.save"
    discard(path)
    create_world(path, seed=seed)
    store, found = open_save(path), collections.Counter()
    born = dict(store.conn.execute("SELECT id, birth_time FROM npc"))

    def alone(counted) -> float:
        grown = [who for who, at in born.items() if calendar.age(at, store.sim_time) >= 18]
        found["adults"] = len(grown)
        shares = collections.Counter("none" if not counted[who] else "one to four" if counted[who] < 5 else "five or more" for who in grown)
        return {name: 100 * shares[name] / len(grown) for name in ("none", "one to four", "five or more")}

    pairs, counted = look(store)
    before = {pair for pair, row in pairs.items() if all(row[0])}
    found["friends at the start"], first = len(before), alone(counted)
    for year in range(1, YEARS + 1):
        advance(store, default_config(), year * YEAR)
        pairs, counted = look(store)
        now = {pair for pair, row in pairs.items() if all(row[0])}
        fights = argued(store.conn, (year - 1) * YEAR, year * YEAR)
        found["new"] += len(now - before)
        found["fell out"] += len((before - now) & fights)
        found["drifted"] += len((before - now) - fights)
        before = now
    found["friends in the end"], last = len(before), alone(counted)
    one = lambda sql, *values: store.conn.execute(sql, values).fetchone()[0]  # noqa: E731
    for answer in ("accepted", "refused", "put off"):
        found[f"invitations {answer}"] = one("SELECT COUNT(*) FROM encounter WHERE act = ? AND answer = ?", ACT["invite"], lines.ANSWERS.index(answer))
    found["asked why"] = one("SELECT COUNT(*) FROM encounter WHERE act = ?", ACT["ask why"])
    found["meetings"] = one("SELECT COUNT(*) FROM meeting")
    found["regular meetings at the start"] = one("SELECT COUNT(*) FROM regular WHERE since < 0")
    found["regular meetings begun"] = one("SELECT COUNT(*) FROM regular WHERE since > 0")
    found["regular meetings that ended"] = one("SELECT COUNT(*) FROM regular WHERE until IS NOT NULL")
    found["stopped after a quarrel"] = one("SELECT COUNT(*) FROM regular_member WHERE quarrel IS NOT NULL")
    found["regular meetings in the end"] = one("SELECT COUNT(*) FROM regular WHERE until IS NULL")
    found["of them groups"] = one("SELECT COUNT(*) FROM (SELECT 1 FROM regular_member WHERE left_at IS NULL GROUP BY regular_id HAVING COUNT(*) > 2)")
    found["gatherings"] = one("SELECT COUNT(*) FROM gathering WHERE held_at <= ?", store.sim_time)
    found["gatherings nobody or one came to"] = one("SELECT COUNT(*) FROM gathering WHERE held_at <= ? AND came < 2", store.sim_time)
    found["of them nobody"] = one("SELECT COUNT(*) FROM gathering WHERE held_at <= ? AND came = 0", store.sim_time)
    found["gatherings on another day"] = one("SELECT COUNT(*) FROM gathering_day WHERE number = 2")
    found["hosts"] = one("SELECT COUNT(DISTINCT host_id) FROM gathering")
    store.close()
    discard(path)
    return {"counts": dict(found), "start": first, "end": last}


def quarrels(job: tuple) -> dict:
    """One world, looked at four times a year."""
    folder, seed, years, arm = job
    path = pathlib.Path(folder) / f"meetings-{seed}-{years}-{arm}.save"
    discard(path)
    create_world(path, seed=seed, config=ARMS[arm]())
    store, fights, real, regular = open_save(path), [], social.Social._act, collections.defaultdict(list)
    argued_before = set()

    def watched(self, at, one, two, tie, act, *rest, **more):
        pair = (one, two) if one < two else (two, one)
        if act == "argue":
            stand = self.friends._stand(pair, at)[0] if pair in self.friends.bonds else None
            fights.append((at, pair, stand is not None and all(self.friends.counts(fond, stand.known) for fond in stand.fond)))
            together = self.friends._together(*pair)
        done = real(self, at, one, two, tie, act, *rest, **more)
        if act == "argue":
            if together:
                regular["again" if pair in argued_before else "first"].append(self.number)
            argued_before.add(pair)
        return done

    born, looks, rows = dict(store.conn.execute("SELECT id, birth_time FROM npc")), [], []
    social.Social._act = watched
    try:
        for quarter in range(years * 4 + 1):
            if quarter:
                advance(store, default_config(), quarter * YEAR // 4)
            pairs, counted = look(store)
            looks.append({pair for pair, row in pairs.items() if all(row[0])})
            if quarter % 4 == 0:
                grown = [who for who, at in born.items() if calendar.age(at, store.sim_time) >= 18]
                rows.append({"friends": len(looks[-1]), "nobody": 100 * sum(not counted[who] for who in grown) / len(grown)})
    finally:
        social.Social._act = real
    count = lambda act, since=0, until=years: store.conn.execute(  # noqa: E731
        "SELECT COUNT(*) FROM encounter WHERE act = ? AND at > ? AND at <= ?", (ACT[act], since * YEAR, until * YEAR)).fetchone()[0]
    found = {act: count(act) / years for act in ("help", "argue", "apologize")}
    found |= {f"{act} at meetings": store.conn.execute("SELECT COUNT(*) FROM encounter WHERE act = ? AND tie = ?", (
        ACT[act], encounters.TIES.index("friends"))).fetchone()[0] / years for act in ("help", "argue", "apologize")}
    for year in range(1, years + 1):
        now, before = looks[year * 4], looks[year * 4 - 4]
        argued_now = {pair for at, pair, _ in fights if (year - 1) * YEAR < at <= year * YEAR}
        for name, number in (("new", len(now - before)), ("fell out", len((before - now) & argued_now)), ("drifted", len((before - now) - argued_now))):
            found[name] = found.get(name, 0) + number / years
    found["stopped after a quarrel"] = store.conn.execute("SELECT COUNT(*) FROM regular_member WHERE quarrel IS NOT NULL").fetchone()[0] / years
    between = [(at, pair) for at, pair, friends_then in fights if friends_then]
    found["% of arguments between friends"] = 100 * len(between) / len(fights)
    for length in (1, 5):
        later = [(pair, -(-(at + length * YEAR) * 4 // YEAR)) for at, pair in between]
        later = [(pair, quarter) for pair, quarter in later if quarter < len(looks)]
        found[f"% of friendships that survive one, after {length}"] = 100 * sum(pair in looks[quarter] for pair, quarter in later) / len(later)
        # For comparison: friends who did not argue in the same time.
        step = 4 * length
        calm = [pair in looks[quarter + step] for quarter in range(0, len(looks) - step, 4) for pair in looks[quarter] - {
            pair for at, pair, _ in fights if quarter * YEAR // 4 < at <= (quarter + step) * YEAR // 4}]
        found[f"% that go on as long without one, {length}"] = 100 * sum(calm) / len(calm)
    stopped = {number for number, in store.conn.execute("SELECT quarrel FROM regular_member WHERE quarrel IS NOT NULL")}
    for name in ("first", "again"):
        found[f"{name} arguments a year of two who meet regularly"] = len(regular[name]) / years
        found[f"% of them because of which one stops coming, {name}"] = 100 * len(stopped & set(regular[name])) / len(regular[name])
    for name in ("friends", "nobody"):
        found[f"{name} at the start"], found[f"{name} in the end"] = rows[0][name], rows[-1][name]
    found["every five years"] = [(year, rows[year]["friends"], round(rows[year]["nobody"], 1), *(round(
        count(act, year - 5, year) / 5) for act in ("help", "argue"))) for year in range(5, years + 1, 5)]
    store.close()
    discard(path)
    return found


def meetings(out: pathlib.Path) -> None:
    jobs = [(str(out), SEEDS[0], 30, arm) for arm in ARMS] + [(str(out), seed, YEARS, arm) for seed in SEEDS for arm in ARMS]
    with concurrent.futures.ProcessPoolExecutor(min(len(jobs), max(1, (os.cpu_count() or 2) - 2))) as pool:
        found = dict(zip((job[1:] for job in jobs), pool.map(quarrels, jobs)))
    print("Six worlds, ten years, a year each where it is a count: middle (least to most), " + " -> ".join(ARMS))
    names = [name for name in found[SEEDS[0], YEARS, "now"] if name != "every five years"]
    for name in names:
        some = [[found[seed, YEARS, arm][name] for seed in SEEDS] for arm in ARMS]
        print(f"  {name}: " + " -> ".join(f"{statistics.median(one):.1f} ({min(one):.1f} to {max(one):.1f})" for one in some))
    print("World 21, 30 years, " + " -> ".join(ARMS))
    for name in names:
        print(f"  {name}: " + " -> ".join(f"{found[SEEDS[0], 30, arm][name]:.1f}" for arm in ARMS))
    for arm in ARMS:
        print(f"  every five years, {arm} (year, friends, % adults without, help a year, arguments a year):",
              found[SEEDS[0], 30, arm]["every five years"])


PLAN = {"friends at the start": 3000, "new": 2500, "drifted": 2200, "fell out": 250, "gatherings": 1500,
        "gatherings nobody or one came to": "15 to 30"}


def counts(out: pathlib.Path) -> None:
    with concurrent.futures.ProcessPoolExecutor(6) as pool:
        worlds = list(pool.map(world, [(str(out), seed) for seed in SEEDS]))
    print("Ten years, 2,000 people, six worlds: middle (least to most), and what the plan expected")
    for name in worlds[0]["counts"]:
        some = [one["counts"].get(name, 0) for one in worlds]
        print(f"  {name}: {statistics.median(some):.0f} ({min(some)} to {max(some)})" + (f"   plan: {PLAN[name]}" if name in PLAN else ""))
    for when in ("start", "end"):
        print(f"  friends of an adult, {when}: " + ", ".join(
            f"{name} {statistics.median(one[when][name] for one in worlds):.1f}%" for name in worlds[0][when]))


def lived(path: str, years: int, engine: str) -> float:
    """Seconds a year, in a process of its own."""
    code = ("import sys,time,json; sys.path[:0]=json.loads(sys.argv[1]); from origin.config import default_config\n"
            "from origin.engine import versions; versions.start()\n"
            "from origin.engine.scheduler import advance; from origin.store.db import open_save; from origin.engine.clock import YEAR\n"
            "s=open_save(__import__('pathlib').Path(sys.argv[2])); t=time.perf_counter()\n"
            "for y in range(1,int(sys.argv[3])+1): advance(s,default_config(),y*YEAR)\n"
            "print(time.perf_counter()-t); s.close()")
    done = subprocess.run([sys.executable, "-c", code, json.dumps(sys.path[:2]), path, str(years)], capture_output=True, text=True,
                          env=os.environ | {"ORIGIN_ENGINE": engine})
    if done.returncode:
        raise SystemExit(done.stderr)
    return float(done.stdout.split()[-1]) / years


def compared(out: pathlib.Path, bases: dict, years: int, runs: int, what: str = "friends") -> None:
    for engine in ("python", "rust"):
        found = collections.defaultdict(list)
        for number in range(runs):
            for (seed, has), base in bases.items() if number % 2 else reversed(bases.items()):
                path = out / "timed.save"
                discard(path)
                shutil.copyfile(base, path)
                found[seed, has].append(lived(str(path), years, engine))
                found["size", seed, has] = [path.stat().st_size - base.stat().st_size]
                discard(path)
        for seed in sorted({seed for seed, _ in bases}):
            without, having = (statistics.median(found[seed, has]) for has in (False, True))
            grows = (found["size", seed, True][0] - found["size", seed, False][0]) / years / 1e6
            print(f"{engine}, world {seed}: {without:.3f} s a year without {what}, {having:.3f} with, so {having - without:.3f} s more"
                  f" and {grows:.2f} MB. Runs: {[round(one, 3) for one in found[seed, False]]}, {[round(one, 3) for one in found[seed, True]]}",
                  flush=True)


def cost(out: pathlib.Path) -> None:
    timed(out, "help and arguments at meetings", lambda has: default_config() if has else only_meeting())


def timed(out: pathlib.Path, what: str = "friends", config=settings) -> None:
    import m2b_first_step
    print("M1 reference", m2b_first_step._reference(out), flush=True)
    bases = {}
    for seed in SEEDS[:2]:
        for has in (False, True):
            bases[seed, has] = path = out / f"base-{seed}-{has}-{what.split()[0]}.save"
            discard(path)
            create_world(path, seed=seed, config=config(has))
    compared(out, bases, YEARS, 3, what)
    print("M1 reference", m2b_first_step._reference(out), flush=True)


def large(out: pathlib.Path) -> None:
    from origin.world.synthetic import generate
    bases = {}
    for has in (False, True):
        bases[2026, has] = path = out / f"large-{has}.save"
        if path.exists():
            continue
        started = time.perf_counter()
        store = create_save(path, seed=2026, cap=110_000, scheduling="event", config=settings(has))
        generate(store, living=100_000, dead=50_000, work=True)
        encounters.begin(store, lines.read())
        if has:
            from origin.engine import places
            again = time.perf_counter()
            friends.begin(store, default_config().social["friends"], social.neighbors_of(store), places.read(store.conn))
            print(f"friendships at the start: {store.conn.execute('SELECT COUNT(*) FROM bond').fetchone()[0]}, {time.perf_counter() - again:.1f} s")
        store.close()
        print(f"made in {time.perf_counter() - started:.0f} s", flush=True)
    compared(out, bases, 1, 1)


def changed(out: pathlib.Path, seed: int = CHOSEN) -> None:
    lives(out, seed, ("CHANGED", "MADE UP"))


def lives(out: pathlib.Path, seed: int = CHOSEN, chosen: tuple = ("LASTED", "FADED", "BROKE")) -> None:
    path = out / f"lives-{seed}.save"
    discard(path)
    create_world(path, seed=seed)
    store = open_save(path)
    find = store.conn.execute
    looks = [look(store)[0]]
    for year in range(1, YEARS + 1):
        advance(store, default_config(), year * YEAR)
        looks.append(look(store)[0])
    people = {who: (f"{given} {family}", born) for who, given, family, born in find(
        "SELECT p.npc_id, p.given, p.family, n.birth_time FROM person_name p JOIN npc n ON n.id = p.npc_id ORDER BY p.since")}
    acts = collections.defaultdict(list)
    for number, at, act, answer, tie, mishap, subject, one, why, two, their_why in find(
            "SELECT e.id, e.at, e.act, e.answer, e.tie, e.mishap, e.subject, a.npc_id, a.why, b.npc_id, b.why FROM encounter e JOIN encounter_side a"
            " ON a.encounter_id = e.id AND a.role = 0 JOIN encounter_side b ON b.encounter_id = e.id AND b.role = 1 ORDER BY e.id").fetchall():
        place = find("SELECT IFNULL(w.name, 'at home') FROM meeting m LEFT JOIN workplace w ON w.id = m.place WHERE encounter_id = ?", (number,)).fetchone()
        acts[min(one, two), max(one, two)].append((at, (
            f"{people[one][0]} -> {people[two][0]}: {lines.ACTS[act]}{' for a mishap' if mishap else ''}"
            f"{' about ' + lines.SUBJECTS[subject] if subject else ''}, {lines.ANSWERS[answer]}"
            f"{' at ' + place[0] if place else ''} ({encounters.TIES[tie]}). Reasons: {encounters.why(why)}; {encounters.why(their_why)}"), act))
    broke = {tuple(sorted((who, other))) for quarrel, who in find("SELECT quarrel, npc_id FROM regular_member WHERE quarrel IS NOT NULL").fetchall()
             for other, in find("SELECT npc_id FROM encounter_side WHERE encounter_id = ? AND npc_id <> ? AND role < 2", (quarrel, who)).fetchall()}
    could = [pair for pair, (views, _, _, regular) in sorted(looks[0].items()) if all(views) and regular
             and min(calendar.age(people[who][1], 0) for who in pair) >= 18]
    fights = {pair for pair, rows in acts.items() if any(act == ACT["argue"] for *_, act in rows)}
    wanted = {"LASTED": lambda pair: all(all(one[pair][0]) for one in looks) and looks[-1][pair][3],
              "FADED": lambda pair: not any(looks[-1][pair][0]) and pair not in fights,
              "BROKE": lambda pair: pair in broke and not any(looks[-1][pair][0]),
              "CHANGED": lambda pair: pair in asked,
              "MADE UP": lambda pair: pair in sorry and all(looks[-1][pair][0]) and looks[-1][pair][3]}
    at_meeting = encounters.TIES.index("friends")
    asked = {tuple(sorted((who, other))) for quarrel, who in find(  # somebody stopped after it, and was asked why
        "SELECT m.quarrel, m.npc_id FROM regular_member m JOIN encounter e ON e.id = m.quarrel WHERE m.asked IS NOT NULL AND e.tie = ?",
        (at_meeting,)).fetchall() for other, in find("SELECT npc_id FROM encounter_side WHERE encounter_id = ? AND npc_id <> ? AND role < 2", (quarrel, who)).fetchall()
        if any(act == ACT["ask why"] for *_, act in acts[min(who, other), max(who, other)])}
    sorry = {tuple(sorted(two)) for *two, why in find(
        "SELECT a.npc_id, b.npc_id, b.why FROM encounter e JOIN encounter_side a ON a.encounter_id = e.id AND a.role = 0 JOIN encounter_side b"
        " ON b.encounter_id = e.id AND b.role = 1 WHERE e.act = ? AND e.tie = ? AND NOT e.mishap", (ACT["apologize"], at_meeting))
        if encounters.why(why)[1] == encounters.ACCEPTED}
    for name in chosen:
        some = [pair for pair in could if wanted[name](pair)]
        print(f"\n===== {name}: {len(some)} of {len(could)} fit")
        if not some:
            continue
        pair = some[0]
        for who in pair:
            print(f"{people[who][0]}, {calendar.age(people[who][1], 0)}: " + "; ".join(
                f"{place} {calendar.to_date(at).isoformat()} to {ended and calendar.to_date(ended).isoformat()}" for place, at, ended in find(
                    "SELECT w.name, j.started, j.ended FROM job j JOIN workplace w ON w.id = j.workplace_id WHERE npc_id = ? AND"
                    " (j.ended IS NULL OR j.ended > -?) ORDER BY j.started", (who, 5 * YEAR))) + "; traits " + ", ".join(
                social.social_rules.NAMES.get(trait, str(trait)) for trait, in find("SELECT trait_id FROM trait WHERE npc_id = ?", (who,))))
        rows = [(at, text) for at, text, _ in acts[pair]]
        for number, place, weekday, every, since, until in find(
                "SELECT r.id, IFNULL(w.name, 'at home'), weekday, every, since, until FROM regular r LEFT JOIN workplace w ON w.id = r.place WHERE"
                " (SELECT COUNT(*) FROM regular_member m WHERE m.regular_id = r.id AND m.npc_id IN (?, ?)) > 1", pair).fetchall():
            for who, joined, left, why, quarrel in find("SELECT npc_id, joined, left_at, why, quarrel FROM regular_member WHERE regular_id = ?", (number,)).fetchall():
                rows.append((joined, f"{people[who][0]} comes to regular meeting {number}: {place}, weekday {weekday}, every {every} week(s)"))
                if left is not None:
                    rows.append((left, f"{people[who][0]} no longer comes to {number}: {'left over' if why is None else encounters.why(why)[0] or 'no special reason'}"
                                 + (f", after quarrel {quarrel}" if quarrel else "")))
        for held, host, guest, came, fond, host_fond in find(
                "SELECT held_at, host_id, npc_id, g.came, fond, host_fond FROM gathering_guest g JOIN gathering ON id = gathering_id"
                " WHERE held_at <= ? AND (host_id, npc_id) IN (VALUES (?, ?), (?, ?))", (store.sim_time, *pair, *reversed(pair))).fetchall():
            rows.append((held, f"{people[host][0]}'s gathering: {people[guest][0]} {'came' if came else 'did not come'}. Affection changes by"
                               f" {fond} for the guest and {host_fond} for the host"))
        for at, text in sorted(rows):
            print(f"  {calendar.to_date(at).isoformat()}  {text}")
        for year, one in enumerate(looks):
            views, stand, sore, regular = one[pair]
            print(f"  look {2026 + year}: affection {stand.fond}, known {stand.known}, resentment {sore}, friends {views}, meet regularly {regular}")
    store.close()


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("counts", "meetings", "timed", "cost", "large", "lives", "changed"):
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    {"counts": counts, "meetings": meetings, "timed": timed, "cost": cost, "changed": changed, "large": large, "lives": lives}[sys.argv[1]](folder, *map(int, sys.argv[3:]))
