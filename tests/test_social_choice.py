"""Whom somebody turns to and what they do (engine/social_choice.py, and rust/src/choosing.rs), beside
the same rules written plainly. Both versions must choose alike."""
import collections
import random
import unittest
from array import array

from origin.config import default_config
from origin.engine import calendar, social_choice, social_memory, versions
from origin.engine.clock import YEAR
from origin.engine.rng import draw_many
from origin.engine.social_choice import OPTIONS, Option, table, ways
from origin.engine.social_memory import FAULT, MARK, OPEN, OWN, WAYS
from origin.engine.social_rules import (
    ASKED, HELPING, HELPING_FAMILY, QUALITIES, TRAITS, Mind, leanings, pick, pull, weigh)
from tests.helpers import rust_built

RULES, SEED = default_config().social, 2612
ALONE = 700  # somebody without family, work, school or neighbors
KINDS = [(social_memory, social_choice)] + ([(versions.part()[0],) * 2] if rust_built() else [])
# An act that is nothing but data, as a later part may add one.
MORE = (Option("wave", "resentment", HELPING, HELPING_FAMILY, again=False, otherwise="fond of them",
               fond=30), *OPTIONS)
WEIGHTS = RULES["acts"] | {"wave": 17.3}
PLAYING = ("play", "join", "compete")


class Town:
    """Made-up people who share homes, families, work and school, and feel something already."""

    def __init__(self, number: int, options=OPTIONS):
        rolls = self.rolls = random.Random(number)
        self.ids = sorted(rolls.sample(range(1, 700), 150))
        self.at = 40 * YEAR
        people = [(i, self.at - rolls.randrange(7, 80) * YEAR, None, rolls.randrange(2),
                   rolls.randrange(45)) for i in self.ids]
        family = self.family = [tuple(rolls.sample(self.ids, 2)) for _ in range(150)]
        self.born = {row[0]: row[1] for row in people}
        grown = [row[0] for row in people if row[1] <= self.at - 18 * YEAR]
        jobs = [(i, rolls.randrange(9), self.at - 8 * YEAR,
                 rolls.choice([None, None, self.at - 2 * YEAR])) for i in grown if rolls.random() < 0.8]
        school = [(row[0], self.at - 2 * YEAR, None) for row in people if row[0] not in grown]
        people.append((ALONE, 0, None, 1, 99))
        self.traits = {i: frozenset(rolls.sample(list(TRAITS), rolls.randrange(1, 4)))
                       for i in self.ids if rolls.random() < 0.5}
        self.felt = {}
        for one in self.ids:
            for two in rolls.sample(self.ids, rolls.randrange(0, 40)):
                if one != two:
                    self.felt[one, two] = self.feeling()
        values, self.minds, self.own = array("d", (0.5,) * len(QUALITIES)), {}, {}
        for i in self.ids[3:]:  # some have no qualities on record
            self.minds[i], self.own[i] = len(values), [rolls.random() for _ in QUALITIES]
            values.extend(self.own[i])
        sets = {of: leanings(of) for of in set(self.traits.values())}
        self.choices = []
        for memories, choices in KINDS:
            memory = memories.Memory(lambda time: calendar.to_date(time).year, 5)
            memory.people(people, 0, lambda born: (born + 6 * YEAR, born + 13 * YEAR, born + 18 * YEAR))
            memory.neighbors([[n for n in range(45) if n % 5 == part] for part in range(5)] + [[99]])
            memory.families(family)
            memory.work(jobs, self.at - YEAR)
            memory.pupils(school)
            memory.missing(None)
            memory.keep((*pair, feeling, -1) for pair, feeling in sorted(self.felt.items()))
            self.choices.append((memory, choices.Choice(
                memory, SEED, RULES, ways(RULES["reach"]), table(options, WEIGHTS), self.minds,
                values, {i: sets[of] for i, of in self.traits.items()}, leanings(frozenset()),
                QUALITIES)))

    def feeling(self) -> int:
        a, b, c = (self.rolls.randrange(101) for _ in range(3))
        quarrel = self.rolls.choice([0, 0, self.rolls.randrange(1, 10**6)])
        fault = self.rolls.choice([1, 2]) if quarrel else 0
        return MARK | quarrel << OPEN | fault << FAULT | a << 14 | b << 7 | c

    def playmates(self, one: int, two: int) -> int:
        """2: brothers or sisters, one of them 6 to 12. 1: two children of 6 to 12. 0: neither."""
        young = [self.at < self.born[i] + 13 * YEAR for i in (one, two)]
        parents = [{a for a, b in self.family if b == i} for i in (one, two)]
        return 2 if any(young) and parents[0] & parents[1] else int(all(young))

    def mind(self, npc_id: int) -> Mind:
        return Mind(self.traits.get(npc_id, frozenset()),
                    dict(zip(QUALITIES, self.own.get(npc_id, (0.5,) * len(QUALITIES)))))


class Whom(unittest.TestCase):
    def test_it_is_whoever_draws_them_most_of_those_within_reach(self):
        seen = collections.Counter()
        for number in range(6):
            town = Town(number)
            for which in range(1500):
                me = town.rolls.choice(town.ids) if which % 50 else ALONE
                roll, *shares = (town.rolls.random() for _ in range(4))
                memory = town.choices[0][0]
                expected = self.plainly(town, memory, me, which, roll, tuple(shares), seen)
                for _, choice in town.choices:
                    self.assertEqual(choice.whom(town.at, me, which, roll, tuple(shares)), expected)
        self.assertEqual({tie for tie in seen if tie in WAYS}, set(WAYS))
        for what in ("nobody", "more than five", "known", "new"):
            self.assertGreater(seen[what], 20, what)

    def plainly(self, town, memory, me, which, roll, shares, seen):
        grown, *counts = memory.around(me, town.at)
        some = [(way, RULES["reach"][tie][grown]) for way, tie in enumerate(WAYS) if counts[way]]
        if not some:
            seen["nobody"] += 1
            return None
        way = pick(some, roll)
        there, known = memory.there(way, shares)
        known, close = dict(known), WAYS[way] in ("household", "family")

        def draws(other):
            if other not in known:
                return RULES["starts"][0 if close else 1]
            feeling = known[other] ^ MARK
            return ((feeling >> 7 & 127) - (feeling >> 14 & 127)
                    + (RULES["unsettled_draws"] if feeling >> OPEN else 0))

        fit = sorted({*there, *sorted(known, key=lambda other: (-draws(other), other))[:5]})
        rolls = draw_many(SEED, me, "social whom", which, 8)
        other = max(zip(fit, rolls), key=lambda one: RULES["chance_draws"] * one[1] + draws(one[0]))[0]
        tie = WAYS[way]
        if tie == "neighbors" and memory.classmates(me, other, town.at):
            tie = "schoolmates"
        seen[tie] += 1
        seen["more than five"] += len(known) > 5
        seen["known" if other in known else "new"] += 1
        return other, tie, known.get(other)


class What(unittest.TestCase):
    def test_it_is_drawn_from_what_circumstances_and_personality_give(self):
        seen = collections.Counter()
        for number, options in enumerate((OPTIONS, MORE) * 3):
            town = Town(number, options)
            children = [i for i in town.ids if town.at < town.born[i] + 13 * YEAR]
            siblings = [(b, d) for a, b in town.family for c, d in town.family
                        if a == c and b != d and {b, d} & {*children}]
            for turn in range(4000):
                me, other = (town.rolls.choice(siblings) if turn % 3 == 0 and siblings else
                             town.rolls.sample(children if turn % 3 == 1 else town.ids, 2))
                tie, close = town.rolls.choice(WAYS), town.playmates(me, other)
                felt, roll, again = town.feeling(), town.rolls.random(), town.rolls.random() < 0.3
                expected = self.plainly(town.mind(me), options, tie, felt, roll, again, close, seen)
                for _, choice in town.choices:
                    self.assertEqual(
                        choice.act(town.at, me, other, tie, felt, roll, again), expected)
                seen[expected] += 1
                seen[expected[0], close] += 1
        for what in (("nothing", ""), ("argue", "resentment"), ("argue", "Impulsive"),
                     ("help", "fond of them"), ("help", ""), ("help", "empathy"), ("wave", "Generous"),
                     ("play", "Outgoing"), ("play", "sociability"), ("join", "fond of them"),
                     ("play", 1), ("play", 2), ("join", 1), ("join", 2), ("compete", 2),
                     ("apologize", "the quarrel"), ("apologize", "Diplomatic"), "narrowed"):
            self.assertGreater(seen[what], 5, what)
        for never in (("play", 0), ("join", 0), ("compete", 0), ("compete", 1)):
            self.assertEqual(seen[never], 0, never)

    def plainly(self, mind, options, tie, felt, roll, again, playmates, seen):
        resentment, close = felt >> 14 & 127, tie in ("household", "family")
        given, reasons = [], {}
        for option in options:
            if (again and not option.again or option.own_fault and not felt & OWN
                    or option.act in PLAYING and not playmates
                    or option.act == "compete" and playmates < 2):
                continue
            asked = option.asked_close if close else option.asked
            factor, reasons[option.act] = (1.0, "") if asked is None else pull(mind, *ASKED[asked])
            hurt = resentment * WEIGHTS[option.hurt] if option.hurt else 0
            given.append((option.act, WEIGHTS[option.act] + hurt, factor))
        factors = [factor for *_, factor in given]
        seen["narrowed"] += max(factors) / min(factors) > 3
        act = pick(weigh(given), roll)
        option = next(option for option in options if option.act == act)
        if option.resentment and resentment >= 20:
            return act, "resentment"
        return act, reasons[act] or (option.otherwise if felt >> 7 & 127 >= option.fond else "")

    def test_personality_is_that_of_the_plain_rule(self):
        town = Town(3)
        for npc_id in town.ids:
            for which, asked in enumerate(ASKED):
                for _, choice in town.choices:
                    self.assertEqual(choice.lean(npc_id, which), pull(town.mind(npc_id), *asked))

    def test_each_act_is_offered_only_where_it_belongs(self):
        rows = [[row[3][0] for row in case] for case in table(OPTIONS, WEIGHTS)]
        first, again = ["help", "argue", "nothing"], ["argue", "nothing"]
        both, sorry = [first, first, again, again], ["apologize"]
        self.assertEqual(rows[:8], [*both, *([*case, *sorry] for case in both)])
        for number, more in ((8, ["play", "join"]), (16, ["play", "join", "compete"])):
            # Two who only meet again after a quarrel do not start a game.
            here = [[*first, *more], [*first, *more], again, again, [*first, *sorry, *more],
                    [*first, *sorry, *more], [*again, *sorry], [*again, *sorry]]
            self.assertEqual(rows[number:number + 8], here)

    def test_a_world_without_the_new_acts_offers_the_old_ones_only(self):
        old = {name: WEIGHTS[name] for name in ("help", "argue", "resentment", "nothing", "apologize")}
        cases = table(OPTIONS, old)
        self.assertEqual(cases[8:16], cases[:8])
        self.assertEqual(cases[16:], cases[:8])
        self.assertEqual({row[3][0] for case in cases for row in case}, {*old} - {"resentment"})


if __name__ == "__main__":
    unittest.main()
