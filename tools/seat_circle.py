"""The seat: a small circle of eight adults that lives by rules (step 1 of docs/superpowers/specs/2027-01-01-friends-partners-and-who-knows-what.md, section 11). Marked EXAMPLE.

Outside the game: it changes no rule of the engine, reads no world and saves nothing. There is no page and no line.
tools/seat_count.py counts 300 of these circles.

Every two weeks the circle meets for an evening in a diner. Two years of evenings pass first. Then somebody tells the player that
they want more from their best friend, and twelve evenings follow. All draws are keyed to who and when, so asking and watching
change nothing, and the same things told give the same circle. All numbers are first guesses in tools/seat/values.json.
"""
import copy
import dataclasses
import json
import pathlib

from origin.engine.rng import draw, draw_many
from origin.engine.social_rules import TRAITS

VALUES = json.loads((pathlib.Path(__file__).parent / "seat" / "values.json").read_text("utf-8"))
SIZE = 8
IN_LOVE, A_LITTLE, SURE_ENOUGH = 50, 20, 60
TRUTHS = ("the same", "nothing", "somebody else", "already knows and avoids it")
FRIEND_SAYS = ("just a friend", "joke", "avoid", "has wondered", "there is somebody")
OTHERS_SAY = ("thinks so", "maybe", "does not think so", "somebody else", "will not say")
SIGNS = ("kept a seat", "looked over", "left early")
# The confirmed shares of whom adults are attracted to (M3 design, section 4): only the other sex, mostly, both equally,
# mostly the same, only the same, nobody.
SHARES = {"f": (0.77, 0.14, 0.05, 0.015, 0.015, 0.01), "m": (0.905, 0.045, 0.01, 0.01, 0.02, 0.01)}


@dataclasses.dataclass(frozen=True)
class Person:
    id: int
    sex: str
    age: int
    preference: int
    traits: frozenset
    sociability: float
    integrity: float
    empathy: float


@dataclasses.dataclass(frozen=True)
class Evening:
    """What anybody in the room could see."""
    there: tuple
    beside: dict
    signs: frozenset  # (which of SIGNS, who, about whom)


def moved(belief: float, share: float, true: bool) -> float:
    """A belief after something that speaks for it or against it."""
    return belief + (100 - belief) * share if true else belief * (1 - share)


def likes(person: Person, sex: str) -> float:
    """How often this person can be drawn to somebody of this sex: 0, the share for "mostly", or 1."""
    same, mostly = sex == person.sex, VALUES["mostly"]
    return ((0, 1), (mostly, 1), (1, 1), (1, mostly), (1, 0), (0, 0))[person.preference][0 if same else 1]


def pick(weights: dict, roll: float) -> str:
    left = roll * sum(weights.values())
    for name, weight in weights.items():
        left -= weight
        if left < 0:
            return name
    return name


def table(value=0.0) -> list[list]:
    return [[value] * SIZE for _ in range(SIZE)]


class Circle:
    def __init__(self, seed: int):
        self.seed, self.at = seed, 0
        self.people = [self._person(i) for i in range(SIZE)]
        self.affection, self.trust, self.familiarity = table(), table(), table()
        self.liking, self.pull, self.interest = table(), table(), table()
        self.hurt, self.avoids = table(), table(0)
        self.belief = [table(VALUES["starts"]["belief"]) for _ in range(SIZE)]  # [who][that she wants more][from him]
        self.seen_at = {}  # when somebody last let a kind of sign count
        self.keeps = [set() for _ in range(SIZE)]  # whose secrets they were asked to keep
        self.partner = [None] * SIZE
        self.asked_at = {}  # when somebody was told "give me time"
        for one in self.people:
            for two in self.people:
                if one is two:
                    continue
                i, j = one.id, two.id
                a, t, liking, pull, can = draw_many(seed, i, "start", j, 5)
                known = draw(seed, min(i, j), "known", max(i, j))
                # The first two have been friends since school.
                starts = VALUES["old_friends" if {i, j} == {0, 1} else "starts"]
                self.affection[i][j] = self._between(starts["affection"], a)
                self.trust[i][j] = self._between(starts["trust"], t)
                self.familiarity[i][j] = self._between(starts["familiarity"], known)
                self.liking[i][j] = self._between(starts["liking"], liking)
                if can < likes(one, two.sex):
                    self.pull[i][j] = 100 * pull ** VALUES["pull_power"]
        self.highest = copy.deepcopy(self.affection)
        self.confider = self.friend = None

    @staticmethod
    def _between(limits: list, roll: float) -> float:
        low, high = limits
        return low + (high - low) * roll

    def _person(self, i: int) -> Person:
        sex, age, whom, social, honest, feeling = draw_many(self.seed, i, "person", 0, 6)
        sex = "f" if sex < 0.5 else "m"
        traits, block = set(), 0
        while len(traits) < 3:
            traits.add(1 + int(draw(self.seed, i, "trait", block) * 72))
            block += 1
        names = frozenset(name for name, number in TRAITS.items() if number in traits)
        preference = int(pick(dict(enumerate(SHARES[sex])), whom))
        return Person(i, sex, 22 + int(age * 16), preference, names, social, honest, feeling)

    def roll(self, who: int, what: str, whom: int = 0) -> float:
        return draw(self.seed, who * SIZE + whom, what, self.at)

    # What people feel

    def in_love(self, i: int, j: int) -> bool:
        return self.interest[i][j] >= IN_LOVE

    def loves_most(self, i: int) -> int | None:
        best = max((j for j in range(SIZE) if j != i), key=lambda j: self.interest[i][j])
        return best if self.in_love(i, best) else None

    def uneasy(self, i: int, j: int) -> bool:
        """i believes that j wants more, and doesn't want it."""
        return self.belief[i][j][i] >= SURE_ENOUGH and self.interest[i][j] < A_LITTLE

    def friends(self, i: int, j: int) -> bool:
        return self.affection[i][j] >= 60 and self.familiarity[i][j] >= 50

    def truth(self) -> str:
        """What the friend really feels for whoever told the player."""
        one, two = self.confider, self.friend
        if self.loves_most(two) == one:
            return "the same"
        if self.belief[two][one][two] >= SURE_ENOUGH:
            return "already knows and avoids it"
        return "nothing" if self.loves_most(two) is None else "somebody else"

    # An evening

    def _wants(self, i: int, j: int) -> float:
        """How much i would like to sit beside j."""
        wants, person = VALUES["wants"], self.people[i]
        value = self.affection[i][j] + wants["interest"] * self.interest[i][j]
        if self.in_love(i, j) and self.belief[i][j][i] < 30 and ("Reserved" in person.traits or person.sociability < 0.5):
            value -= wants["shy"]
        if self.uneasy(i, j):
            value -= wants["uneasy"]
        if self.avoids[i][j] > 0:
            value -= wants["avoids"]
        if self.partner[i] == j:
            value += wants["partner"]
        return value + wants["chance"] * self.roll(i, "wants", j)

    def evening(self) -> Evening:
        """Two weeks, and the evening at their end."""
        self.at += 1
        least, more = VALUES["comes"]
        there = [p.id for p in self.people if self.roll(p.id, "comes") < least + more * p.sociability]
        there.sort(key=lambda i: self.roll(i, "arrives"))
        beside, kept = self._seats(there)
        signs = self._signs(there, beside, kept)
        self._time_passes(beside)
        self._teasing(there, beside)
        self._notice(there, beside, signs)
        self._secrets()
        self._moves()
        return Evening(tuple(there), beside, frozenset(signs))

    def _seats(self, there: list[int]) -> tuple[dict, dict]:
        beside, alone, kept = {}, [], {}
        for place, i in enumerate(there):
            free = [j for j in alone if kept.get(j, i) == i]
            best = max(free, key=lambda j: self._wants(i, j), default=None)
            if best is not None and self._wants(i, best) > VALUES["wants"]["alone"] + VALUES["wants"]["chance"] * self.roll(i, "alone"):
                beside[i], beside[best] = best, i
                alone.remove(best)
                continue
            alone.append(i)
            later = there[place + 1:]
            if later:
                whom = max(later, key=lambda j: self._wants(i, j))
                keeps = VALUES["keeps_seat"]
                if self.friends(i, whom) and self.roll(i, "keeps") < keeps["any"] + keeps["in_love"] * self.in_love(i, whom):
                    kept[i] = whom
        return beside, kept

    def _signs(self, there: list[int], beside: dict, kept: dict) -> set:
        signs, looks, leaves = {("kept a seat", i, j) for i, j in kept.items()}, VALUES["looks"], VALUES["leaves"]
        for i in there:
            for j in there:
                if i == j or beside.get(i) == j:
                    continue
                chance = looks["any"] + looks["in_love"] * self.in_love(i, j) + looks["friend"] * self.friends(i, j) + looks["uneasy"] * self.uneasy(i, j)
                looks_over, goes = draw_many(self.seed, i * SIZE + j, "signs", self.at, 2)
                if looks_over < chance:
                    signs.add(("looked over", i, j))
                chance = (leaves["any"] + leaves["avoids"] * (self.avoids[i][j] > 0 or self.uneasy(i, j))
                          + leaves["in_love_and_other_beside"] * (self.in_love(i, j) and j in beside)
                          + leaves["reserved"] * ("Reserved" in self.people[i].traits))
                if goes < chance:
                    signs.add(("left early", i, j))
        return signs

    def _time_passes(self, beside: dict) -> None:
        grows, fades = VALUES["grows"], VALUES["fades"]
        for i in range(SIZE):
            for j in range(SIZE):
                if i == j:
                    continue
                if beside.get(i) == j:
                    self.affection[i][j] += grows["affection"] * (self.liking[i][j] - self.affection[i][j])
                    self.trust[i][j] += max(0, grows["trust"] * (grows["trust_to"] - self.trust[i][j]))
                    self.familiarity[i][j] += grows["familiarity"] * (100 - self.familiarity[i][j])
                    self.hurt[i][j] = max(0, self.hurt[i][j] - VALUES["heals_beside"])
                    speed = grows["interest_beside"]
                else:
                    self.affection[i][j] *= 1 - fades["affection"]
                    self.familiarity[i][j] *= 1 - fades["familiarity"]
                    speed = grows["interest_apart"]
                self.highest[i][j] = max(self.highest[i][j], self.affection[i][j])
                self.affection[i][j] = max(self.affection[i][j], self.highest[i][j] / 2)
                self.interest[i][j] += speed * (self.pull[i][j] - self.interest[i][j])
                self.avoids[i][j] = max(0, self.avoids[i][j] - 1)

    def _teasing(self, there: list[int], beside: dict) -> None:
        """Somebody jokes that two good friends will marry one day. Both answer, and whoever is there hears it."""
        for one, two in beside.items():
            if one > two or not (self.friends(one, two) and self.friends(two, one)) or self.partner[one] == two:
                continue
            if self.roll(one, "teased", two) >= VALUES["teased"]:
                continue
            for i, j in ((one, two), (two, one)):
                state = "in love" if self.in_love(i, j) else "a little" if self.interest[i][j] >= A_LITTLE else "nothing"
                said = pick(VALUES["teased_says"][state], self.roll(i, "teased says", j))
                for z in there:
                    if z != i:
                        share = self.trust[z][i] / 100 if said == "deny" else VALUES["sign"]
                        self.belief[z][i][j] = moved(self.belief[z][i][j], share, said == "silent")

    def _notice(self, there: list[int], beside: dict, signs: set) -> None:
        """A sign moves everybody who sees it a little. One kind counts again only after half a year."""
        found = [(kind, i, j, kind != "left early") for kind, i, j in sorted(signs)]
        found += [("beside another", i, j, False) for i in there for j in there
                  if i != j and i in beside and beside[i] != j and j not in beside]
        for kind, i, j, true in found:
            for z in there:
                if z != i and self.at - self.seen_at.get((z, kind, i, j), -99) >= VALUES["sign_again"]:
                    self.seen_at[z, kind, i, j] = self.at
                    self.belief[z][i][j] = moved(self.belief[z][i][j], VALUES["sign"], true)

    def _secrets(self) -> None:
        for i in range(SIZE):
            love = self.loves_most(i)
            if love is None or self.partner[i] == love:
                continue
            z = max((z for z in range(SIZE) if z not in (i, love)), key=lambda z: self.trust[i][z])
            traits = self.people[i].traits
            chance = VALUES["confides"] * (0.5 if "Reserved" in traits else 1) * (1.4 if "Outgoing" in traits else 1)
            if self.trust[i][z] >= 60 and i not in self.keeps[z] and self.roll(i, "confides") < chance:
                self.keeps[z].add(i)
                self.belief[z][i][love] = moved(self.belief[z][i][love], self.trust[z][i] / 100, True)
        for z in range(SIZE):
            for i in sorted(self.keeps[z]):
                love = self.loves_most(i)
                if love in (None, z) or self.belief[z][i][love] < SURE_ENOUGH:
                    continue
                if self.roll(z, "passes on", i) < VALUES["passes_on"] * 2 * (1 - self.people[z].integrity):
                    self.belief[love][i][love] = moved(self.belief[love][i][love], self.trust[love][z] / 200, True)

    def _moves(self) -> None:
        """Somebody shows what they feel, when they believe there is a chance. A couple may part."""
        for i in range(SIZE):
            j = self.partner[i]
            if j is not None:
                if i < j and min(self.interest[i][j], self.interest[j][i]) < 30 and self.roll(i, "parts") < VALUES["parts"]:
                    self.partner[i] = self.partner[j] = None
                continue
            j = self.loves_most(i)
            if j is None or self.partner[j] is not None or self.at - self.asked_at.get((i, j), -99) < VALUES["time"]["again"]:
                continue
            traits = self.people[i].traits
            chance = VALUES["shows"] * (self.belief[i][j][i] / 100) ** 2
            chance *= (2 if "Impulsive" in traits else 1) * (0.5 if "Reserved" in traits else 1)
            if self.roll(i, "shows") < chance:
                self.belief[j][i][j] = 100
                self._answered(i, j)

    def _answered(self, i: int, j: int) -> None:
        """j knows what i feels, and answers."""
        if self.partner[i] is not None or self.partner[j] is not None:
            yes = False
        else:
            love = self.loves_most(j)
            settles = (love is not None and love != i and self.interest[j][i] >= 30 and self.belief[j][love][j] < 20
                       and self.roll(j, "settles", i) < VALUES["settles"])
            yes = love == i or settles
        if yes:
            self.partner[i], self.partner[j] = j, i
            self.belief[i][j][i] = self.belief[j][i][j] = 100
        elif self.interest[j][i] >= A_LITTLE and self.partner[j] is None:
            self.pull[j][i] = min(100, self.pull[j][i] + VALUES["time"]["pull"])
            self.asked_at[i, j] = self.at
        else:
            self._refused(i, j, 1)

    def _refused(self, i: int, j: int, part: float) -> None:
        refused = VALUES["refused"]
        self.hurt[i][j] += part * refused["hurt"] * (0.5 + self.interest[i][j] / 200)
        self.pull[i][j] *= refused["pull"]
        self.avoids[i][j] = refused["avoids"]
        if self.people[j].empathy < 0.5:
            self.avoids[j][i] = max(self.avoids[j][i], refused["other_avoids"])
        self.belief[i][j][i] = refused["belief"]

    # The player

    def answer(self, person: int) -> str:
        """What somebody says when the player asks what the friend feels for whoever confided in them."""
        one, two = self.confider, self.friend
        traits, roll = self.people[person].traits, draw(self.seed, person, "answers", 0)
        if person == two:
            truth = self.truth()
            state = {"the same": "the same", "somebody else": "somebody else", "already knows and avoids it": "knows"}.get(
                truth, "a little" if self.interest[two][one] >= A_LITTLE else "nothing")
            weights = dict(VALUES["friend_says"][state])
            weights["avoid"] *= 2 if "Reserved" in traits else 1
            weights["joke"] *= 1.4 if "Outgoing" in traits else 1
            if state == "the same":
                weights["just a friend"] *= 1.4 - 0.8 * self.people[two].integrity
            return pick(weights, roll)
        silent = VALUES["others_say"]
        chance = silent["asked_to_keep"] if self.keeps[person] & {one, two} else silent[
            "reserved" if "Reserved" in traits else "any"]
        if roll < chance:
            return "will not say"
        belief = self.belief[person][two]
        if max(belief[j] for j in range(SIZE) if j not in (one, two)) >= max(SURE_ENOUGH, belief[one]):
            return "somebody else"
        return "thinks so" if belief[one] >= SURE_ENOUGH else "maybe" if belief[one] >= 30 else "does not think so"

    def hear_from_player(self, listener: int, i: int, j: int, named: bool) -> None:
        share = VALUES["trust_in_player"] / 200 * (1 if named else 0.5)
        self.belief[listener][i][j] = moved(self.belief[listener][i][j], share, True)

    def tell(self, listener: int, i: int, j: int, named: bool) -> str:
        """The player tells `listener` that i wants more from j. What the listener does about it."""
        self.hear_from_player(listener, i, j, named)
        if listener != j:
            return "nothing"
        told, traits = VALUES["told"], self.people[j].traits
        ask = told["ask"][0] + told["ask"][1] * self.belief[j][i][j]
        ask *= (1.4 if traits & {"Impulsive", "Diplomatic"} else 1) * (0.5 if "Reserved" in traits else 1)
        ask *= 1.3 if self.in_love(j, i) else 1
        does = pick({"ask": ask, "wait": told["wait"], "nothing": told["nothing"],
                     "draw away": told["draw away"][0 if self.interest[j][i] < A_LITTLE else 1]}, self.roll(j, "told", i))
        if does == "wait":  # what they see now counts anew
            self.seen_at = {key: at for key, at in self.seen_at.items() if key[0] != j or key[2:] != (i, j)}
        elif does == "draw away":
            self.avoids[j][i] = VALUES["drawn_away"]["avoids"]
            self.hurt[i][j] += VALUES["drawn_away"]["hurt"]
        elif does == "ask":
            self._asked(j, i)
        return does

    def _asked(self, j: int, i: int) -> None:
        """j asks i whether it is true that i wants more."""
        admits = VALUES["admits"]
        if self.in_love(i, j):
            chance = admits["start"] + admits["trust"] * (self.trust[i][j] - 50) / 50 + admits["belief"] * self.belief[i][j][i] / 100
            chance += (0.2 if "Impulsive" in self.people[i].traits else 0) - (0.2 if "Reserved" in self.people[i].traits else 0)
            if self.roll(i, "admits", j) < chance:
                self.belief[j][i][j] = moved(self.belief[j][i][j], self.trust[j][i] / 100, True)
                self._answered(i, j)
                return
            self.avoids[i][j] = max(self.avoids[i][j], VALUES["denied"]["avoids"])
        elif self.interest[i][j] >= A_LITTLE:
            self.pull[i][j] = min(100, self.pull[i][j] + VALUES["time"]["pull"])
            return
        self.belief[j][i][j] = moved(self.belief[j][i][j], self.trust[j][i] / 100, False)
        if self.in_love(j, i):
            self.pull[j][i] *= VALUES["denied"]["pull"]
            if not self.in_love(i, j):
                self._refused(j, i, 0.5)

    def end(self) -> float:
        """How close the two are, and whether either was hurt. The player never sees it."""
        one, two, end = self.confider, self.friend, VALUES["end"]
        value = (self.affection[one][two] + self.affection[two][one]) / 2
        value += end["together"] * (self.partner[one] == two)
        return value - end["hurt"] * sum(self.hurt[i][j] >= end["hurt_from"] for i, j in ((one, two), (two, one)))


def ready(seed: int) -> Circle | None:
    """The circle after two years, if somebody in it has this to tell: in love with their best friend, who likes them too, and
    sure enough that it is hopeless. Otherwise None."""
    circle = Circle(seed)
    for _ in range(26 * VALUES["years_before"]):
        circle.evening()
    found = []
    for i in range(SIZE):
        j = max((j for j in range(SIZE) if j != i), key=lambda j: circle.affection[i][j])
        if (circle.partner[i] is None and circle.partner[j] is None and circle.friends(i, j) and circle.friends(j, i)
                and circle.loves_most(i) == j and circle.interest[i][j] >= 60 and circle.belief[i][j][i] < 30):
            found.append((circle.interest[i][j], i, j))
    if not found:
        return None
    _, circle.confider, circle.friend = max(found)
    return circle
