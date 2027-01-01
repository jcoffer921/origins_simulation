"""The count for the seat (tools/seat_circle.py): do 300 circles ask for a real choice? Marked EXAMPLE, outside the game.

Usage: py -3.14 tools/seat_count.py [PROCESSES]

What every word means was written down before anything was counted (docs/benchmarks/stage1a-seat-count.md, section 2). The 300 are
the first circles from seed 1 on in which somebody has this to tell. The careful player learns what signs are worth from
other circles. A third set of 1,500 only shows how much is chance. Nothing says what any one circle is like.
"""
import collections
import concurrent.futures
import copy
import itertools
import math
import statistics
import sys

import seat_circle as seat

COUNTED, LEARNED_FROM, CHECKED = (1, 300), (1_000_000, 1500), (2_000_000, 1500)  # first seed, how many circles
LOOKS_FOR = (2, 4, 6)  # evenings the careful player may take before deciding; the best is learned
EQUAL = seat.VALUES["end"]["equal"]
NEARLY = 0.10  # a simple player is nearly as good with fewer than 10 points less good ends
TOO_SURE, TOO_FEW = 0.75, 20  # what gives it away: three in four, or under a quarter of the usual share; from 20 cases on
ACTIONS = ("keep", "friend", "friend, no name", "confider")
SOURCES = ("friend", "others", "seen")


def act(circle: seat.Circle, action: str) -> None:
    one, two = circle.confider, circle.friend
    if action == "confider":
        circle.tell(one, two, one, True)
    elif action != "keep":
        circle.tell(two, one, two, action == "friend")


def lived(circle: seat.Circle, action: str, at: int) -> dict:
    """The twelve evenings, if the player does this on evening `at`, or on the next one whoever should hear it is there."""
    circle, done = copy.deepcopy(circle), action == "keep"
    one, two = circle.confider, circle.friend
    beside = []
    for evening in range(1, seat.VALUES["evenings"] + 1):
        seen = circle.evening()
        beside.append(seen.beside.get(one) == two)
        if not done and evening >= at and (one if action == "confider" else two) in seen.there:
            act(circle, action)
            done = True
    return {"end": circle.end(), "beside": sum(beside[-4:]), "couple": (circle.partner[one], circle.partner[two])}


def level(times: int) -> str:
    return "never" if not times else "1 to 3 times" if times < 4 else "4 times or more"


def looked(circle: seat.Circle) -> dict:
    """What a player can find out without telling anybody anything."""
    circle, seed = copy.deepcopy(circle), circle.seed
    one, two = circle.confider, circle.friend
    others = [i for i in range(seat.SIZE) if i not in (one, two)]
    found = {"truth": circle.truth(), "said": [circle.answer(two)], "others": [circle.answer(i) for i in others]}
    times, by_two, asked, asked_at, findings = collections.Counter(), collections.Counter(), {}, 0, {}
    shown = None
    for evening in range(1, seat.VALUES["evenings"] + 1):
        seen = circle.evening()
        by_two[seen.beside.get(two)] += 1
        for kind, i, j in seen.signs:
            if (i, j) == (two, one):
                times[kind] += 1
        times["sat beside"] += seen.beside.get(two) == one
        if two in seen.there and not asked_at:
            asked_at, found["first answer"] = evening, circle.answer(two)
        wanted = [two] + sorted(others, key=lambda i: (-by_two[i], i))
        for person in [i for i in wanted if i in seen.there and i not in asked][:2]:
            asked[person] = circle.answer(person)
        if evening in LOOKS_FOR:
            findings[evening] = tokens(asked, two, times)
        if circle.partner[one] is not None or circle.partner[two] is not None:
            shown = shown or dict(times)  # from here on everybody can see it
    found |= {"asked at": asked_at or seat.VALUES["evenings"], "findings": findings,
              "signs": {kind: level((shown or times).get(kind, 0)) for kind in (*seat.SIGNS, "sat beside")}, "seed": seed}
    return found


def tokens(asked: dict, two: int, times: dict) -> dict:
    counted = collections.Counter(said for person, said in asked.items() if person != two)
    return {"friend": [f"friend: {asked.get(two, 'not there')}"],
            "others": [f"others, {kind}: {min(2, counted[kind])}" for kind in seat.OTHERS_SAY],
            "seen": [f"{kind}: {min(2, times[kind])}" for kind in (*seat.SIGNS, "sat beside")]}


def one_circle(seed: int) -> dict | None:
    circle = seat.ready(seed)
    if circle is None:
        return None
    found = looked(circle)
    found["keep"] = lived(circle, "keep", 1)
    found["at once"] = lived(circle, "friend", 1)
    found["when asked"] = lived(circle, "friend", found["asked at"])
    found["later"] = {(at, action): lived(circle, action, at)["end"] for at in LOOKS_FOR for action in ACTIONS[1:]}
    return found


def circles(pool, first: int, wanted: int) -> tuple[list[dict], int]:
    """(the first circles from this seed on that have a story, how many were made for it)."""
    found, made = [], 0
    while len(found) < wanted:
        for result in pool.map(one_circle, range(first + made, first + made + 1000), chunksize=10):
            made += 1
            if result:
                found.append(result)
            if len(found) == wanted:
                break
    return found, made


class Careful:
    """Uses everything there is to find out, and knows from other circles what each thing is worth."""

    def __init__(self, learned: list[dict]):
        self.prior = statistics.fmean(c["truth"] == "the same" for c in learned)
        self.by_time = {at: self._learn(learned, at) for at in LOOKS_FOR}
        self.at = max(LOOKS_FOR, key=lambda at: statistics.fmean(self.end(c, at) for c in learned))

    def _learn(self, learned: list[dict], at: int) -> tuple:
        seen = {True: collections.Counter(), False: collections.Counter()}
        size = collections.Counter(c["truth"] == "the same" for c in learned)
        for c in learned:
            for token in itertools.chain(*c["findings"][at].values()):
                seen[c["truth"] == "the same"][token] += 1
        worth = {token: math.log((seen[True][token] + 1) / (size[True] + 3)) - math.log((seen[False][token] + 1) / (size[False] + 3))
                 for token in seen[True] | seen[False]}
        scores = sorted(self._score(worth, c["findings"][at], SOURCES) for c in learned)
        edges = [scores[len(scores) * part // 5] for part in range(1, 5)]
        ends = collections.defaultdict(list)
        for c in learned:
            place = self._bucket(edges, self._score(worth, c["findings"][at], SOURCES))
            for action in ACTIONS:
                end = c["keep"]["end"] if action == "keep" else c["later"][at, action]
                if action != "confider" or self._can_pass_on(c["findings"][at], SOURCES):
                    ends[place, action].append(end)
        # Anything but keeping it must have been seen 30 times. Where nothing was learned, they keep it.
        best = {(place, can): max((a for a in ACTIONS if a == "keep" or (can or a != "confider") and len(ends[place, a]) >= 30),
                                  key=lambda a: statistics.fmean(ends[place, a] or [0]))
                for place in range(5) for can in (False, True)}
        return worth, edges, best

    @staticmethod
    def _score(worth: dict, findings: dict, sources) -> float:
        return sum(worth.get(token, 0) for source in sources for token in findings[source])

    @staticmethod
    def _bucket(edges: list, score: float) -> int:
        return sum(score >= edge for edge in edges)

    @staticmethod
    def _can_pass_on(findings: dict, sources) -> bool:
        """Whether somebody said that the friend may want more: only what was heard can be told."""
        return ("friend" in sources and "friend: has wondered" in findings["friend"]
                or "others" in sources and "others, thinks so: 0" not in findings["others"])

    def decides(self, circle: dict, sources=SOURCES, at: int | None = None) -> str:
        worth, edges, best = self.by_time[at or self.at]
        findings = circle["findings"][at or self.at]
        return best[self._bucket(edges, self._score(worth, findings, sources)), self._can_pass_on(findings, sources)]

    def end(self, circle: dict, at: int | None = None) -> float:
        action = self.decides(circle, at=at)
        return circle["keep"]["end"] if action == "keep" else circle["later"][at or self.at, action]


def best_of(one: float, two: float) -> tuple[bool, bool]:
    """Whether each of two ends is the best. Ends closer than EQUAL count for both."""
    return one > two - EQUAL, two > one - EQUAL


def after_each(rows: list[tuple[set, bool]], kinds) -> dict[str, tuple[int, float, float]]:
    """For each kind: how many cases, how often the friend feels the same after it, and how often without it."""
    found = {}
    for kind in kinds:
        has = [same for said, same in rows if kind in said]
        hasnt = [same for said, same in rows if kind not in said]
        found[kind] = (len(has), statistics.fmean(has) if has else 0.0, statistics.fmean(hasnt) if hasnt else 0.0)
    return found


def gives_away(cases: int, share: float, usual: float) -> bool:
    return cases >= TOO_FEW and (share >= TOO_SURE or share <= usual / 4)


def decided_by(action: str, unasked: str, alone: dict[str, str]) -> str:
    """Which finding made the careful player do this. `alone` is what they would do with one source only."""
    names = {"friend": "the friend's own words alone", "others": "the others' words alone", "seen": "what was seen alone"}
    if action == unasked:
        return "nothing: the same without asking"
    enough = [source for source in SOURCES if alone[source] == action]
    return "only together" if not enough else names[enough[0]] if len(enough) == 1 else "any of several"


def steps(careful: Careful, circle: dict) -> tuple[str, str]:
    action = careful.decides(circle)
    kind = {"keep": "kept it", "confider": "told the one who confided"}.get(action, "told the friend")
    return decided_by(action, careful.decides(circle, ()), {s: careful.decides(circle, (s,)) for s in SOURCES}), kind


def players(careful: Careful) -> dict:
    """Each player's end in a circle."""
    def answer(tells):
        return lambda c: c["when asked"]["end"] if c.get("first answer") in tells else c["keep"]["end"]
    return {"careful": careful.end,
            "always tells at once": lambda c: c["at once"]["end"],
            "always keeps it": lambda c: c["keep"]["end"],
            "asks the friend once and follows the answer": answer({"has wondered"}),
            "tells only if the friend jokes or avoids it": answer({"joke", "avoid"})}


def good(careful: Careful, circle: dict, end: float) -> bool:
    """Whether this end is as good as the best of everything that was tried in this circle."""
    tried = [circle["keep"]["end"], circle["at once"]["end"], circle["when asked"]["end"]]
    tried += [circle["later"][careful.at, action] for action in ACTIONS[1:]]
    return end > max(tried) - EQUAL


def share(values) -> float:
    return statistics.fmean(map(bool, values))


def report(name: str, found: list[dict], made: int, careful: Careful) -> None:
    print(f"\n=== {name}: {len(found)} circles, from {made} made")
    usual = share(c["truth"] == "the same" for c in found)
    truths = collections.Counter(c["truth"] for c in found)
    print("TRUTH", {t: f"{truths[t] / len(found):.0%}" for t in seat.TRUTHS})

    print("AFTER EACH ANSWER AND SIGN: cases, the same after it, the same without it")
    tables = {"friend": after_each([({c["said"][0]}, c["truth"] == "the same") for c in found], seat.FRIEND_SAYS),
              "another": after_each([({said}, c["truth"] == "the same") for c in found for said in c["others"]], seat.OTHERS_SAY)}
    for kind in (*seat.SIGNS, "sat beside"):
        tables[kind] = after_each([({c["signs"][kind]}, c["truth"] == "the same") for c in found],
                                  ("never", "1 to 3 times", "4 times or more"))
    away = []
    for which, rows in tables.items():
        for kind, (cases, after, without) in rows.items():
            flag = gives_away(cases, after, usual)
            away += [f"{which}: {kind}"] * flag
            print(f"  {which}: {kind}: {cases}, {after:.0%}, {without:.0%}{'  GIVES IT AWAY' if flag else ''}")

    print(f"PLAYERS (careful decides after evening {careful.at}): good ends, mean end")
    goods = {}
    for who, end in players(careful).items():
        goods[who] = share(good(careful, c, end(c)) for c in found)
        print(f"  {who}: {goods[who]:.1%}, {statistics.fmean(end(c) for c in found):.1f}")
    near = [who for who in goods if who != "careful" and goods[who] > goods["careful"] - NEARLY]
    print("  careful does:", dict(collections.Counter(careful.decides(c) for c in found)))

    both = [best_of(c["at once"]["end"], c["keep"]["end"]) for c in found]
    tell, keep = share(t for t, _ in both), share(k for _, k in both)
    print(f"TELL OR KEEP: tell best {tell:.1%}, keep best {keep:.1%}, of these equal {share(t and k for t, k in both):.1%}")
    seen = share(abs(c["at once"]["beside"] - c["keep"]["beside"]) >= 2 or c["at once"]["couple"] != c["keep"]["couple"] for c in found)
    solved = [steps(careful, c) for c in found if good(careful, c, careful.end(c))]
    common = collections.Counter(solved).most_common()
    print(f"TELLING CHANGES SOMETHING TO SEE: {seen:.1%}")
    print("STEPS in the", len(solved), "solved:", [(s, f"{n / len(solved):.1%}") for s, n in common])

    gain = goods["careful"] - max(goods["always tells at once"], goods["always keeps it"])
    for reason, met in (("1. one of always tell, always keep is best in more than 70%", max(tell, keep) > 0.7),
                        ("2. finding out doesn't help (under 10 points more good ends)", gain < NEARLY),
                        ("3. telling changes something to see in fewer than a third", seen < 1 / 3),
                        ("4. more than half solved by the same steps", common[0][1] / len(solved) > 0.5),
                        (f"Jay 1. gives it away: {away}", bool(away)),
                        (f"Jay 2. nearly as good: {near}", bool(near))):
        print("MET, stop  " if met else "not met    ", reason)


def main(processes: int) -> None:
    with concurrent.futures.ProcessPoolExecutor(processes) as pool:
        learned, _ = circles(pool, *LEARNED_FROM)
        careful = Careful(learned)
        report("THE COUNT", *circles(pool, *COUNTED), careful)
        report("only to show chance", *circles(pool, *CHECKED), careful)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
