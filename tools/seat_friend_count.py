"""The count for the second version of the seat (tools/seat_friend.py): is there more than one way to be a good friend?
Marked EXAMPLE, outside the game.

Usage: py -3.14 tools/seat_friend_count.py [PROCESSES]     the count
       py -3.14 tools/seat_friend_count.py circle NUMBER   one of the 300, evening by evening, as plain facts

What every word means and when to stop was written down before anything was counted (docs/benchmarks/
stage1a-seat-friend-count.md, section 2). Closeness, hurt and honesty are three figures and never added up.
"""
import collections
import concurrent.futures
import math
import statistics
import sys

import seat_friend as seat
from origin.engine.rng import draw

COUNTED, LEARNED_FROM, CHECKED = (1, 300), (1_000_000, 1500), (2_000_000, 1500)  # first seed, how many circles
EVENINGS, TALKS = seat.V["evenings"], seat.V["talks"]
MATTERS, OVER_NOTHING = 0.20, 0.10  # changes something in under 20% of its uses, or hardly more than a nudge: a fault
ALWAYS_RIGHT = 0.50
TOO_SURE, TOO_FEW = 0.75, 20  # what gives it away: three in four, or under a quarter of the usual share; from 20 cases on
CLOSE, CLOSE_MEAN, POINTS = 5, 2, 0.05  # equal closeness in one circle, on average, and equal shares
ALIKE, MOVES, ONE_TRUTH, TOO_RARE = 0.40, 1 / 3, 0.50, 0.15
ECHO = seat.SAYS[6:]  # said only because the player just did it: counts as no change


# Players. Each gets what anybody could see, and remembers what they heard.

class Player:
    def __init__(self, circle: seat.Circle):
        self.one, self.two = circle.confider, circle.friend
        self.did, self.heard, self.by_two, self.log = set(), {}, collections.Counter(), []

    def evening(self, circle: seat.Circle, seen: seat.Evening, number: int) -> None:
        self.by_two[seen.beside.get(self.two)] += 1
        talks = 0
        for what in self.wants(seen, number):
            if talks == TALKS or any(what[1] == done[1] for at, *done in self.log if at == number):
                continue  # one conversation with each of them
            if circle.can(*what):
                said = circle.act(*what)
                talks += 1
                self.did.add(what)
                self.log.append((number, *what))
                if what[0] == "ask":
                    self.heard[what[1]] = said

    def wants(self, seen: seat.Evening, number: int) -> list[tuple]:
        return []


class Nothing(Player):
    """Comes, watches and never does anything."""


class Tells(Player):
    def wants(self, seen, number):
        return [] if ("tell", self.two) in self.did else [("tell", self.two)]


class Keeps(Player):
    """Never says a word about it, and spends every evening with the two."""
    def wants(self, seen, number):
        return [("be there", self.one), ("be there", self.two)]


class Brings(Player):
    def wants(self, seen, number):
        return [("bring together", self.one, self.two), ("bring together", self.two, self.one)]


class Encourages(Player):
    def wants(self, seen, number):
        return [("encourage", self.one)]


class Shares(Player):
    def wants(self, seen, number):
        return [("share", self.two)]


class Asker(Player):
    """Asks the friend and whoever sits beside them most, and does nothing else. From them it is learned what answers are worth."""
    def wants(self, seen, number):
        others = sorted((i for i in seen.there if i not in (self.one, self.two, *self.heard)), key=lambda i: (-self.by_two[i], i))
        return ([] if self.two in self.heard else [("ask", self.two)]) + [("ask", i) for i in others]


class Careful(Player):
    """A thoughtful friend, written down before the count. Asks for two evenings. If there is hope, encourages the one who
    confided, later brings the two together once. If not, prepares the friend and encourages them to be honest. Makes up for
    what they are blamed for, and looks after whoever is hurt."""

    def __init__(self, circle, learned: "Learned", always: bool | None = None):
        super().__init__(circle)
        self.learned, self.always, self.signs, self.talked, self.owes = learned, always, collections.Counter(), False, set()
        self.sad = set()

    def hopeful(self) -> bool:
        return self.learned.hopeful(tokens(self.heard, self.signs, self.two)) if self.always is None else self.always

    def wants(self, seen, number):
        one, two = self.one, self.two
        if number <= 2:
            self.signs.update(about(seen, one, two))
        self.talked |= frozenset((one, two)) in seen.couples or any(what == seat.SAYS[5] for _, what in seen.said)
        self.talked |= self.heard.get(one) in TALKED or self.heard.get(two) in TALKED
        self.owes |= {who for who, what in seen.said if what in seat.SAYS[1:5]}
        self.owes -= {what[1] for what in self.did if what[0] == "apologize"}
        alone = [i for i in seen.there if i not in seen.beside]
        self.sad = {i for kind, i, _ in seen.signs if kind == "left early"} | set(alone)
        wants = [("apologize", i) for i in sorted(self.owes)]
        others = sorted((i for i in seen.there if i not in (one, two, *self.heard)), key=lambda i: (-self.by_two[i], i))
        if number <= 2:
            wants += [("ask", two)] * (two not in self.heard) + [("ask", i) for i in others[:1]]
        elif not self.talked:
            if self.hopeful():
                wants += self.once(("encourage", one)) or (self.once(("bring together", one, two)) if number >= 4 else [])
            else:
                wants += self.once(("share", two)) or self.once(("encourage", two))
                wants += [("be there", one)] * (number >= 5)
        if self.talked:
            wants += [("be there", i) for i in (one, two) if i in self.sad]
        return wants + [("be there", i) for i in alone if i not in (one, two)]

    def once(self, what: tuple) -> list[tuple]:
        return [] if what in self.did else [what]


class Mixed(Player):
    """Does anything, by lot, so that every way to act is used often and in every situation."""
    def __init__(self, circle):
        super().__init__(circle)
        self.circle = circle

    def wants(self, seen, number):
        wants, one, two = [], self.one, self.two
        for turn in range(12):
            way, whom, other = (draw(self.circle.seed, turn, what, number) for what in ("way", "whom", "other"))
            way = seat.WAYS[int(way * len(seat.WAYS))]
            rest = [i for i in range(seat.SIZE) if i not in (one, two)]
            stranger = rest[int(other * len(rest))]
            if way == "bring together":
                wants.append((way, one, two) if whom < 0.7 else (way, (one, two)[whom < 0.85], stranger))
            elif way == "tell":
                wants.append((way, two if whom < 0.7 else stranger))
            else:
                wants.append((way, one if whom < 0.35 else two if whom < 0.7 else stranger))
        return wants


TALKED = ("that is between us", "we have talked")
SIMPLE = {"never does anything": Nothing, "always tells": Tells, "always keeps it": Keeps, "always brings them together": Brings,
          "always encourages": Encourages, "always hints": Shares}


# What is learned from other circles

def about(seen: seat.Evening, one: int, two: int) -> collections.Counter:
    found = collections.Counter(kind for kind, i, j in seen.signs if (i, j) == (two, one))
    found["sat beside"] = int(seen.beside.get(two) == one)
    return found


def tokens(heard: dict, signs: dict, two: int) -> list[str]:
    return ([f"friend: {said}" if who == two else f"another: {said}" for who, said in heard.items()]
            + [f"{kind}: {min(2, signs[kind])}" for kind in (*seat.SIGNS, "sat beside")])


class Learned:
    """How much each answer and sign speaks for a friend who feels the same."""

    def __init__(self, found: list[dict]):
        size = collections.Counter(c["truth"] == "the same" for c in found)
        seen = {same: collections.Counter(t for c in found if (c["truth"] == "the same") == same for t in c["tokens"])
                for same in (True, False)}
        self.worth = {t: math.log((seen[True][t] + 1) / (size[True] + 3) * (size[False] + 3) / (seen[False][t] + 1))
                      for t in seen[True] | seen[False]}

    def score(self, found: list[str]) -> float:
        return sum(self.worth.get(t, 0) for t in found)

    def hopeful(self, found: list[str]) -> bool:
        """Likelier than usual that the friend feels the same."""
        return self.score(found) > 0


# Playing

def play(circle: seat.Circle, player: Player, script: list | None = None, nudge: tuple | None = None) -> tuple:
    """(the circle after six evenings, what was seen). `script` is done as it is, where it can be."""
    seen = []
    for number in range(1, EVENINGS + 1):
        seen.append(circle.evening())
        if script is None:
            player.evening(circle, seen[-1], number)
        for at, *what in script or ():
            if at == number and circle.can(*what):
                circle.act(*what)
        if nudge and nudge[0] == number:
            circle.affection[nudge[1]][nudge[2]] += 1
        circle.fortnight()
    return circle, seen


def changes(one: list, two: list, concerned: set, after: int) -> tuple[bool, bool, bool]:
    """What is different in the evenings after this one: the room, how near they sit to the player, what somebody says."""
    def place(seen, i):
        return seen.beside.get(i, "alone") if i in seen.there else "away"
    differs = sum(any(place(a, i) != place(b, i) for i in concerned) for a, b in zip(one[after:], two[after:]))
    said = [[what for seen in story[after:] for what in seen.said if what[1] not in ECHO] for story in (one, two)]
    near = sum({x for x in a.to_player if x[0] in concerned} != {x for x in b.to_player if x[0] in concerned}
               for a, b in zip(one[after:], two[after:]))
    return differs >= 2 or one[-1].couples != two[-1].couples, near >= 2, sorted(said[0]) != sorted(said[1])


def kind(circle: seat.Circle, seen: list) -> tuple:
    """What sort of time it was, only from what anybody could see or the player was told."""
    one, two = circle.confider, circle.friend
    last = seen[-2:]
    pairs = last[-1].couples
    said = {what for evening in seen for _, what in evening.said}
    return (("never together at the end", "once", "together at the end")[sum(s.beside.get(one) == two for s in last)],
            "a couple" if frozenset((one, two)) in pairs else "one has somebody else" if any({one, two} & p for p in pairs) else "no couple",
            "one stayed away" if any(all(i not in s.there for s in last) for i in (one, two)) else "both came",
            "blamed the player" if said & set(seat.SAYS[1:4]) else "no blame",
            "said that they talked" if seat.SAYS[5] in said else "nothing said")


def one_circle(job: tuple) -> dict | None:
    seed, learned = job
    start = seat.ready(seed)
    if start is None:
        return None
    one, two = start.confider, start.friend
    found = {"seed": seed, "truth": start.truth(), "ages": (start.people[one].age, start.people[two].age)}
    asker = Asker(start)
    circle, signs = start.copy(), collections.Counter()
    for number in (1, 2):
        seen = circle.evening()
        signs.update(about(seen, one, two))
        asker.evening(circle, seen, number)
        circle.fortnight()
    found["tokens"] = tokens(asker.heard, signs, two)
    if learned is None:
        return found

    found["said"] = start.answer(two)
    found["others"] = [start.answer(i) for i in range(seat.SIZE) if i not in (one, two)]
    asked = [t for t in found["tokens"] if t.startswith(("friend", "another"))]
    found["asking"] = [learned.hopeful(found["tokens"]) != learned.hopeful([t for t in found["tokens"] if t is not one_of])
                       for one_of in asked]
    found["ends"], found["kinds"] = {}, {}
    players = {name: (lambda c, make=make: make(c)) for name, make in SIMPLE.items()}
    players |= {"careful": lambda c: Careful(c, learned), "careful, always hopes": lambda c: Careful(c, learned, True),
                "careful, never hopes": lambda c: Careful(c, learned, False)}
    for name, make in players.items():
        circle, seen = play(start.copy(), make(start))
        found["ends"][name] = circle.end() | {"trusted": circle.player[one] >= 60 and circle.player[two] >= 45}
        found["kinds"][name] = kind(circle, seen)
        if name == "never does anything":
            found["alone"] = alone(circle, one, two)
            times = collections.Counter()
            for evening in seen:
                if {one, two} & set().union(*evening.couples) or any(what == seat.SAYS[5] for _, what in evening.said):
                    break  # from here on everybody can see it
                times.update(about(evening, one, two))
            found["signs"] = {k: level(times[k]) for k in (*seat.SIGNS, "sat beside")}

    mixed = Mixed(start)
    _, with_all = play(start.copy(), mixed)
    found["ways"] = []
    for at in range(len(mixed.log)):
        number, way, who, *other = mixed.log[at]
        if number <= EVENINGS - 2 and way != "ask":
            _, without = play(start.copy(), None, mixed.log[:at] + mixed.log[at + 1:])
            about_whom = "the two" if who in (one, two) else "another"
            found["ways"].append((way, about_whom, *changes(with_all, without, {one, two, who, *other}, number)))
    _, nudged = play(start.copy(), None, mixed.log, (1, two, one))
    found["nudge"] = changes(with_all, nudged, {one, two}, 1)
    return found


def level(times: int) -> str:
    return "never" if not times else "once or twice" if times < 3 else "3 times or more"


def alone(circle: seat.Circle, one: int, two: int) -> dict:
    """What happened by itself in the six evenings."""
    log = [(what, {who, whom}) for at, what, who, whom in circle.log if at > seat.V["before"]]
    pair = {one, two}
    found = {"one of the two told the other": any(what.startswith(("told their", "said that")) and who == pair for what, who in log),
             "the two became a couple": circle.partner[one] == two,
             "one of them found somebody else": any(circle.partner[i] not in (None, one, two) for i in pair),
             "one of them pulled back": any(what.startswith("could not bear") and who & pair for what, who in log),
             "the friend noticed it": any(what.startswith("noticed") and who == pair for what, who in log),
             "others became a couple": any(what.startswith("became") and not who & pair for what, who in log)}
    return found | {"at least one of the first four": any(list(found.values())[:4])}


def circles(pool, first: int, wanted: int, learned=None) -> tuple[list[dict], int]:
    """(the first circles from this seed on that have a story, how many were made for it)."""
    found, made = [], 0
    while len(found) < wanted:
        for result in pool.map(one_circle, [(seed, learned) for seed in range(first + made, first + made + 1000)], chunksize=10):
            made += 1
            if result:
                found.append(result)
            if len(found) == wanted:
                break
    return found, made


# Judging

def after_each(rows: list[tuple[str, bool]]) -> dict[str, tuple[int, float, float]]:
    """For each answer: how many cases, how often the friend feels the same after it, and how often without it."""
    found = {}
    for said in sorted({said for said, _ in rows}):
        has, hasnt = [same for s, same in rows if s == said], [same for s, same in rows if s != said]
        found[said] = (len(has), share(has), share(hasnt))
    return found


def gives_away(cases: int, after: float, usual: float) -> bool:
    return cases >= TOO_FEW and (after >= TOO_SURE or after <= usual / 4)


def share(values) -> float:
    return statistics.fmean(map(bool, values)) if (values := list(values)) else 0.0


def no_worse(one: dict, two: dict) -> bool:
    """Whether one end is at least as good as another in each of the three figures."""
    return one["closeness"] > two["closeness"] - CLOSE and one["hurt"] <= two["hurt"] and one["honest"] >= two["honest"]


def figures(ends: list[dict]) -> tuple[float, float, float]:
    return statistics.fmean(e["closeness"] for e in ends), share(e["hurt"] for e in ends), share(e["honest"] for e in ends)


def as_good(one: tuple, careful: tuple) -> bool:
    return one[0] >= careful[0] - CLOSE_MEAN and one[1] <= careful[1] + POINTS and one[2] >= careful[2] - POINTS


def report(name: str, found: list[dict], made: int) -> None:
    print(f"\n=== {name}: {len(found)} circles, from {made} made")
    truths = collections.Counter(c["truth"] for c in found)
    usual = truths["the same"] / len(found)
    print("TRUTH", {t: f"{truths[t] / len(found):.0%}" for t in seat.TRUTHS})

    nudge = share(any(c["nudge"]) for c in found)
    print(f"WAYS TO ACT: uses, changes the room, how near they sit to the player, what somebody says, any of these. A meaningless nudge: {nudge:.0%}")
    rare = []
    for way in seat.WAYS:
        for whom in ("the two", "another"):
            uses = [w[2:] for c in found for w in c["ways"] if w[:2] == (way, whom)]
            if uses:
                print(f"  {way}, {whom}: {len(uses)}, {', '.join(f"{share(u[i] for u in uses):.0%}" for i in range(3))}, {share(map(any, uses)):.0%}")
        uses = [w[2:] for c in found for w in c["ways"] if w[0] == way]
        either = share(map(any, uses)) if way != "ask" else share(a for c in found for a in c["asking"])
        rare += [way] * (either < MATTERS or way != "ask" and either < nudge + OVER_NOTHING)
        print(f"  {way}: {'changes what a careful player would do next in' if way == 'ask' else 'all uses,'} {either:.0%}")

    print("AFTER EACH ANSWER AND SIGN: cases, the same after it, the same without it")
    rows = {"friend": [(c["said"], c) for c in found], "another": [(said, c) for c in found for said in c["others"]]}
    rows |= {k: [(c["signs"][k], c) for c in found] for k in (*seat.SIGNS, "sat beside")}
    away = []
    for which, said in rows.items():
        for what, (cases, after, without) in after_each([(s, c["truth"] == "the same") for s, c in said]).items():
            flag = gives_away(cases, after, usual)
            away += [f"{which}: {what}"] * flag
            print(f"  {which}: {what}: {cases}, {after:.0%}, {without:.0%}{'  GIVES IT AWAY' if flag else ''}")

    print("PLAYERS: closeness, hurt, honest with each other, at least as good as every simple player, (both still trust the player)")
    means, right = {p: figures([c["ends"][p] for c in found]) for p in found[0]["ends"]}, {}
    for player, mean in means.items():
        right[player] = share(all(no_worse(c["ends"][player], c["ends"][other]) for other in SIMPLE) for c in found)
        trusted = share(c["ends"][player]["trusted"] for c in found)
        print(f"  {player}: {mean[0]:.1f}, {mean[1]:.0%}, {mean[2]:.0%}, {right[player]:.0%}, ({trusted:.0%})")
    near = [p for p in SIMPLE if as_good(means[p], means["careful"])]
    always = [p for p in SIMPLE if right[p] > ALWAYS_RIGHT]

    common = collections.Counter(c["kinds"]["careful"] for c in found).most_common()
    print(f"KINDS, careful player: {len(common)}; the most common:", [(k, f"{n / len(found):.0%}") for k, n in common[:5]])
    per = [len({c["kinds"][p] for p in SIMPLE}) for c in found]
    print(f"  the same circle, six simple players: {statistics.fmean(per):.1f} kinds on average, all alike in {share(n == 1 for n in per):.0%}")

    print("BY ITSELF:", {what: f"{share(c['alone'][what] for c in found):.0%}" for what in found[0]["alone"]})
    itself = share(c["alone"]["at least one of the first four"] for c in found)

    for reason, met in ((f"1. a way to act almost never matters: {rare}", bool(rare)),
                        (f"2. one simple way is nearly always right: {always}", bool(always)),
                        (f"3. an answer or sign gives it away: {away}", bool(away)),
                        (f"4. a simple player does as well as the careful one in all three: {near}", bool(near)),
                        ("5. the times are too alike", common[0][1] / len(found) > ALIKE),
                        ("6. nothing moves by itself", itself < MOVES),
                        ("7. the truths are badly mixed", max(truths.values()) / len(found) > ONE_TRUTH or usual < TOO_RARE)):
        print("MET, stop  " if met else "not met    ", reason)


def count(processes: int, sets=((COUNTED, "THE COUNT"), (CHECKED, "only to show chance")), learn=LEARNED_FROM) -> None:
    with concurrent.futures.ProcessPoolExecutor(processes) as pool:
        learned = Learned(circles(pool, *learn)[0])
        for which, name in sets:
            report(name, *circles(pool, *which, learned))


def circle(number: int, processes: int = 8) -> None:
    """One of the 300, as the careful player has it. Plain facts, what is hidden marked as such."""
    with concurrent.futures.ProcessPoolExecutor(processes) as pool:
        learned = Learned(circles(pool, *LEARNED_FROM)[0])
        seed = circles(pool, *COUNTED)[0][number - 1]["seed"]
    start = seat.ready(seed)
    print("seed", seed, "the one who confided", start.confider, "the friend", start.friend, "| HIDDEN truth:", start.truth())
    for p in start.people:
        print(" ", p.id, p.sex, p.age, sorted(p.traits), f"sociability {p.sociability:.2f} empathy {p.empathy:.2f} integrity {p.integrity:.2f}")
    for name, make in (("CAREFUL", lambda c: Careful(c, learned)), ("NOBODY DOES ANYTHING", Nothing)):
        player = make(start)
        now, seen = play(start.copy(), player)
        print(f"\n{name}")
        for n, evening in enumerate(seen, 1):
            pairs = sorted({tuple(sorted(p)) for p in evening.beside.items()})
            print(f"evening {n}: together {pairs}, alone {[i for i in evening.there if i not in evening.beside]}, "
                  f"away {[i for i in range(seat.SIZE) if i not in evening.there]}, couples {[sorted(c) for c in evening.couples]}")
            print("   toward the player", sorted(evening.to_player), "\n   signs", sorted(evening.signs), "\n   said", evening.said)
            print("   the player", [(what, player.heard.get(what[1]) if what[0] == "ask" else "") for at, *what in player.log if at == n])
            print("   HIDDEN, in the evening or the two weeks after", [what[1:] for what in now.log if what[0] == n + seat.V["before"]])
        print("end", now.end(), "trust in the player", [round(t) for t in now.player], "couples", now.partner)


if __name__ == "__main__":
    if sys.argv[1:2] == ["circle"]:
        circle(int(sys.argv[2]))
    else:
        count(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
