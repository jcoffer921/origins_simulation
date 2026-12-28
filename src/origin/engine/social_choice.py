"""Whom somebody turns to, and what they do: the two choices of the step between people (social.py)
that are made most often. The Rust part has a copy (rust/src/choosing.rs). This one is the reference,
and both must choose alike (tests/test_social_choice.py).

A choice reads the chooser's own feelings, traits and qualities, and who is within reach. What
people may do, how much it weighs and what is given as the reason comes in as data (OPTIONS). An act
can be added there without a change to either version, unless it needs a circumstance that `table`
does not know yet.
"""
import dataclasses

from origin.engine.rng import UNIT, draw_raw
from origin.engine.social_memory import MARK, OPEN, OWN, WAYS
from origin.engine.social_rules import (
    APOLOGIZING, ARGUING, HELPING, HELPING_FAMILY, INVITING, by_quality, decide)

CLOSE = ("household", "family")
_BEST_KNOWN = 5  # of those they feel something about, this many come to mind


@dataclasses.dataclass(frozen=True)
class Option:
    """Something a person may do to another. Its weight is that of config social.acts, and `hurt`
    names one that is added for every point of resentment."""
    act: str
    hurt: str | None = None
    asked: int | None = None  # which of social_rules.ASKED moves it, and which towards the close
    asked_close: int | None = None
    again: bool = True  # whether also when two meet again after a quarrel
    own_fault: bool = False  # only with a quarrel open that they think was their own fault
    # CONFIRMED: from 1 on only between those who may play together, and at 2 only between brothers
    # and sisters (Memory.playmates).
    playmates: int = 0
    # Their strongest reason is `resentment` from 20 points on, if it is one for this act. Then what
    # personality gives. Then `otherwise`, if they are at least so fond of the other.
    resentment: bool = False
    otherwise: str = ""
    fond: int = 0


# In the order in which a draw goes through them.
OPTIONS = (
    Option("help", None, HELPING, HELPING_FAMILY, again=False, otherwise="fond of them", fond=60),
    Option("argue", "resentment", ARGUING, ARGUING, resentment=True),
    Option("nothing"),
    Option("apologize", None, APOLOGIZING, APOLOGIZING, own_fault=True, otherwise="the quarrel"),
    *(Option(act, None, INVITING, INVITING, again=False, playmates=who, otherwise="fond of them",
             fond=60) for act, who in (("play", 1), ("join", 1), ("compete", 2))))


def table(options: tuple[Option, ...], weights: dict) -> list[list[tuple]]:
    """What may be done, for each of the 24 circumstances: 1 if the two are close, plus 2 if they
    meet again, plus 4 if a quarrel is open that was their own fault, plus 8 times Memory.playmates.
    In rows of (weight, weight of resentment, what of social_rules.ASKED moves it, (the act and
    where its reason comes from)). An act that a world has no weight for does not happen in it."""
    return [[(weights[option.act], weights[option.hurt] if option.hurt else 0,
              option.asked_close if case & 1 else option.asked,
              (option.act, option.resentment, option.otherwise, option.fond))
             for option in options if option.act in weights and (option.again or not case & 2)
             and (case & 4 or not option.own_fault) and option.playmates <= case >> 3]
            for case in range(24)]


def ways(reach: dict) -> list[tuple[float, list[tuple[int, float]]]]:
    """(the weights together, each way to meet with its weight), for every case of who is within
    reach: 1 if anybody is in the first of WAYS, plus 2 for the second and so on, plus 64 for the
    grown."""
    found = []
    for case in range(128):
        some = [(way, reach[tie][case >> 6]) for way, tie in enumerate(WAYS) if case >> way & 1]
        found.append((float(sum([weight for _, weight in some])), some))
    return found


class Choice:
    def __init__(self, memory, seed: int, rules: dict, ways: list, options: list, minds: dict,
                 qualities, leaning: dict, no_traits: tuple, names: tuple):
        """`options` is a `table`. `qualities` holds everyone's (`names`) after another, first
        those of whoever has none, and `minds` where each person's are. `leaning` is what the traits
        of those who have any do."""
        self.memory, self.seed, self.ways, self.options = memory, seed, ways, options
        self.minds, self.qualities, self.names = minds, qualities, names
        self.leaning, self.no_traits = leaning, no_traits
        close, others, _ = rules["starts"]
        self.starts = [close if tie in CLOSE else others for tie in WAYS]
        self.chance, self.unsettled = rules["chance_draws"] * UNIT, rules["unsettled_draws"]

    def lean(self, npc_id: int, which: int) -> tuple[float, str]:
        """(how personality moves one of social_rules.ASKED, the strongest reason)."""
        found = self.leaning.get(npc_id, self.no_traits)[which]
        if type(found) is int:
            return by_quality(self.qualities[self.minds.get(npc_id, 0) + found], self.names[found])
        return found

    def whom(self, at: int, me: int, which: int, roll: float,
             shares: tuple) -> tuple[int, str, int | None] | None:
        """(the other person, how they come to meet, what they feel about them if anything ever
        happened between them), from those who are really within reach in this moment."""
        memory = self.memory
        grown, one, two, three, four, five, six = memory.around(me, at)
        together, ways = self.ways[
            (one > 0) + (2 if two else 0) + (4 if three else 0) + (8 if four else 0)
            + (16 if five else 0) + (32 if six else 0) + (64 if grown else 0)]
        if not ways:
            return None
        left = roll * together  # as social_rules.pick does it. The last one, if rounding leaves some
        for way, weight in ways:
            left -= weight
            if left < 0:
                break
        # A few who happen to be there, and those they know best or have something to settle with.
        there, known = memory.there(way, shares)
        fit = set(there)
        # How much they are drawn to each. Someone new is as anyone at the start.
        start, pulled = self.starts[way], {}
        if known:
            for other, feeling in known:
                pulled[other] = (feeling >> 7 & 127) - (feeling >> 14 & 127) + (
                    self.unsettled if (feeling ^ MARK) >> OPEN else 0)
            fit.update(pulled if len(pulled) <= _BEST_KNOWN else sorted(
                pulled, key=lambda other: (-pulled[other], other))[:_BEST_KNOWN])
        if len(fit) == 1:
            other, = fit
        else:
            best, other, chance = -1000.0, None, self.chance
            # In the order of their IDs, so that the first of two equals has the lowest.
            for i, number in zip(sorted(fit), draw_raw(self.seed, me, "social whom", which, 8)):
                draws = chance * (number >> 11) + pulled.get(i, start)
                if draws > best:
                    best, other = draws, i
        tie = WAYS[way]
        if tie == "neighbors" and memory.classmates(me, other, at):
            tie = "schoolmates"  # CONFIRMED: children who share a school count as schoolmates
        return other, tie, next((feeling for i, feeling in known if i == other), None) if (
            other in pulled) else None

    def act(self, at: int, me: int, other: int, tie: str, felt: int, roll: float,
            again: bool) -> tuple[str, str]:
        """(what they do, their strongest reason), from their own side alone. `felt` says whose fault
        they think an open quarrel was."""
        resentment = felt >> 14 & 127
        rows = self.options[(tie in CLOSE) + 2 * again + (4 if felt & OWN else 0)
                            + 8 * self.memory.playmates(me, other, at)]
        leaning, start = self.leaning.get(me, self.no_traits), self.minds.get(me, 0)
        options = []
        for weight, hurt, asked, row in rows:
            if asked is None:
                factor, why = 1.0, ""
            else:
                found = leaning[asked]
                factor, why = by_quality(self.qualities[start + found], self.names[found]) if (
                    type(found) is int) else found
            options.append(((row, why), weight + resentment * hurt if hurt else weight, factor))
        (act, hurts, otherwise, fond), why = decide(options, roll)
        if hurts and resentment >= 20:
            return act, "resentment"
        return act, why or (otherwise if felt >> 7 & 127 >= fond else "")
