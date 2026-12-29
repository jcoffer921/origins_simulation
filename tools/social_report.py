"""What small moments come to in ordinary worlds (M3 part 1). Nobody is made to do anything.

Usage: py -3.14 tools/social_report.py TASK OUT_DIR

moments   Six worlds of 2,000 people over ten years: visible moments for each person by age, and
          for people retired, out of work and living alone; arguments and apologies; how often a
          detail line is used; the most repeated lines. Each world is run twice, with and without
          the rule that a quarrel is often taken up again at the same place, to compare the share
          of moments in public. About a minute, side by side; not for timing. Then what children of
          6 to 12 do, how often a brother or sister stands up for one, and which lines are missing.
timed     Seconds and megabytes a year at 2,000 people with social life on and off, one at a time.
lives     Three lives over ten years as the player's page tells them. Who is chosen is fixed below.
siblings  The same for a child of 6 to 12 and for two siblings.
subjects  What arguments are about in the same six worlds: by age, by tie, seen by others or not,
          and how often an argument has plain wording. Then three quarrels from start to finish,
          with what no page shows.
asking    Ten questions and answers from one world, each with what that person really thought. Then,
          in the same six worlds, how often people tell, hold back and refuse, and how many real
          answers six questions a year bring to someone who follows 20 or 40 people.

The rule for `lives`, set before any world of that seed was made: in world 2612, the lowest
person ID at the start among (1) children of 6 to 12, (2) people of 25 to 54 in work, (3) retired
people. The three are from different households.

The rule for `siblings`, also set beforehand: in the same world, the lowest person ID among children
of 6 at the start, who is then 6 to 12 for nearly seven of the ten years. Then, from another
household, the two lowest IDs of brothers or sisters who live together and are both 6 to 12.

The rule for `subjects`, set before that world was made with subjects: in world 2612 after ten
years, a quarrel is an argument that takes up no earlier one, with everything that follows from it.
It counts if at least three acts belong to it and it is settled for both. The three are the first to
begin (1) between two under 18, (2) between two coworkers, (3) at home, between two grown people,
about chores or being out of work.

The rule for `asking`, set before any answer in that world was read: world 2612 after ten years, with
everything that can be asked about on that day, in the order of the moments' addresses, which says
nothing about them. The first three moments where "What was it about?" is offered, then the next four
arguments, asked "Who was in the wrong?", then the first three apologies. In an argument the first of
the two is asked if the address ends in an even digit, or else the other. Anyone under 13 is passed over.

The players of `asking` follow people drawn at random. At the end of each year they ask about the
moments of these people, the newest first: who was in the wrong, first one side and then the other, or
whether the apology was accepted, then what it was about. After a refusal they ask that person nothing more.
"""
import collections
import concurrent.futures
import dataclasses
import html
import json
import pathlib
import random
import re
import sqlite3
import statistics
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from origin.config import default_config  # noqa: E402
from origin.engine import versions  # noqa: E402
from origin.engine.clock import DAY, YEAR  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.knowledge import asking, player  # noqa: E402
from origin.store import encounters  # noqa: E402
from origin.store.db import discard, open_save  # noqa: E402
from origin.web import pages  # noqa: E402
from origin.world import lines  # noqa: E402
from origin.world.region import create_world  # noqa: E402

SEEDS, YEARS, CHOSEN_SEED = (21, 22, 23, 24, 25, 26), 10, 2612
AGES = {"0-5": (0, 6), "6-12": (6, 13), "13-17": (13, 18), "18-29": (18, 30), "30-44": (30, 45),
        "45-64": (45, 65), "65-74": (65, 75), "75+": (75, 200), "everyone from 6": (6, 200)}
FORECAST = {"0-5": (3.7, 5), "6-12": (5.8, 1), "13-17": (5.6, 1), "18-29": (5.6, 1), "30-44": (5.2, 1),
            "45-64": (5.3, 1), "65-74": (4.7, 1), "75+": (4.3, 2), "everyone from 6": (5.2, 1)}


def play(out: pathlib.Path, seed: int, same_place: float, name: str = "moments"):
    """A world after ten years, and how each visible line was chosen."""
    config = default_config()
    config = dataclasses.replace(config, social=config.social | {"same_place": same_place})
    path = out / f"{name}-{seed}-{same_place}.save"
    discard(path)
    create_world(path, seed=seed, config=config)
    versions.start()
    how, choose = collections.Counter(), lines.Lines.choose

    def counted(self, moment, *rolls):
        line = choose(self, moment, *rolls)
        how[moment.act, "detail" if not line.plain else
            "plain by choice" if self.fitting(moment) else "none fits"] += 1
        return line

    lines.Lines.choose = counted
    try:
        store = open_save(path)
        advance(store, config, YEARS * YEAR)
    finally:
        lines.Lines.choose = choose
    return store, how


def groups(find) -> dict[str, set]:
    """People by age at the start, and by how they lived through the ten years."""
    end = YEARS * YEAR
    found = {name: {i for i, in find("SELECT id FROM npc WHERE death_time IS NULL AND"
                                     " -birth_time >= ? AND -birth_time < ?", low * YEAR, high * YEAR)}
             for name, (low, high) in AGES.items()}
    worked = collections.Counter()
    for npc_id, started, ended in find("SELECT npc_id, started, ended FROM job"):
        worked[npc_id] += max(0, min(end, end if ended is None else ended) - max(0, started))
    retired = {i for i, in find("SELECT npc_id FROM retirement WHERE retired_at < 0")}
    grown = {i for i, in find("SELECT id FROM npc WHERE death_time IS NULL AND -birth_time"
                              " BETWEEN ? AND ?", 18 * YEAR, 55 * YEAR)}
    found["retired throughout"] = {i for i in retired if not worked[i]}
    found["out of work half the time or more"] = {
        i for i in grown - retired if worked[i] <= end / 2}
    found["living alone"] = {i for i, in find("SELECT MIN(id) FROM npc WHERE death_time IS NULL"
                                              " GROUP BY household_id HAVING COUNT(*) = 1")}
    return found


def measure(out: str, seed: int, same_place: float) -> dict:
    store, how = play(pathlib.Path(out), seed, same_place)

    def find(sql, *values):
        return store.conn.execute(sql, values).fetchall()

    seen = collections.Counter(i for i, in find(
        "SELECT s.npc_id FROM encounter e JOIN encounter_side s ON s.encounter_id = e.id"
        " WHERE e.place IS NOT NULL AND s.role < 2"))
    act = {name: number for number, name in enumerate(lines.ACTS)}
    apologies = {}
    for quarrel, why, place in find(
            "SELECT e.follows, s.why, e.place FROM encounter e JOIN encounter_side s ON"
            " s.encounter_id = e.id AND s.role = 1 WHERE e.act = ? AND e.follows IS NOT NULL"
            " AND e.follows IN (SELECT id FROM encounter WHERE act = ?) ORDER BY e.at DESC",
            act["apologize"], act["argue"]):  # the first one after each quarrel stands
        apologies[quarrel] = encounters.why(why)[1] == encounters.ACCEPTED, place
    quarrels = find("SELECT id, at, place FROM encounter WHERE act = ?", act["argue"])
    early = [row for row in quarrels if row[1] < (YEARS - 1) * YEAR]
    both = [row for row in early if row[0] in apologies]
    public = [row for row in both if row[2] is not None]
    again = find("SELECT q.place, e.place FROM encounter e JOIN encounter q ON q.id = e.follows"
                 " WHERE q.place IS NOT NULL AND e.act IN (?, ?)", act["argue"], act["apologize"])
    mishaps = [encounters.why(why)[1] == encounters.ACCEPTED for why, in find(
        "SELECT s.why FROM encounter e JOIN encounter_side s ON s.encounter_id = e.id AND s.role = 1"
        " WHERE e.mishap = 1")]
    result = {
        "groups": {name: [seen[i] for i in who] for name, who in groups(find).items()},
        "all": find("SELECT COUNT(*) FROM encounter")[0][0],
        "public": find("SELECT COUNT(*) FROM encounter WHERE place IS NOT NULL")[0][0],
        "acts": {lines.ACTS[number]: [count, shown] for number, count, shown in find(
            "SELECT act, COUNT(*), COUNT(place) FROM encounter GROUP BY act")},
        "quarrels": len(early), "apologized": len(both),
        "accepted": sum(apologies[row[0]][0] for row in both),
        "public quarrels": len([row for row in early if row[2] is not None]),
        "seen to be apologized for": sum(apologies[row[0]][1] is not None for row in public),
        "again": len(again), "again there": sum(one == two for one, two in again),
        "mishaps": len(mishaps), "mishaps accepted": sum(mishaps),
        "how": [[*key, count] for key, count in how.items()],
        "repeated": find("SELECT l.code, json_extract(l.line, '$.text'), COUNT(*) FROM encounter e"
                         " JOIN moment_line l ON l.number = e.line GROUP BY 1 ORDER BY 3 DESC, 1"),
    }
    result["children"] = children(find)
    path = store.path
    store.close()
    discard(path)
    return result


def children(find) -> dict:
    """What those do who are 6 to 12 at that time, for each year that somebody is 6 to 12."""
    begin, end, spent = 6 * YEAR, 13 * YEAR, 0
    for born, died in find("SELECT birth_time, death_time FROM npc"):
        last = min(YEARS * YEAR, YEARS * YEAR if died is None else died, born + end)
        spent += max(0, last - max(0, born + begin))
    young = {}
    for role, who in ((0, "acts"), (1, "is turned to")):
        for number, count, shown in find(
                "SELECT e.act, COUNT(*), COUNT(e.place) FROM encounter e JOIN encounter_side s ON"
                " s.encounter_id = e.id AND s.role = ? JOIN npc n ON n.id = s.npc_id WHERE"
                " e.at - n.birth_time >= ? AND e.at - n.birth_time < ? GROUP BY 1", role, begin, end):
            young[f"{lines.ACTS[number]}, {who}"] = [count, shown]
    asked = find("SELECT COUNT(*) FROM encounter e JOIN encounter q ON q.id = e.follows"
                 " WHERE e.act = ?", lines.ACTS.index("help"))[0][0]
    return {"years": spent / YEAR, "acts": young, "asked in private": asked}


def moments(out: pathlib.Path) -> None:
    keys = [(seed, share) for share in (default_config().social["same_place"], 0.0) for seed in SEEDS]
    with concurrent.futures.ProcessPoolExecutor(6) as pool:
        found = dict(zip(keys, pool.map(measure, [str(out)] * len(keys), *zip(*keys))))
    (out / "moments.json").write_text(json.dumps([[*key, value] for key, value in found.items()]))
    kept = [found[key] for key in keys[:len(SEEDS)]]
    total = lambda what: sum(world[what] for world in kept)  # noqa: E731
    share = lambda part, whole: f"{100 * part / whole:.0f}%"  # noqa: E731
    print(f"\n{'':34}people  each  forecast  none  forecast  each by world")
    for name in kept[0]["groups"]:
        each = [count for world in kept for count in world["groups"][name]]
        means = [statistics.fmean(world["groups"][name]) for world in kept]
        guess = FORECAST.get(name, ("", ""))
        print(f"{name:34}{len(each):6}{statistics.fmean(each):6.1f}{guess[0]:>10}"
              f"{100 * each.count(0) / len(each):5.1f}%{guess[1]:>8}   {min(means):.1f}-{max(means):.1f}")
    for title, chosen in (("with", keys[:len(SEEDS)]), ("without", keys[len(SEEDS):])):
        some = [found[key] for key in chosen]
        print(f"\n{title} the same-place rule: "
              f"{100 * sum(w['public'] for w in some) / sum(w['all'] for w in some):.2f}% in public; "
              f"after a public quarrel {share(sum(w['again there'] for w in some), sum(w['again'] for w in some))}"
              f" of what follows is at the same place; by world "
              + " ".join(f"{100 * w['public'] / w['all']:.1f}" for w in some))
    print("moments each world:", [world["all"] for world in kept])
    for act in kept[0]["acts"]:
        print(f"  {act}: {sum(w['acts'][act][0] for w in kept)}, "
              f"{share(sum(w['acts'][act][1] for w in kept), sum(w['acts'][act][0] for w in kept))} public")
    print(f"arguments {total('quarrels')}: followed by an apology {share(total('apologized'), total('quarrels'))},"
          f" accepted {share(total('accepted'), total('apologized'))}")
    print(f"public arguments {total('public quarrels')}: an apology a player can see "
          f"{share(total('seen to be apologized for'), total('public quarrels'))}")
    print(f"apologies for a mishap {total('mishaps')}, accepted {share(total('mishaps accepted'), total('mishaps'))}")
    years = sum(world["children"]["years"] for world in kept)
    print(f"\nchildren of 6 to 12 ({years:.0f} years of life), times a year each: all, in public")
    for key in sorted({key for world in kept for key in world["children"]["acts"]}):
        some = [world["children"]["acts"].get(key, (0, 0)) for world in kept]
        print(f"  {key:26}{sum(s[0] for s in some) / years:7.3f}{sum(s[1] for s in some) / years:7.3f}")
    print("stood up for a brother or sister, each world in ten years:",
          [world["acts"].get("protect", (0, 0))[0] for world in kept],
          "asked later in private:", [world["children"]["asked in private"] for world in kept])
    how = collections.Counter()
    for world in kept:
        for act, kind, count in world["how"]:
            how[act, kind] += count
            how["all", kind] += count
    for act in (*lines.ACTS, "all"):
        whole = sum(count for (one, _), count in how.items() if one == act) or 1
        print(f"  {act:10}", *(f"{kind} {share(how[act, kind], whole)}" for kind in
                               ("detail", "plain by choice", "none fits")))
    rows = kept[0]["repeated"]
    print(f"world {SEEDS[0]}: {kept[0]['public']} public moments, {len(rows)} different lines")
    for code, text, count in rows[:14]:
        print(f"  {count:4}  {code:24} {text}")


def about(out: str, seed: int) -> list:
    """(subject, the ages, the tie, whether others saw it, whether it took up an older quarrel,
    the answer, whether its wording is plain) of every argument."""
    store, _ = play(pathlib.Path(out), seed, default_config().social["same_place"], "subjects")
    rows = store.conn.execute(
        "SELECT e.subject, max(e.at - x.birth_time, e.at - y.birth_time) < ?1,"
        " min(e.at - x.birth_time, e.at - y.birth_time) < ?1, e.tie, e.place IS NOT NULL,"
        " e.follows IN (SELECT id FROM encounter WHERE act = ?2), e.answer, l.code LIKE 'plain%'"
        " FROM encounter e JOIN encounter_side a ON a.encounter_id = e.id AND a.role = 0"
        " JOIN encounter_side b ON b.encounter_id = e.id AND b.role = 1 JOIN npc x ON x.id = a.npc_id"
        " JOIN npc y ON y.id = b.npc_id LEFT JOIN moment_line l ON l.number = e.line"
        " WHERE e.act = ?2", (18 * YEAR, lines.ACTS.index("argue"))).fetchall()
    path = store.path
    store.close()
    discard(path)
    return [(lines.SUBJECTS[subject], "both under 18" if young else "one under 18" if some else
             "both grown", encounters.TIES[tie], bool(seen), bool(kept), lines.ANSWERS[answer],
             bool(plain)) for subject, young, some, tie, seen, kept, answer, plain in rows]


def subjects(out: pathlib.Path) -> None:
    print("weights (both under 18, one under 18, both grown, working together):")
    for subject, weights in default_config().social["subjects"].items():
        print(f"  {subject:20}", *(f"{weight:5}" for weight in weights))
    with concurrent.futures.ProcessPoolExecutor(6) as pool:
        worlds = list(pool.map(about, [str(out)] * len(SEEDS), SEEDS))
    rows = [row for world in worlds for row in world]
    print(f"{len(rows)} arguments in {len(SEEDS)} worlds of {YEARS} years")
    print(f"{'':38}{'number':>7}", *(f"{subject:>19}" for subject in lines.SUBJECTS[1:]))
    groups = [("all", rows)] + [(age, [r for r in rows if r[1] == age]) for age in (
        "both under 18", "one under 18", "both grown")] + [
        (tie, [r for r in rows if r[2] == tie]) for tie in encounters.TIES]
    for name, some in groups:
        for where, seen in (("public", True), ("private", False)):
            part = collections.Counter(row[0] for row in some if row[3] == seen)
            whole = sum(part.values()) or 1
            print(f"  {name:20}{where:16}{sum(part.values()):7}",
                  *(f"{100 * part[subject] / whole:18.1f}%" for subject in lines.SUBJECTS[1:]))
    print("times a world:", {subject: [sum(row[0] == subject for row in world) for world in worlds]
                             for subject in lines.SUBJECTS[1:]})
    print(f"take up an older quarrel: {100 * sum(row[4] for row in rows) / len(rows):.0f}%")
    for answer in ("answered", "none", None):
        some = [row for row in rows if row[3] and answer in (None, row[5])]
        print(f"plain wording, {answer or 'all public arguments'}: {sum(row[6] for row in some)} of"
              f" {len(some)}, {100 * sum(row[6] for row in some) / len(some):.1f}%",
              {subject: f"{100 * sum(r[6] for r in some if r[0] == subject) / max(1, sum(r[0] == subject for r in some)):.0f}%"
               for subject in lines.SUBJECTS[1:5]})
    quarrels(out)


def quarrels(out: pathlib.Path) -> None:
    store, _ = play(out, CHOSEN_SEED, default_config().social["same_place"], "quarrels")
    find = store.conn.execute
    argue = lines.ACTS.index("argue")
    rows = {row[0]: row for row in find(
        "SELECT id, at, act, answer, tie, place, inside, line, follows, subject FROM encounter")}
    sides = collections.defaultdict(list)
    for number, *side in find("SELECT encounter_id, npc_id, why, trust, affection, resentment"
                              " FROM encounter_side ORDER BY encounter_id, role"):
        sides[number].append(side)
    born = dict(find("SELECT id, birth_time FROM npc"))
    begun, first = collections.defaultdict(list), {}
    for number, row in sorted(rows.items()):
        first[number] = first[row[8]] if row[8] else number
        begun[first[number]].append(number)
    still = {first[number] for number, in find("SELECT open FROM feeling WHERE open IS NOT NULL")}

    def grown(number: int) -> int:
        return sum(rows[number][1] - born[side[0]] >= 18 * YEAR for side in sides[number])

    wanted = (("BETWEEN TWO UNDER 18", lambda n: grown(n) == 0),
              ("BETWEEN COWORKERS", lambda n: encounters.TIES[rows[n][4]] == "coworkers"),
              ("AT HOME", lambda n: grown(n) == 2 and encounters.TIES[rows[n][4]] == "household"
               and lines.SUBJECTS[rows[n][9]] in lines.PRIVATE))
    names = {npc_id: f"{given} {family}" for npc_id, given, family in find(
        "SELECT npc_id, given, family FROM person_name ORDER BY since DESC")}
    for title, fits in wanted:
        chosen = next((n for n, acts in begun.items() if rows[n][2] == argue and len(acts) >= 3
                       and n not in still and fits(n)), None)
        print(f"\n===== {title}")
        for number in begun.get(chosen, ()):
            _, at, act, answer, tie, place, _, line, _, subject = rows[number]
            about = f" about {lines.SUBJECTS[subject]}" if subject else ""
            print(f"{player._day(at)}  {names[sides[number][0][0]]} -> {names[sides[number][1][0]]}: "
                  f"{lines.ACTS[act]}{about}, {encounters.TIES[tie]}, answer others saw: {lines.ANSWERS[answer]}")
            if place is None:
                print("    private: on no page")
            else:
                text, = find("SELECT json_extract(line, '$.text') FROM moment_line WHERE number = ?",
                             (line,)).fetchone()
                sector, = find("SELECT name FROM workplace WHERE id = ?", (place,)).fetchone()
                print(f"    on both pages, {sector}: {text}")
            for npc_id, why, trust, affection, resentment in sides[number]:
                print(f"    {names[npc_id]}, {(at - born[npc_id]) // YEAR}: "
                      f"{', '.join(filter(None, encounters.why(why))) or 'no special reason'}; trust "
                      f"{trust:+}, affection {affection:+}, resentment {resentment:+}")
    store.close()


def timed(out: pathlib.Path) -> None:
    versions.start()
    for seed in SEEDS[:3]:
        for social in (False, True, True, False):
            path = out / f"timed-{seed}.save"
            discard(path)
            create_world(path, seed=seed, social=social)
            store, size = open_save(path), path.stat().st_size
            started = time.perf_counter()
            for year in range(1, YEARS + 1):
                advance(store, default_config(), year * YEAR)
            took = time.perf_counter() - started
            store.close()
            print(f"seed {seed} social {'on ' if social else 'off'} {took / YEARS:.3f} s a year, "
                  f"{(path.stat().st_size - size) / YEARS / 1e6:.3f} MB a year", flush=True)
            discard(path)


def siblings(out: pathlib.Path) -> None:
    store, first, start = chosen_world(out, "siblings")
    child = first(start + "-n.birth_time >= ? AND -n.birth_time < ?", 6 * YEAR, 7 * YEAR)
    young = "-{0}.birth_time >= ? AND -{0}.birth_time < ? AND {0}.death_time IS NULL"
    ages = 6 * YEAR, 13 * YEAR
    one, two = store.conn.execute(
        f"SELECT n.id, m.id FROM npc n JOIN npc m ON m.household_id = n.household_id AND m.id > n.id"
        f" WHERE {young.format('n')} AND {young.format('m')} AND n.household_id != ? AND EXISTS"
        " (SELECT 1 FROM family_edge a JOIN family_edge b ON a.from_id = b.from_id WHERE a.to_id = n.id"
        " AND b.to_id = m.id AND a.kind IN ('biological', 'adoptive') AND b.kind IN ('biological',"
        " 'adoptive')) ORDER BY 1, 2 LIMIT 1", (*ages, *ages, child[1])).fetchone()
    tell(store, (("CHILD", child[0]), ("ONE SIBLING", one), ("THE OTHER", two)))


def chosen_world(out: pathlib.Path, name: str):
    store, _ = play(out, CHOSEN_SEED, default_config().social["same_place"], name)

    def first(sql: str, *values) -> tuple:
        return store.conn.execute(sql + " ORDER BY n.id LIMIT 1", values).fetchone()

    return store, first, "SELECT n.id, n.household_id FROM npc n WHERE n.death_time IS NULL AND "


def asking_people(out: pathlib.Path) -> None:
    with concurrent.futures.ProcessPoolExecutor(7) as pool:
        ten, worlds = pool.submit(ten_questions, out), list(pool.map(asked_of_all, [out] * 6, SEEDS))
        print(ten.result())
    print("\n===== six worlds, every question that could be asked at the end of each year")
    for kind in ("all", *asking.QUESTIONS):
        shares = []
        for world in worlds:
            found = world["manners"][kind]
            shares.append([100 * found[name] / found.total() for name in ("tell", "hold", "refuse")])
        total = sum((world["manners"][kind] for world in worlds), collections.Counter())
        print(f"{asking.QUESTIONS.get(kind, 'any question')}: {total.total()} questions; " + ", ".join(
            f"{name} {100 * total[name] / total.total():.1f}% ({min(s[i] for s in shares):.1f} to "
            f"{max(s[i] for s in shares):.1f})" for i, name in enumerate(("tell", "hold", "refuse"))))
    for follows in (20, 40):
        years = [year for world in worlds for year in world["players"][follows]]
        real, asked = collections.Counter(r for r, _ in years), collections.Counter(a for _, a in years)
        print(f"following {follows}: {statistics.mean(a for _, a in years):.1f} questions asked a year, "
              f"{statistics.mean(r for r, _ in years):.1f} real answers. Years with all six used: "
              f"{100 * asked[6] / len(years):.0f}%, and then "
              f"{statistics.mean(r for r, a in years if a == 6):.1f} real answers of six: " + ", ".join(
                  f"{n}: {100 * sum((r, a) == (n, 6) for r, a in years) / asked[6]:.0f}%" for n in range(7))
              + f". Years with none: {100 * real[0] / len(years):.0f}%")


def grown_world(out: pathlib.Path, seed: int) -> sqlite3.Connection:
    path = out / f"asking-{seed}.save"
    discard(path)
    create_world(path, seed=seed)
    store = open_save(path)
    advance(store, default_config(), YEARS * YEAR)
    store.close()
    return player.open_read(path)


def ten_questions(out: pathlib.Path) -> str:
    conn = grown_world(out, CHOSEN_SEED)
    view, found = player.PlayerView(conn), {}
    for npc_id, in conn.execute("SELECT id FROM npc").fetchall():
        found |= {talk.key: talk for talk in asking.talks(view, view.seen(npc_id)).values() if talk.open}
    left, text = {"about": 3, "wrong": 4, "accepted": 3}, "===== ten questions, world 2612"
    used = set()
    for question in left:
        for key in sorted(found):
            talk = found[key]
            who = talk.people[1 if question == "accepted" else int(key[-1], 16) % 2]
            if not left[question] or key in used or question not in asking.questions(view, talk, who):
                continue
            left[question] -= 1
            used.add(key)
            page = asking.page(view, talk.person, talk.address, asking.NOTHING)
            how, why = asking.intent(view, talk, who, question)
            reason, state = encounters.why(why)
            subject, resentment = conn.execute(
                "SELECT e.subject, s.resentment FROM encounter e JOIN encounter_side s ON s.encounter_id"
                " = e.id WHERE e.id = ? AND s.npc_id = ?", (talk.seen.encounter_id, who)).fetchone()
            line = "".join(piece if isinstance(piece, str) else piece["name"]
                           for piece in (*page["pieces"], " ", *page["where"])).strip()
            text += (f"\n\n{page['date']} {line}\n  {asking.QUESTIONS[question]}\n  {view.stands(who)['name']} "
                     f"said: “{asking.reply(view, talk.person, talk.address, view.numbers.person(who), question)}”\n  REALLY: {state}"
                     f"{f'; about {lines.SUBJECTS[subject]}' if subject else ''}; resentment {resentment:+d}; "
                     f"strongest reason: {reason or 'none'}. Chose to {how}.")
    conn.close()
    return text


def asked_of_all(out: pathlib.Path, seed: int) -> dict:
    conn = grown_world(out, seed)
    view = player.PlayerView(conn)
    everyone = [row[0] for row in conn.execute("SELECT id FROM npc ORDER BY id")]
    seen = {npc_id: view.seen(npc_id) for npc_id in everyone}
    manners = {kind: collections.Counter() for kind in ("all", *asking.QUESTIONS)}
    players = {20: [], 40: []}
    for year in range(1, YEARS + 1):
        view.now = view.as_of = year * YEAR
        talks = {npc_id: [talk for talk in asking.talks(view, [
            one for one in seen[npc_id] if one.at <= view.now]).values() if talk.open]
            for npc_id in everyone}
        how = {}
        for talk in {talk.key: talk for kept in talks.values() for talk in kept}.values():
            for who in talk.people:
                for question in asking.questions(view, talk, who):
                    said, _ = asking.intent(view, talk, who, question)
                    how[talk.key, who, question] = said
                    manners[question][said] += 1
                    manners["all"][said] += 1
        for follows, years in players.items():
            for number in range(50):
                followed = random.Random(f"{seed}:{follows}:{number}").sample(everyone, follows)
                mine = {talk.key: talk for npc_id in followed for talk in talks[npc_id]}
                years.append(one_year(sorted(mine.values(), key=lambda talk: -talk.seen.at), how))
    conn.close()
    discard(out / f"asking-{seed}.save")
    return {"manners": manners, "players": players}


def one_year(talks: list, how: dict) -> tuple[int, int]:
    """(real answers, questions asked) of a player with six questions."""
    real = asked = 0
    for talk in talks:
        refused = set()
        for question in ("wrong", "accepted", "about"):
            for who in talk.people:
                said = how.get((talk.key, who, question))
                if said is None or who in refused or asked == asking.rules().questions_a_year:
                    continue
                asked += 1
                real += said == "tell"
                if said == "refuse":
                    refused.add(who)
    return real, asked


def lives(out: pathlib.Path) -> None:
    store, first, start = chosen_world(out, "lives")
    child = first(start + "-n.birth_time >= ? AND -n.birth_time < ?", 6 * YEAR, 13 * YEAR)
    worker = first(start + "-n.birth_time >= ? AND -n.birth_time < ? AND n.household_id != ? AND EXISTS"
                   " (SELECT 1 FROM job WHERE npc_id = n.id AND started < 0 AND (ended IS NULL OR"
                   " ended > 0))", 25 * YEAR, 55 * YEAR, child[1])
    retired = first(start + "n.household_id NOT IN (?, ?) AND EXISTS (SELECT 1 FROM retirement"
                    " WHERE npc_id = n.id AND retired_at < 0) AND NOT EXISTS (SELECT 1 FROM job"
                    " WHERE npc_id = n.id AND ended IS NULL)", child[1], worker[1])
    tell(store, (("CHILD", child[0]), ("WORKING ADULT", worker[0]), ("RETIRED", retired[0])))


def tell(store, people: tuple) -> None:
    """Each of them as their own page does."""
    path = store.path
    store.close()
    conn = player.open_read(path)
    view = player.PlayerView(conn)
    for who, npc_id in people:
        page = pages.profile(path.stem, view.profile(npc_id), view.timeline(npc_id),
                             view.small_moments(npc_id), False, "", "", False)
        page = re.sub(r"<(form|svg).*?</\1>", "", page[page.index("<main"):page.index("</main>")],
                      flags=re.S)
        page = re.sub(r"</(li|dd|h\d|tr|caption|p|div)>", "\n", re.sub(r"</t[dh]>|</dt>|</time>", "  ", page))
        text = html.unescape(re.sub(r"<[^>]+>", "", page))
        print(f"\n===== {who}, person {npc_id}\n" + re.sub(r"\n\s*\n+", "\n", text))
    conn.close()
    print(f"kept: {path}")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in (
            "moments", "timed", "lives", "siblings", "subjects", "asking"):
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    {"moments": moments, "timed": timed, "lives": lives, "siblings": siblings,
     "subjects": subjects, "asking": asking_people}[sys.argv[1]](folder)
