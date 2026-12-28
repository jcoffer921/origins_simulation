"""How one person chooses towards another: pure rules, with no database (M3 design, section 2).

A choice starts from weights that circumstances give. Personality then moves them: a strongly
relevant trait doubles an option, a mild one multiplies it by 1.4, and one that works against it
divides. A deeper quality counts by up to 1.5, and only if no trait already says the same. All of
personality together never makes one option more than 3 times as likely beside another. Sex,
ancestry and orientation are never asked about. Nothing here can see the other person's reasons.
"""
import dataclasses
import math

# Numbered as in the catalog (docs/npc-catalogs.md, C-001), row by row.
TRAITS = {"Outgoing": 10, "Reserved": 11, "Compassionate": 13, "Loyal": 14, "Generous": 16,
          "Forgiving": 30, "Patient": 37, "Impulsive": 39, "Stubborn": 46, "Diplomatic": 50,
          "Selfish": 58, "Vindictive": 63}
NAMES = {number: name for name, number in TRAITS.items()}
QUALITIES = ("empathy", "integrity", "aggression")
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
        off = (mind.qualities[quality] - 0.5) * 2 * (QUALITY - 1)
        factor = 1 + off if off >= 0 else 1 / (1 - off)
        if factor > 1.2:
            why = quality
    return min(MOST, max(1 / MOST, factor)), why


def weigh(options: list[tuple[str, float, float]]) -> list[tuple[str, float]]:
    """(option, its weight) from (option, weight by circumstances, times by personality)."""
    factors = [factor for _, _, factor in options]
    widest = max(factors) / min(factors)
    if widest > MOST:  # every effect shrinks in proportion
        shrink = math.log(MOST) / math.log(widest)
        factors = [factor ** shrink for factor in factors]
    return [(name, weight * factor) for (name, weight, _), factor in zip(options, factors)]


def pick(weights: list[tuple[str, float]], roll: float) -> str:
    left = roll * sum(weight for _, weight in weights)
    for name, weight in weights:
        left -= weight
        if left < 0:
            return name
    return weights[-1][0]


def helping(mind: Mind, family: bool) -> tuple[float, str]:
    return pull(mind, ("Generous", "Compassionate") + (("Loyal",) if family else ()), (),
                ("Selfish",), (), "empathy")


def arguing(mind: Mind) -> tuple[float, str]:
    return pull(mind, ("Impulsive",), ("Stubborn",), ("Patient", "Diplomatic"), (), "aggression")


def apologizing(mind: Mind) -> tuple[float, str]:
    return pull(mind, ("Diplomatic",), ("Compassionate", "Impulsive"), ("Stubborn",), (), "integrity")


def accepting(mind: Mind) -> tuple[float, str]:
    """An apology."""
    return pull(mind, (), ("Forgiving",), (), ("Vindictive", "Stubborn"), "empathy")


def agreeing(mind: Mind) -> tuple[float, str]:
    """To be helped."""
    return pull(mind, (), ("Outgoing",), ("Reserved",), ())
