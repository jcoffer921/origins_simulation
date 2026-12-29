"""What an act changes between two people (engine/social_changes.py). Both versions answer alike."""
import random
import unittest

from origin.config import default_config
from origin.engine import social_changes, social_memory, versions
from origin.engine.clock import DAY, YEAR
from origin.engine.social_memory import FAULT, MARK, OPEN, OWN, THEIR
from origin.store.encounters import (
    ACCEPTED, NOT_ACCEPTED, OWN_FAULT, REASONS, THEIR_FAULT, why)
from tests.helpers import rust_built

RULES = default_config().social
MODULES = [(social_memory, social_changes)] + (
    [(versions.part()[0],) * 2] if rust_built() else [])
DONE = [(act, outcome, False) for act, outcomes in RULES["effects"].items()
        if act not in ("protect", "mishap") for outcome in outcomes] + [
    ("apologize", outcome, True) for outcome in RULES["effects"]["mishap"]]
HIGH = 2**64 - 1


def feeling(trust=50, affection=50, resentment=0, quarrel=0, fault=0) -> int:
    return MARK | quarrel << OPEN | fault | resentment << 14 | affection << 7 | trust


def made(modules, rules=RULES):
    """Four grown people: two share a household, and one lives far from everybody."""
    remembers, changes = modules
    memory = remembers.Memory(lambda time: time // YEAR, 5)
    memory.people([(1, -30 * YEAR, None, 1, 1), (2, -31 * YEAR, None, 1, 1),
                   (3, -32 * YEAR, None, 2, 2)], -19 * YEAR, None)
    memory.neighbors([[1], [2]])
    memory.families([])
    memory.missing(None)
    return memory, changes.Changes(memory, rules)


class WhatAnActChanges(unittest.TestCase):
    def done(self, modules, act, outcome="accepted", *, mishap=False, follows=None,
             mine=feeling(), theirs=feeling(), drawn=(0, 0, 0, 2**63, 2**63, 0, 0, 0), other=2):
        memory, changes = made(modules)
        found = changes.act(7, 1000, 1, other, act, outcome, mishap, follows, mine, theirs, 0, 0, drawn)
        return found, memory.rows()

    def test_an_argument_is_somebodys_fault_and_may_be_taken_up_again(self):
        for modules in MODULES:
            (unsettled, meeting), (sides, felt, _) = self.done(modules, "argue", "answered")
            self.assertTrue(unsettled)
            self.assertEqual(meeting, (1000 + DAY, 1, 2))
            self.assertEqual([why(side[3])[1] for side in sides], [OWN_FAULT, OWN_FAULT])
            self.assertEqual(sides[0][4:7], (-4, -3, 8))  # as in the settings, for a middling draw
            self.assertEqual([row[-1] for row in felt], [7, 7])  # open for both
            (_, meeting), (sides, *_) = self.done(
                modules, "argue", "answered", drawn=(0, HIGH, HIGH, 0, 0, HIGH, 0, 0))
            self.assertIsNone(meeting)
            self.assertEqual([why(side[3])[1] for side in sides], [THEIR_FAULT, THEIR_FAULT])

    def test_nobody_meets_again_who_is_not_near_anyway(self):
        for modules in MODULES:
            (unsettled, meeting), _ = self.done(modules, "argue", "answered", other=3)
            self.assertEqual((unsettled, meeting), (True, None))

    def test_an_apology_settles_it_for_the_other_only_if_accepted(self):
        both = dict(mine=feeling(quarrel=4, fault=OWN), theirs=feeling(quarrel=4, fault=THEIR),
                    follows=4)
        for modules in MODULES:
            for outcome, still, state in (("accepted", None, ACCEPTED), ("refused", 4, NOT_ACCEPTED)):
                (unsettled, _), (sides, felt, _) = self.done(modules, "apologize", outcome, **both)
                self.assertFalse(unsettled)
                self.assertEqual([row[-1] for row in felt], [None, still])
                self.assertEqual(why(sides[1][3])[1], state)
            # A newer quarrel of theirs stays, and an apology for a mishap settles nothing.
            newer = both | {"theirs": feeling(quarrel=5, fault=THEIR)}
            self.assertEqual([r[-1] for r in self.done(modules, "apologize", **newer)[1][1]], [None, 5])
            self.assertEqual([r[-1] for r in self.done(
                modules, "apologize", mishap=True, **both)[1][1]], [4, 4])

    def test_only_being_turned_away_leaves_something_besides_an_argument(self):
        for modules in MODULES:
            for act, outcome, mishap in DONE:
                (unsettled, _), _ = self.done(modules, act, outcome, mishap=mishap)
                self.assertEqual(unsettled, act == "argue" or (act, outcome) == ("join", "refused"))

    @unittest.skipUnless(rust_built(), "the Rust part is not built")
    def test_both_versions_make_the_same_of_it(self):
        chance, all_there = random.Random(3), [made(modules) for modules in MODULES]
        for number in range(1, 20_001):
            act, outcome, mishap = chance.choice(DONE)
            one, two = chance.sample((1, 2, 3), 2)
            sides = [feeling(chance.randint(0, 100), chance.randint(0, 100), chance.randint(0, 100),
                             *((chance.randint(1, 9), chance.choice((OWN, THEIR)))
                               if chance.random() < 0.5 else ())) for _ in range(2)]
            given = (number, chance.randrange(YEAR), one, two, act, outcome, mishap,
                     chance.choice((None, 1, 2, 3)), *sides, chance.randrange(len(REASONS)),
                     chance.randrange(len(REASONS)), tuple(chance.randrange(2**64) for _ in range(8)))
            self.assertEqual(*(changes.act(*given) for _, changes in all_there), given)
            alone = (number, 2, one, two, sides[0], chance.choice(([5, 4, -2], [0, -2, 3])),
                     chance.randrange(2**64), 1, (sides[0] ^ MARK) >> FAULT)
            for _, changes in all_there:
                changes.feel(*alone)
        self.assertEqual(*(memory.rows() for memory, _ in all_there))

    def test_a_world_from_before_step_4_has_no_rates_for_games(self):
        rules = {name: rate for name, rate in RULES.items() if name != "turned_away"} | {
            "effects": {act: RULES["effects"][act] for act in ("help", "argue", "apologize", "mishap")}}
        for modules in MODULES:
            _, changes = made(modules, rules)
            self.assertEqual(changes.act(1, 0, 1, 2, "help", "refused", False, None, feeling(),
                                         feeling(), 0, 0, (0,) * 8), (False, None))
