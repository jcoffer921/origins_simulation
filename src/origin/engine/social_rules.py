"""How one person chooses towards another: pure rules, with no database (M3 design, section 2).

A choice starts from weights that circumstances give. Personality then moves them: a strongly
relevant trait doubles an option, a mild one multiplies it by 1.4, and one that works against it
divides. A deeper quality counts by up to 1.5, and only if no trait already says the same. All of
personality together never makes one option more than 3 times as likely beside another. Sex,
ancestry and orientation are never asked about. Nothing here can see the other person's reasons.
"""
import dataclasses
import functools
import math

# Numbered as in the catalog (docs/npc-catalogs.md, C-001), row by row.
TRAITS = {"Outgoing": 10, "Reserved": 11, "Compassionate": 13, "Loyal": 14, "Generous": 16,
          "Forgiving": 30, "Patient": 37, "Impulsive": 39, "Stubborn": 46, "Diplomatic": 50,
          "Selfish": 58, "Vindictive": 63}
NAMES = {number: name for name, number in TRAITS.items()}
QUALITIES = ("empathy", "integrity", "aggression", "sociability")
STRONG, MILD, QUALITY, MOST = 2.0, 1.4, 1.5, 3.0


@dataclasses.dataclass(frozen=True)
class Mind:
    """What personality may bring to a choice: those of the first 12 traits they have, and
    qualities from 0 to 1."""
    traits: frozenset
    qualities: dict


def pull(mind: Mind, strong=(), mild=(), against=(), mildly_against=(),
         quality: str | None = None) -> tuple[float, str]:
    """(how many times as likely this person makes an option, what counted most for it)."""
    factor, best, why = 1.0, 1.0, ""
    said = False
    for names, times in ((strong, STRONG), (mild, MILD), (against, 1 / STRONG),
                         (mildly_against, 1 / MILD)):
        for name in names:
            if name in mind.traits:
                factor, said = factor * times, True
                if times > best:
                    best, why = times, name
    if quality is not None and not said:
        return by_quality(mind.qualities[quality], quality)
    return min(MOST, max(1 / MOST, factor)), why


def by_quality(value: float, name: str) -> tuple[float, str]:
    """What a quality from 0 to 1 does when no trait says the same."""
    off = (value - 0.5) * 2 * (QUALITY - 1)
    factor = 1 + off if off >= 0 else 1 / (1 - off)
    return factor, name if factor > 1.2 else ""


def weigh(options: list[tuple[str, float, float]]) -> list[tuple[str, float]]:
    """(option, its weight) from (option, weight by circumstances, times by personality)."""
    factors = [factor for _, _, factor in options]
    widest = max(factors) / min(factors)
    if widest > MOST:  # every effect shrinks in proportion
        shrink = math.log(MOST) / math.log(widest)
        factors = [factor ** shrink for factor in factors]
        return [(name, weight * factor) for (name, weight, _), factor in zip(options, factors)]
    return [(name, weight * factor) for name, weight, factor in options]


def pick(weights: list[tuple[str, float]], roll: float) -> str:
    left = roll * sum([weight for _, weight in weights])
    for name, weight in weights:
        left -= weight
        if left < 0:
            return name
    return weights[-1][0]


def decide(options: list[tuple[str, float, float]], roll: float) -> str:
    """`pick` of `weigh`, in one go."""
    factors = [factor for _, _, factor in options]
    if max(factors) / min(factors) > MOST:
        return pick(weigh(options), roll)
    left = roll * sum([weight * factor for _, weight, factor in options])
    for name, weight, factor in options:
        left -= weight * factor
        if left < 0:
            return name
    return options[-1][0]


def says_yes(yes: float, factor: float, no: float, roll: float) -> bool:
    """`pick` of `weigh` for a yes that personality moves and a no that it does not. One factor
    alone never passes MOST."""
    yes *= factor
    return roll * (yes + no) < yes


# What personality is asked about: (strong, mild, against, mildly against, a quality).
(HELPING_FAMILY, HELPING, ARGUING, APOLOGIZING, ACCEPTING, AGREEING, INVITING,
 STANDING_UP, KEEPING_ON) = range(9)
ASKED = ((("Generous", "Compassionate", "Loyal"), (), ("Selfish",), (), "empathy"),
         (("Generous", "Compassionate"), (), ("Selfish",), (), "empathy"),
         (("Impulsive",), ("Stubborn",), ("Patient", "Diplomatic"), (), "aggression"),
         (("Diplomatic",), ("Compassionate", "Impulsive"), ("Stubborn",), (), "integrity"),
         ((), ("Forgiving",), (), ("Vindictive", "Stubborn"), "empathy"),  # an apology
         ((), ("Outgoing",), ("Reserved",), (), None),  # to be helped, or to play
         ((), ("Outgoing",), ("Reserved",), (), "sociability"),  # to play, or to join in
         (("Loyal",), ("Impulsive",), (), ("Patient",), "aggression"),  # for a brother or sister
         (("Loyal",), ("Patient",), (), ("Impulsive",), None))  # to keep coming to a regular meeting


@functools.cache
def leanings(traits: frozenset) -> tuple:
    """For each of ASKED what these traits do, as `pull` gives it, or the number of the quality that
    decides because no trait does. Few sets of these traits exist, so each is worked out once."""
    found = []
    for asked in ASKED:
        *names, quality = asked
        if quality is None or traits.intersection(sum(names, ())):
            found.append(pull(Mind(traits, {}), *names))
        else:
            found.append(QUALITIES.index(quality))
    return tuple(found)
