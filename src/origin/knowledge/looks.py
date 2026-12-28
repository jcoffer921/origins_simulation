"""What someone looks like. Worked out each time it is asked for, and never saved.

It reads who somebody is, when they were born and who their biological parents are, and nothing
else: a face can say nothing about traits, feelings, health, money or work, and nothing in the
simulation reads this. Each feature that runs in families has two inherited values, one from each
biological parent. Someone whose parent is not recorded draws that half for themselves.
Every rate here is a PROTOTYPE value.
"""
import dataclasses
import sqlite3

from origin.engine import calendar
from origin.engine.clock import YEAR
from origin.engine.rng import draw

FACES = {"round": 1, "oval": 1, "square": 1, "long": 1}
EYES = {"classic": 55, "short": 15, "close-set": 15, "wide-set": 15}
BROWS = {"none": 20, "fine": 32, "thick": 26, "arched": 22}
COLORS = ("black", "dark brown", "brown", "auburn", "blond")  # an earlier one hides a later one
# By depth of skin, from the darkest: how common each hair color is, and how often hair is coily.
# Light hair and loose hair are less common with dark skin, and nothing is ruled out by the second.
_COLORS = ((85, 15, 0, 0, 0), (75, 25, 0, 0, 0), (55, 37, 8, 0, 0), (35, 35, 22, 4, 4),
           (15, 28, 30, 10, 17), (8, 20, 30, 14, 28))
_COILY = (0.92, 0.85, 0.65, 0.4, 0.2, 0.1)
BEARDS = ("light stubble", "heavy stubble", "mustache", "handlebar", "chin puff", "goatee",
          "circle beard", "van dyke", "chin strap", "short boxed", "full beard", "long beard")
_YOUNG_BEARDS = ("light stubble", "chin puff", "mustache")
CLOTHES = ("crewneck", "collared shirt", "open jacket", "hoodie")
CLOTH_COLORS = 8
# (coily, sex, grown up) -> how often each hairstyle is worn
STYLES = {
    (True, "f", True): {"high puff": 4, "box braids": 4, "afro": 3, "curls": 3, "locs": 2,
                        "cornrows": 2, "twists": 1, "twin puffs": 0.5, "buzz cut": 0.5},
    (True, "m", True): {"low fade": 5, "buzz cut": 3, "twists": 3, "locs": 3, "high top": 2,
                        "afro": 2, "cornrows": 2, "curls": 2},
    (True, "f", False): {"twin puffs": 5, "high puff": 3, "cornrows": 2, "box braids": 2,
                         "afro": 1, "curls": 1},
    (True, "m", False): {"curls": 4, "low fade": 3, "buzz cut": 2, "twists": 1, "high top": 1,
                         "cornrows": 1, "afro": 1},
    (False, "f", True): {"waves": 5, "bob": 4, "high pony": 4, "curls": 2, "side part": 1},
    (False, "m", True): {"side part": 6, "buzz cut": 3, "curls": 3, "low fade": 2, "waves": 0.5},
    (False, "f", False): {"high pony": 4, "bob": 4, "waves": 3, "curls": 1},
    (False, "m", False): {"side part": 5, "curls": 3, "buzz cut": 3}}
# The first age of each. Only for drawing, like the names on a page: nothing depends on it.
STAGES = ((18, "adult"), (13, "teen"), (5, "child"), (2, "toddler"), (0, "baby"))


@dataclasses.dataclass(frozen=True)
class Look:
    skin: int  # 0 to 17: warm, neutral and cool, each from dark to light
    face: str
    eyes: str
    brows: str
    color: str  # the hair color they were born to
    hair: str
    beard: str | None
    grey: int  # 0 none, 1 at the temples, 2 all grey, 3 white
    top: str
    cloth: int
    stage: str


def _pick(choices: dict, roll: float):
    left = roll * sum(choices.values())
    for choice, weight in choices.items():
        left -= weight
        if left < 0:
            return choice
    return choice


class Looks:
    """The faces of one world, read through any connection to it."""

    def __init__(self, conn: sqlite3.Connection, seed: int):
        self.conn, self.seed = conn, seed
        self._inherited: dict[int, dict] = {}

    def _roll(self, npc_id: int, purpose: str, number: int = 0) -> float:
        return draw(self.seed, npc_id, f"look {purpose}", number)

    def _drawn(self, npc_id: int, half: int) -> dict:
        """What someone would pass on from a parent who is not recorded. The two halves are
        mostly alike, as they are when a family has long looked much the same."""
        def roll(purpose: str) -> float:
            return self._roll(npc_id, purpose, half and int(self._roll(npc_id, f"{purpose} alike") > 0.7))

        depth = 6 * roll("depth") - 0.5
        by = max(0, min(5, round(depth)))
        coily = roll("coily") < _COILY[by]
        return {"depth": depth, "tone": int(3 * roll("tone")),
                "curl": (coily + self._roll(npc_id, "curl", half)) / 2,
                "color": COLORS.index(_pick(dict(zip(COLORS, _COLORS[by])), roll("color"))),
                "face": _pick(FACES, roll("face")), "eyes": _pick(EYES, roll("eyes")),
                "brows": _pick(BROWS, roll("brows"))}

    def _halves(self, npc_id: int) -> tuple[dict, dict]:
        """The two values of every feature that runs in families."""
        todo = [npc_id]
        while todo:
            who = todo[-1]
            if who in self._inherited:
                todo.pop()
                continue
            parents = [row[0] for row in self.conn.execute(
                "SELECT from_id FROM family_edge WHERE to_id = ? AND kind = 'biological'"
                " ORDER BY from_id LIMIT 2", (who,))]
            if missing := [parent for parent in parents if parent not in self._inherited]:
                todo += missing
                continue
            halves = []
            for number in (0, 1):
                if number >= len(parents):
                    halves.append(self._drawn(who, number))
                    continue
                pair = self._inherited[parents[number]]
                half = {name: pair[self._roll(who, f"inherits {name}", number) < 0.5][name]
                        for name in pair[0]}
                half["depth"] += 0.8 * self._roll(who, "varies", number) - 0.4
                halves.append(half)
            self._inherited[who] = tuple(halves)
            todo.pop()
        return self._inherited[npc_id]

    def at(self, npc_id: int, time: int) -> Look:
        """How they look at this moment, or looked when they died."""
        sex, birth, death = self.conn.execute(
            "SELECT sex, birth_time, death_time FROM npc WHERE id = ?", (npc_id,)).fetchone()
        time = time if death is None else min(time, death)
        years = (time - birth) / YEAR
        stage = next(name for first, name in STAGES
                     if calendar.age(birth, max(time, birth)) >= first)
        one, two = self._halves(npc_id)

        def shown(name: str):
            return (one, two)[self._roll(npc_id, f"shows {name}") < 0.5][name]

        depth = max(0, min(5, round((one["depth"] + two["depth"]) / 2)))
        coily = one["curl"] + two["curl"] >= 1
        grown = stage in ("teen", "adult")
        beard = None
        if sex == "m" and stage == "adult" and self._roll(npc_id, "beard") < 0.5:
            choices = BEARDS if years >= 25 else _YOUNG_BEARDS
            beard = choices[int(self._roll(npc_id, "which beard") * len(choices))]
        first = 40 + 22 * self._roll(npc_id, "first grey")
        whole = first + 12 + 12 * self._roll(npc_id, "all grey")
        return Look(
            skin=6 * round((one["tone"] + two["tone"]) / 2) + depth,
            face=shown("face"), eyes=shown("eyes"), brows=shown("brows"),
            color=COLORS[min(one["color"], two["color"])],
            hair=_pick(STYLES[coily, sex, grown], self._roll(npc_id, "hair", int(grown))),
            beard=beard, grey=sum(years >= age for age in (first, whole, whole + 12)),
            top=CLOTHES[int(self._roll(npc_id, "top", int(grown)) * len(CLOTHES))],
            cloth=int(self._roll(npc_id, "cloth") * CLOTH_COLORS), stage=stage)
