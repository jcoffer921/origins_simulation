"""The seat, second version: what kind of friend is the player? A small circle of eight adults that lives by rules (step 1 of
docs/superpowers/specs/2027-01-01-friends-partners-and-who-knows-what.md, section 11). Marked EXAMPLE, outside the game.

It changes no rule of the engine, reads no world and saves nothing. There is no page and no line. tools/seat_friend_count.py
counts 300 of these circles. The first version (tools/seat_circle.py) is kept for its report.

Six evenings, two weeks apart, two conversations in each. An evening is `evening()`, then up to two `act()`, then `fortnight()`.
All draws are keyed to who and when. Asking and watching change nothing. Numbers: tools/seat/friend.json, first guesses.
"""
import dataclasses
import json
import pathlib

from origin.engine.rng import draw, draw_many
from origin.engine.social_rules import TRAITS
from seat_circle import SHARES, Person, likes, moved, pick

V = json.loads((pathlib.Path(__file__).parent / "seat" / "friend.json").read_text("utf-8"))
SIZE = 8
IN_LOVE, A_LITTLE, SUSPECTS, BELIEVES = 50, 20, 30, 60
WAYS = ("ask", "encourage", "share", "bring together", "tell", "apologize", "be there")
TRUTHS = ("the same", "nothing", "somebody else", "already knows and avoids it")
FRIEND_SAYS = tuple(V["friend_says"]["nothing"])
OTHERS_SAY = ("thinks so", "maybe", "does not think so", "somebody else", "will not say")
SIGNS = ("kept a seat", "looked over", "left early")
SAYS = ("thanks you for keeping it", "says that was not fair", "says you left something out", "feels pushed",
        "asks whether you said anything", "tells you that they have talked", "accepts your apology", "glad you were there")
TO_PLAYER = ("keeps you a seat", "sits further away from you")
NAMED = {"told": SAYS[1], "hinted": SAYS[1], "left out": SAYS[2], "pushed": SAYS[3], "set up": SAYS[3]}


@dataclasses.dataclass(frozen=True)
class Evening:
    """What the player sees and hears without doing anything."""
    there: tuple
    beside: dict
    signs: frozenset  # (which of SIGNS, who, about whom)
    said: tuple  # (who, which of SAYS)
    couples: frozenset
    to_player: frozenset  # (who, which of TO_PLAYER)


def table(value=0.0) -> list[list]:
    return [[value] * SIZE for _ in range(SIZE)]


def between(limits: list, roll: float) -> float:
    return limits[0] + (limits[1] - limits[0]) * roll


class Circle:
    TABLES = ("affection", "trust", "liking", "pull", "interest", "hurt", "avoids", "highest")
    LISTS = ("partner", "courage", "strain", "asked_back", "player", "log")
    SETS = ("seen", "honest", "spoke", "private", "brought")

    def __init__(self, seed: int):
        self.seed, self.at = seed, 0
        self.people = [self._person(i) for i in range(SIZE)]
        for name in self.TABLES:
            setattr(self, name, table())
        self.belief = [table() for _ in range(SIZE)]  # [who][that she wants more][from him]
        self.partner, self.strain = [None] * SIZE, [0.0] * SIZE
        self.courage = [self._base(i) for i in range(SIZE)]
        self.asked_back = [False] * SIZE
        self.player = [between(V["player"]["trust"], draw(seed, i, "trusts player", 0)) for i in range(SIZE)]
        self.log = []  # (when, what, who, whom): facts, for the written example only
        self.seen, self.honest, self.spoke, self.private, self.brought = set(), set(), set(), set(), set()
        self.present = ()  # who is there this evening
        self.last = {}  # who sat beside whom on the last evening
        self.again = {}  # (i, j): until when i gives j time
        self.done = [{} for _ in range(SIZE)]  # what the player did that touches somebody: {what: whether they know it}
        self.says = []  # what somebody will say to the player when they next meet
        self.told = {}  # who was told or understood that i wants j: {(listener, i, j): "told" or "hinted"}
        self.asked = None  # the evening on which the one who confided asked whether the player said anything
        self.confider = self.friend = None
        for one in self.people:
            i = one.id
            for two in self.people:
                j = two.id
                if i == j:
                    continue
                old = {i, j} == {0, 1}  # friends since school
                starts = V["old_friends" if old else "starts"]
                a, t, liking, pull, can, part, guess = draw_many(seed, i, "start", j, 7)
                self.affection[i][j] = self.highest[i][j] = between(starts["affection"], a)
                self.trust[i][j], self.liking[i][j] = between(starts["trust"], t), between(starts["liking"], liking)
                if can < likes(one, two.sex):
                    self.pull[i][j] = 100 * pull ** V["pull_power"]["friends" if old else "others"]
                    self.interest[i][j] = self.pull[i][j] * between(V["interest_part"], part)
                for z in range(SIZE):
                    if z != i:
                        self.belief[z][i][j] = between(V["starts"]["belief"], draw(seed, z * 64 + i * 8 + j, "guess", 0))

    def _person(self, i: int) -> Person:
        sex, age, whom, social, honest, feeling = draw_many(self.seed, i, "person", 0, 6)
        sex, traits, block = "f" if sex < 0.5 else "m", set(), 0
        while len(traits) < 3:
            traits.add(1 + int(draw(self.seed, i, "trait", block) * 72))
            block += 1
        return Person(i, sex, 22 + int(age * 16), int(pick(dict(enumerate(SHARES[sex])), whom)),
                      frozenset(name for name, number in TRAITS.items() if number in traits), social, honest, feeling)

    def copy(self) -> "Circle":
        new = object.__new__(Circle)
        new.__dict__.update(self.__dict__)
        for name in self.TABLES:
            setattr(new, name, [row[:] for row in getattr(self, name)])
        for name in self.LISTS + ("says",):
            setattr(new, name, getattr(self, name)[:])
        for name in self.SETS + ("last", "again", "told"):
            setattr(new, name, getattr(self, name).copy())
        new.belief = [[row[:] for row in rows] for rows in self.belief]
        new.done = [known.copy() for known in self.done]
        return new

    def roll(self, who: int, what: str, whom: int = 0) -> float:
        return draw(self.seed, who * SIZE + whom, what, self.at)

    def note(self, what: str, who: int, whom: int | None = None) -> None:
        self.log.append((self.at, what, who, whom))

    # What people feel

    def in_love(self, i: int, j: int) -> bool:
        return self.interest[i][j] >= IN_LOVE

    def loves_most(self, i: int) -> int | None:
        best = max((j for j in range(SIZE) if j != i), key=lambda j: self.interest[i][j])
        return best if self.in_love(i, best) else None

    def uneasy(self, i: int, j: int) -> bool:
        """i believes that j wants more, doesn't want it, and it has never been said."""
        return self.belief[i][j][i] >= BELIEVES and self.interest[i][j] < A_LITTLE and frozenset((i, j)) not in self.honest

    def friends(self, i: int, j: int) -> bool:
        return self.affection[i][j] >= 60

    def truth(self) -> str:
        one, two = self.confider, self.friend
        if self.loves_most(two) == one:
            return "the same"
        if self.belief[two][one][two] >= BELIEVES:
            return "already knows and avoids it"
        return "nothing" if self.loves_most(two) is None else "somebody else"

    # An evening

    def _wants(self, i: int, j: int) -> float:
        wants = V["wants"]
        value = self.affection[i][j] + wants["interest"] * self.interest[i][j] - wants["uneasy"] * self.uneasy(i, j)
        value -= wants["shy"] * (self.in_love(i, j) and "Reserved" in self.people[i].traits and self.partner[i] != j)
        value -= wants["avoids"] * (self.avoids[i][j] > 0)
        value += wants["partner"] * (self.partner[i] == j)
        return value + wants["chance"] * self.roll(i, "wants", j)

    def evening(self) -> Evening:
        self.at += 1
        comes, strain = V["comes"], V["strain"]
        there = []
        for p in self.people:
            i = p.id
            chance = comes["base"] + comes["sociability"] * p.sociability + comes["hurt"] * self.is_hurt(i)
            chance += comes["strained"] * (self.strain[i] >= strain["pulls_back"])
            chance += comes["asked_back"] * (self.asked_back[i] or any(i in pair for pair in self.brought))
            if self.roll(i, "comes") < chance:
                there.append(i)
        self.asked_back = [False] * SIZE
        there.sort(key=lambda i: self.roll(i, "arrives"))
        beside, kept = self._seats(there)
        signs = self._signs(there, beside, kept)
        self.brought = {pair for pair in self.brought if beside.get(min(pair)) == max(pair)}
        self.last, self.present = beside, tuple(there)
        self._notice(there, beside, signs)
        said = tuple(what for what in self.says if what[0] in there)
        self.says = [what for what in self.says if what[0] not in there]
        if any(what == (self.confider, SAYS[4]) for what in said):
            self.asked = self.at
        couples = frozenset(frozenset((i, j)) for i, j in enumerate(self.partner) if j is not None)
        return Evening(tuple(there), beside, frozenset(signs), said, couples, frozenset(self._to_player(there)))

    def _to_player(self, there: list[int]) -> set:
        """The player has a seat too. Who trusts them may keep it for them, who doesn't sits further away."""
        near, found = V["to_player"], set()
        for i in there:
            if self.player[i] >= near["keeps_from"] and self.roll(i, "near") < near["keeps"]:
                found.add((i, TO_PLAYER[0]))
            elif self.player[i] < near["away_under"] and self.roll(i, "near") < near["away"]:
                found.add((i, TO_PLAYER[1]))
        return found

    def is_hurt(self, i: int) -> bool:
        return max(self.hurt[i]) >= V["hurt"]["shown"]

    def _seats(self, there: list[int]) -> tuple[dict, dict]:
        beside, alone, kept = {}, [], {}
        for pair in sorted(map(sorted, self.brought)):
            if set(pair) <= set(there) and not set(pair) & set(beside):
                beside[pair[0]], beside[pair[1]] = pair[1], pair[0]
        left = [i for i in there if i not in beside]
        for place, i in enumerate(left):
            free = [j for j in alone if kept.get(j, i) == i]
            best = max(free, key=lambda j: self._wants(i, j), default=None)
            if best is not None and self._wants(i, best) > V["wants"]["alone"] + V["wants"]["chance"] * self.roll(i, "alone"):
                beside[i], beside[best] = best, i
                alone.remove(best)
                continue
            alone.append(i)
            if left[place + 1:]:
                whom, keeps = max(left[place + 1:], key=lambda j: self._wants(i, j)), V["keeps_seat"]
                if self.friends(i, whom) and not self.avoids[i][whom] and (
                        self.roll(i, "keeps") < keeps["any"] + keeps["in_love"] * self.in_love(i, whom)):
                    kept[i] = whom
        return beside, kept

    def _signs(self, there: list[int], beside: dict, kept: dict) -> set:
        signs, looks, leaves = {("kept a seat", i, j) for i, j in kept.items()}, V["looks"], V["leaves"]
        for i in there:
            for j in there:
                if i == j or beside.get(i) == j:
                    continue
                looks_over, goes = draw_many(self.seed, i * SIZE + j, "signs", self.at, 2)
                if looks_over < (looks["any"] + looks["in_love"] * self.in_love(i, j) + looks["friend"] * self.friends(i, j)
                                 + looks["uneasy"] * self.uneasy(i, j)):
                    signs.add(("looked over", i, j))
                if goes < (leaves["any"] + leaves["avoids"] * (self.avoids[i][j] > 0 or self.uneasy(i, j))
                           + leaves["hurt"] * (self.hurt[i][j] >= V["hurt"]["shown"])
                           + leaves["in_love_and_other_beside"] * (self.in_love(i, j) and j in beside)):
                    signs.add(("left early", i, j))
        return signs

    def _notice(self, there: list[int], beside: dict, signs: set) -> None:
        """A sign moves a belief once, by what it can really tell. Whoever sits beside somebody in love with them may notice."""
        found = [(kind, i, j, kind != "left early") for kind, i, j in sorted(signs)]
        found += [("beside another", i, j, False) for i in there for j in there
                  if i != j and i in beside and beside[i] != j and j not in beside]
        for kind, i, j, true in found:
            for z in there:
                if z != i and (z, kind, i, j) not in self.seen:
                    self.seen.add((z, kind, i, j))
                    self.belief[z][i][j] = moved(self.belief[z][i][j], V["signs"][kind], true)
        for i, j in beside.items():
            if self.in_love(i, j) and self.roll(j, "notices", i) < V["notices"]["chance"] * 2 * self.people[j].empathy:
                if self.belief[j][i][j] < BELIEVES:
                    self.note("noticed that they are loved by", j, i)
                self.belief[j][i][j] = moved(self.belief[j][i][j], V["notices"]["share"], True)
            if self.partner[i] == j:
                continue
            for z in there:  # the others may notice it too, and sometimes they see what is not there
                chance = V["notices"]["others" if self.in_love(i, j) else "wrongly"] * 2 * self.people[z].empathy
                if z not in (i, j) and draw(self.seed, z * 64 + i * 8 + j, "others notice", self.at) < chance:
                    self.belief[z][i][j] = moved(self.belief[z][i][j], V["notices"]["share"], True)

    # The two weeks after it

    def fortnight(self) -> None:
        if self.asked == self.at and any(self.done[self.confider].get(what) is False for what in ("told", "hinted")):
            self.done[self.confider]["left out"] = False  # asked, and the player did not admit it that evening
            self.note("was not told the whole truth by the player", self.confider)
        self._feel()
        self._react()
        for i in range(SIZE):
            self._speak(i)
        self._gossip()
        self._part()
        self.brought = {pair for pair in self.brought if pair not in self._was_brought()}
        for i in range(SIZE):
            base = self._base(i)
            self.courage[i] = base + (self.courage[i] - base) * V["courage"]["fades"]

    def _was_brought(self) -> set:
        return {frozenset(pair) for pair in self.last.items()}

    def _base(self, i: int) -> float:
        one, courage = self.people[i], V["courage"]
        return courage["base"] + courage["sociability"] * one.sociability + sum(
            courage[trait] for trait in ("Impulsive", "Reserved") if trait in one.traits)

    def _feel(self) -> None:
        grows, strain = V["grows"], V["strain"]
        for i in range(SIZE):
            for j in range(SIZE):
                if i == j:
                    continue
                if self.last.get(i) == j:
                    self.affection[i][j] += grows["affection"] * (min(100, self.liking[i][j] + grows["affection_to"]) - self.affection[i][j])
                    self.trust[i][j] += grows["trust"] * (95 - self.trust[i][j])
                else:
                    self.affection[i][j] *= 1 - V["fades"]
                self.hurt[i][j] = max(0, self.hurt[i][j] - V["hurt"]["heals_beside" if self.last.get(i) == j else "heals_apart"])
                self.interest[i][j] += grows["interest_beside" if self.last.get(i) == j else "interest_apart"] * (
                    self.pull[i][j] - self.interest[i][j])
                self.highest[i][j] = max(self.highest[i][j], self.affection[i][j])
                self.affection[i][j] = max(self.affection[i][j], self.highest[i][j] / 2)
                self.avoids[i][j] = max(0, self.avoids[i][j] - 1)
            love = self.loves_most(i)
            if love is None or self.partner[i] is not None or frozenset((i, love)) in self.honest:
                self.strain[i] = max(0, self.strain[i] + strain["honest"])
            elif self.last.get(i) == love:
                self.strain[i] = max(0, self.strain[i] + strain["beside"])
            else:
                self.strain[i] += strain["apart"] + strain["other_beside"] * (love in self.last)
                if self.strain[i] >= strain["pulls_back"] and not self.avoids[i][love]:
                    self.avoids[i][love] = V["draws_away"]
                    self.affection[i][love] = max(self.highest[i][love] / 2, self.affection[i][love] - strain["affection"])
                    self.note("could not bear waiting and pulled back from", i, love)

    def _speak(self, i: int) -> None:
        """i says what they feel, or that they know and don't feel the same."""
        love = self.loves_most(i) if self.partner[i] is None else None
        uneasy = [j for j in range(SIZE) if j != i and self.uneasy(i, j) and self.in_love(j, i)]
        for j, part in [(love, 1)] * (love is not None) + [(j, V["speaks"]["uneasy"]) for j in uneasy]:
            pair = frozenset((i, j))
            if pair in self.honest or self.partner[j] is not None or self.again.get((i, j), 0) > self.at:
                continue
            speaks = V["speaks"]
            courage = min(100, self.courage[i] + V["courage"]["hope"] * self.belief[i][j][i] * (j == love))
            chance = part * (courage / 100) ** speaks["power"] * (1 if self.last.get(i) == j else speaks["apart"])
            chance *= speaks["brought"] if pair in self.brought else 1
            if self.roll(i, "speaks", j) < chance:
                if j == love:
                    self.note("told their feelings to", i, j)
                    self._answer_love(i, j)
                else:
                    self.note("said that they know, and do not feel the same, to", i, j)
                    self.belief[i][j][i] = 100
                    self._refuse(j, i, True)
                return

    def _answer_love(self, i: int, j: int) -> None:
        """j has just been told, by i, what i feels."""
        prepared = self.belief[j][i][j] >= 45
        self.belief[j][i][j] = 100
        if self.partner[j] is None and self.loves_most(j) == i and self.partner[i] is None:
            self.partner[i], self.partner[j] = j, i
            self.belief[i][j][i] = 100
            self.note("became a couple with", i, j)
            self._honest(i, j)
        elif self.interest[j][i] >= A_LITTLE and self.partner[j] is None:
            self.pull[j][i] = min(100, self.pull[j][i] + V["time"]["pull"])
            self.again[i, j] = self.at + V["time"]["again"]
            self.belief[i][j][i] = max(self.belief[i][j][i], SUSPECTS)
            self.note("asked for time from", j, i)
            self._found_out(i, j)
        else:
            says = V["answers"]
            kind = says["kind"] + says["empathy"] * self.people[j].empathy + says["prepared"] * prepared
            self._refuse(i, j, self.roll(j, "kind", i) < kind)

    def _refuse(self, i: int, j: int, kind: bool) -> None:
        """i wants more, j does not, and now i knows it or has to guess it."""
        hurt = V["hurt"]
        amount = hurt["kind" if kind else "evades"] * (0.5 + self.interest[i][j] / 100)
        self.hurt[i][j] += amount
        self.affection[i][j] = max(self.highest[i][j] / 2, self.affection[i][j] - hurt["affection"] * amount)
        if kind:
            self.belief[i][j][i] = 0
            self.pull[i][j] *= V["honest"]["pull"]
            self.interest[i][j] *= 0.7
            self.avoids[i][j], self.avoids[j][i] = V["honest"]["avoids"], 0
            self.note("heard an honest no from", i, j)
            self._honest(i, j)
        else:
            self.pull[i][j] *= V["evaded"]["pull"]
            self.avoids[i][j] = self.avoids[j][i] = V["evaded"]["avoids"]
            self.again[i, j] = 99
            self.hurt[j][i] += hurt["other"]
            self.note("got no clear answer from", i, j)
            self._found_out(i, j)

    def _honest(self, i: int, j: int) -> None:
        self.honest.add(frozenset((i, j)))
        gain = V["honest"]["affection"] + V["honest"]["couple"] * (self.partner[i] == j)
        for a, b in ((i, j), (j, i)):
            self.affection[a][b] = min(100, self.affection[a][b] + gain)
        if self.partner[i] != j and self.roll(min(i, j), "private", max(i, j)) < V["answers"]["private"]:
            self.private.add(frozenset((i, j)))
            self.note("agreed to keep it to themselves with", i, j)
        self._found_out(i, j)
        if {i, j} == {self.confider, self.friend} and frozenset((i, j)) not in self.private:
            for a in (i, j):
                if self.player[a] >= 45:
                    self.says.append((a, SAYS[5]))

    # How they remember the player

    def remembers(self, who: int, what: str, part: float = 1) -> None:
        self.player[who] = max(0, min(100, self.player[who] + part * V["player"]["remembers"][what]))

    def _known(self, who: int, what: str, part: float = 1) -> None:
        """They know now what the player did, and will say so."""
        self.done[who][what] = True
        self.remembers(who, what, part)
        self.says.append((who, NAMED[what]))
        self.note(f"learned that the player did this ({what})", who)

    def _found_out(self, i: int, j: int) -> None:
        """i and j have talked. Whoever confided learns what the player said to the friend."""
        if self.confider not in (i, j) or self.friend not in (i, j):
            return
        one, good = self.confider, self.partner[i] == j
        for what in ("told", "hinted", "left out"):
            if self.done[one].get(what) is False and (self.friend, one, self.friend) in self.told:
                self._known(one, what, V["player"]["softened"] if good else 1)

    def _kept(self) -> None:
        one = self.confider
        if self.at - V["before"] == 3 and not {"told", "hinted"} & set(self.done[one]) and "kept" not in self.done[one]:
            self.done[one]["kept"] = True
            self.remembers(one, "kept")
            self.says.append((one, SAYS[0]))

    def _react(self) -> None:
        """Whoever was told, or understood a hint, does something about it in the two weeks after."""
        if self.confider is not None:
            self._kept()
        for (j, i, whom), how in sorted(self.told.items()):
            if j != whom or how not in ("told", "hinted"):
                continue
            self.told[j, i, whom] = "done"
            if frozenset((i, j)) in self.honest or self.belief[j][i][j] < SUSPECTS:
                continue
            told, traits = V["told"], self.people[j].traits
            ask = (told["ask"][0] + told["ask"][1] * self.belief[j][i][j]) * (0.5 if how == "hinted" else 1)
            ask *= (1.4 if traits & {"Impulsive", "Diplomatic"} else 1) * (0.5 if "Reserved" in traits else 1)
            does = pick({"ask": ask, "wait": told["wait"], "nothing": told["nothing"],
                         "draw away": told["draw away"][self.interest[j][i] >= A_LITTLE]}, self.roll(j, "told", i))
            if does == "draw away":
                self.avoids[j][i] = max(self.avoids[j][i], V["draws_away"])
                self.note("kept a distance from", j, i)
            elif does == "wait" and self.interest[j][i] >= A_LITTLE:
                self.pull[j][i] = min(100, self.pull[j][i] + V["time"]["pull"])
            if does == "ask":
                self.note("asked outright about it:", j, i)
                admits = V["admits"]["start"] + V["admits"]["trust"] * self.trust[i][j] / 100 + 0.2 * (
                    ("Impulsive" in self.people[i].traits) - ("Reserved" in self.people[i].traits))
                if not self.in_love(i, j):
                    continue
                if self.roll(i, "admits", j) < admits:
                    self.note("admitted it to", i, j)
                    self._answer_love(i, j)
                else:
                    self.belief[j][i][j] = moved(self.belief[j][i][j], self.trust[j][i] / 200, False)
                    self.avoids[i][j] = max(self.avoids[i][j], 2)
                    self.note("denied it to", i, j)
                    self._found_out(i, j)
            elif i == self.confider and does != "nothing" and self.roll(i, "asks player") < V["asks_player"]:
                self.says.append((i, SAYS[4]))

    def _gossip(self) -> None:
        for (z, i, j), how in sorted(self.told.items()):
            if z != j and how == "told" and self.roll(z, "passes on", i) < V["passes_on"] * 2 * (1 - self.people[z].integrity):
                self.told[z, i, j] = "passed on"
                self.belief[j][i][j] = moved(self.belief[j][i][j], self.trust[j][z] / 200, True)
                self.told.setdefault((j, i, j), "told")
                self.note("passed it on to", z, j)

    def _part(self) -> None:
        for i, j in enumerate(self.partner):
            if j is not None and i < j and min(self.interest[i][j], self.interest[j][i]) < 30 and self.roll(i, "parts") < V["parts"]:
                self.partner[i] = self.partner[j] = None

    # The player

    def can(self, way: str, who: int, other: int | None = None) -> bool:
        """Whether this can be done this evening. Somebody must be there, and nobody apologizes for nothing."""
        if way == "bring together":
            return who in self.present and other not in (who, None) and self.partner[who] != other
        if way == "tell":
            return who != self.confider and who in self.present
        if way == "apologize":
            return who in self.present and bool(self._to_make_up(who))
        return who in self.present

    def _to_make_up(self, who: int) -> list[str]:
        return [what for what in ("told", "hinted", "left out", "pushed", "set up") if what in self.done[who]
                and self.done[who][what] != "made up"]

    def act(self, way: str, who: int, other: int | None = None) -> str | None:
        """One conversation. Only asking returns something: what they say."""
        if way == "ask":
            return self.answer(who)
        trust = self.player[who] / 100
        getattr(self, {"encourage": "_encourage", "share": "_share", "bring together": "_bring", "tell": "_tell",
                       "apologize": "_apologize", "be there": "_there"}[way])(who, trust, other)
        return None

    def _encourage(self, who: int, trust: float, other) -> None:
        part = V["encourage"]["again"] if "encouraged" in self.done[who] else 1
        self.courage[who] = min(100, self.courage[who] + V["encourage"]["courage"] * trust * part)
        if "encouraged" in self.done[who]:
            self._known(who, "pushed")
        self.done[who]["encouraged"] = True

    def _share(self, who: int, trust: float, other) -> None:
        """Something of the player's own, about a friend they never told. Somebody may understand more than was said."""
        one, two, share = self.confider, self.friend, V["share"]
        if "shared" not in self.done[who]:
            self.remembers(who, "shared")
        self.done[who]["shared"] = True
        self.courage[who] = min(100, self.courage[who] + share["courage"] * trust)
        if who == one or (who, one, two) in self.told:
            return
        chance = share["understands"] + share["empathy"] * self.people[who].empathy + share["suspects"] * (
            self.belief[who][one][two] >= SUSPECTS)
        if self.roll(who, "understands") < chance:
            self.belief[who][one][two] = moved(self.belief[who][one][two], trust / 2, True)
            self.told[who, one, two] = "hinted"
            self.note("understood more than the player said", who)
            if who == two:
                self.done[one].setdefault("hinted", False)

    def _tell(self, who: int, trust: float, other) -> None:
        one, two = self.confider, self.friend
        self.belief[who][one][two] = moved(self.belief[who][one][two], trust / 2, True)
        self.told[who, one, two] = "told"
        if self.done[one].get("told") in (None, "made up"):
            self.done[one]["told"] = False

    def _bring(self, who: int, trust: float, other: int) -> None:
        """The two sit together on the next evening, if both come. Somebody who avoids the other feels set up, and so does
        anybody the second time. Whoever feels set up does not go along again until the player has made up for it."""
        if not any(self.done[i].get("set up") is True for i in (who, other)):
            self.brought.add(frozenset((who, other)))
        for i, j in ((who, other), (other, who)):
            again = frozenset((who, other)) in self.spoke
            if (self.avoids[i][j] or self.uneasy(i, j) or again) and "set up" not in self.done[i]:
                self._known(i, "set up")
        self.spoke.add(frozenset((who, other)))

    def _apologize(self, who: int, trust: float, other) -> None:
        """Known: half of what it cost comes back. Not yet known: they learn it now, from the player, and it costs less."""
        for what in self._to_make_up(who):
            cost = V["player"]["remembers"][what]
            if self.done[who][what]:
                self.player[who] = min(100, self.player[who] - cost * V["player"]["apology"])
            else:
                self.player[who] = max(0, self.player[who] + cost * V["player"]["admits_first"])
                if who == self.confider and what in ("told", "hinted"):  # now they know that the friend may know
                    self.courage[who] = min(100, self.courage[who] + V["encourage"]["courage"] * trust)
            self.done[who][what] = "made up"
        self.says.append((who, SAYS[6]))

    def _there(self, who: int, trust: float, other) -> None:
        there = V["there"]
        self.strain[who] = max(0, self.strain[who] + there["strain"])
        self.hurt[who] = [max(0, hurt + there["hurt"]) for hurt in self.hurt[who]]
        self.courage[who] = max(0, self.courage[who] + there["courage"])  # comforted, they can wait longer
        self.remembers(who, "was there")
        self.asked_back[who] = True
        if who not in self.last and "was there" not in self.done[who]:
            self.done[who]["was there"] = True
            self.says.append((who, SAYS[7]))

    def answer(self, person: int) -> str:
        """What somebody says when the player asks about the two. It changes nothing."""
        one, two = self.confider, self.friend
        traits, roll, trust = self.people[person].traits, draw(self.seed, person, "answers", 0), self.player[person]
        pair = frozenset((one, two))
        if pair in self.honest and person in pair:
            return "that is between us" if pair in self.private else "we have talked"
        if person == one:
            return "still feels the same" if self.in_love(one, two) else "is getting over it"
        if person == two:
            weights = dict(V["friend_says"][self.truth()])
            opens = V["opens_up"]["joke_and_avoid"] if trust >= V["opens_up"]["from"] else 1
            weights["avoid"] *= opens * (1.5 if "Reserved" in traits else 1)
            weights["joke"] *= opens * (1.4 if "Outgoing" in traits else 1)
            return pick(weights, roll)
        silent = V["others_say"]
        if roll < silent["reserved" if "Reserved" in traits else "any"] + silent["trusts_little"] * (trust < 35):
            return "will not say"
        belief = self.belief[person][two]
        if max(belief[j] for j in range(SIZE) if j not in (one, two)) >= max(BELIEVES, belief[one]):
            return "somebody else"
        return "thinks so" if belief[one] >= BELIEVES else "maybe" if belief[one] >= SUSPECTS else "does not think so"

    def end(self) -> dict:
        """Three separate figures for the two, never one score. The player never sees them."""
        one, two = self.confider, self.friend
        return {"closeness": (self.affection[one][two] + self.affection[two][one]) / 2,
                "hurt": max(self.hurt[one][two], self.hurt[two][one]) >= V["hurt"]["shown"] / 2,
                "honest": frozenset((one, two)) in self.honest}


def ready(seed: int) -> Circle | None:
    """The circle after three months, if somebody in it has this to tell: in love with their best friend, who likes them too, has
    no partner and has never heard it from them. Otherwise None."""
    circle = Circle(seed)
    for _ in range(V["before"]):
        circle.evening()
        circle.fortnight()
    found = []
    for i in range(SIZE):
        j = max((j for j in range(SIZE) if j != i), key=lambda j: circle.affection[i][j])
        if (circle.partner[i] is None and circle.partner[j] is None and circle.friends(i, j) and circle.friends(j, i)
                and circle.loves_most(i) == j and frozenset((i, j)) not in circle.honest and circle.belief[i][j][i] < BELIEVES
                and not circle.again.get((i, j))):
            found.append((circle.interest[i][j], i, j))
    if not found:
        return None
    _, circle.confider, circle.friend = max(found)
    one = circle.confider
    circle.player[one] = V["player"]["confider"]
    circle.strain[one] = max(V["strain"]["start"], min(V["strain"]["after"], circle.strain[one]))
    circle.says = []
    return circle
