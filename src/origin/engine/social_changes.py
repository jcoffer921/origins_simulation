"""What an act changes between two people: how each of them feels, whose fault each thinks a quarrel
was, whether it is still open, and whether they meet again soon after it. Pure rules, for the step
between people (social.py). The Rust part has a copy (rust/src/changing.rs). This one is the
reference, and both must answer alike (tests/test_social_changes.py).
"""
from origin.engine.clock import DAY
from origin.engine.rng import UNIT
from origin.engine.social_memory import FAULT, MARK
from origin.store.encounters import (
    ACCEPTED, NOT_ACCEPTED, OWN_FAULT, THEIR_FAULT, why_code)

_OWN_FAULT, _THEIR_FAULT, _ACCEPTED, _NOT_ACCEPTED = (
    why_code("", state) for state in (OWN_FAULT, THEIR_FAULT, ACCEPTED, NOT_ACCEPTED))


class Changes:
    def __init__(self, memory, rules: dict):
        self.memory, self.effects = memory, rules["effects"]
        # How often whoever acted, and the other, think it was their own fault. An older world has
        # no such rate for being turned away.
        self.faults = {"argue": rules["fault"], "join": rules.get("turned_away")}
        self.again, self.days = rules["again"], rules["again_days"]

    def act(self, number: int, at: int, one: int, two: int, act: str, outcome: str, mishap: bool,
            follows: int | None, mine: int, theirs: int, why: int, their_why: int,
            drawn: tuple) -> tuple[bool, tuple[int, int, int] | None]:
        """`one` did something to `two` in encounter `number`. `mine` and `theirs` are what they felt,
        `why` and `their_why` the numbers of their reasons, and `drawn` eight numbers, of which the
        first is for the answer. Returns (whether it leaves something to settle, (when they meet
        again, who may speak first, the other) if they do)."""
        _, my_fault, their_fault, mine_by, theirs_by, again, days, begins = drawn
        # The quarrel still open for each of them, with whose fault they think it was.
        opens, their_open = (mine ^ MARK) >> FAULT, (theirs ^ MARK) >> FAULT
        # An argument leaves something to settle, and so does being turned away when asking to join.
        unsettled = act == "argue" or act == "join" and outcome == "refused"
        if unsettled:
            faults = self.faults[act]
            if (my_fault >> 11) * UNIT < faults[0]:
                opens, why = number << 2 | 1, why + _OWN_FAULT
            else:
                opens, why = number << 2 | 2, why + _THEIR_FAULT
            if (their_fault >> 11) * UNIT < faults[1]:
                their_open, their_why = number << 2 | 1, their_why + _OWN_FAULT
            else:
                their_open, their_why = number << 2 | 2, their_why + _THEIR_FAULT
        elif act == "apologize":
            accepted = outcome == "accepted"
            their_why += _ACCEPTED if accepted else _NOT_ACCEPTED
            if not mishap:
                opens = 0
                if accepted and their_open >> 2 == (follows or 0):
                    their_open = 0
        elif act == "join":
            their_why += _ACCEPTED
        effects = self.effects["mishap" if mishap else act][outcome]
        self.feel(number, 0, one, two, mine, effects[0], mine_by, why, opens)
        self.feel(number, 1, two, one, theirs, effects[1], theirs_by, their_why, their_open)
        # They may meet again soon after a quarrel if they are near each other anyway.
        if (not unsettled or (again >> 11) * UNIT >= self.again
                or not self.memory.share(one, two, at)):
            return unsettled, None
        first, second = (one, two) if (begins >> 11) * UNIT < 0.5 else (two, one)
        return unsettled, (at + DAY + int((days >> 11) * UNIT * (self.days - 1) * DAY), first, second)

    def feel(self, number: int, role: int, me: int, other: int, felt: int, effect: list,
             number_drawn: int, why: int, opens: int) -> None:
        """What an act changes for one of the two, and their side of it."""
        strength = 0.6 + 0.8 * ((number_drawn >> 11) * UNIT)
        by_trust, by_affection, by_resentment = effect
        trust, affection, resentment = felt & 127, felt >> 7 & 127, felt >> 14 & 127
        if by_trust:
            trust += round(strength * by_trust)
            trust = 0 if trust < 0 else 100 if trust > 100 else trust
        if by_affection:
            affection += round(strength * by_affection)
            affection = 0 if affection < 0 else 100 if affection > 100 else affection
        if by_resentment:
            resentment += round(strength * by_resentment)
            resentment = 0 if resentment < 0 else 100 if resentment > 100 else resentment
        self.memory.felt(number, role, me, other, why, felt,
                         MARK | opens << FAULT | resentment << 14 | affection << 7 | trust)
