"""The numbers by which pages name people and posts.

The world numbers both in the order in which they were made, so those numbers would show who was
created or born first and that a workplace grew (docs/benchmarks/stage1a-privacy-audit.md, 6 and 7).
A public number is the internal one shuffled, with a key that belongs to this one save and is shown
nowhere. Nothing is saved for it: the same save always gives the same numbers, and a copy, which is
a save of its own, gives others.

What the player keeps beside a save, bookmarks and answers, still holds the internal numbers.
"""
import functools
import hashlib

_HALF = 18  # bits. Two halves are 36 bits, so at most eleven digits.
_PART = (1 << _HALF) - 1
MOST = 1 << 2 * _HALF
_ROUNDS = 6


class Numbers:
    def __init__(self, save_id: str):
        self._key = hashlib.blake2b(save_id.encode(), digest_size=32, person=b"public numbers").digest()
        self.person = functools.cache(lambda npc_id: self._shuffled("person", npc_id))
        self.post = functools.cache(lambda post_id: self._shuffled("post", post_id))

    def whose(self, number: int) -> int | None:
        """The internal number of a person, or of nobody. None if it cannot be one at all."""
        if not 0 < number <= MOST:
            return None
        left, right = divmod(number - 1, _PART + 1)
        for turn in reversed(range(_ROUNDS)):
            left, right = right ^ self._mix("person", turn, left), left
        return left << _HALF | right

    def _shuffled(self, kind: str, internal: int) -> int:
        """Each internal number has exactly one public one, for every step can be undone."""
        if not 0 <= internal < MOST:
            raise ValueError("too many for a public number")
        left, right = divmod(internal, _PART + 1)
        for turn in range(_ROUNDS):
            left, right = right, left ^ self._mix(kind, turn, right)
        return (left << _HALF | right) + 1

    def _mix(self, kind: str, turn: int, half: int) -> int:
        found = hashlib.blake2b(f"{kind}:{turn}:{half}".encode(), digest_size=4, key=self._key)
        return int.from_bytes(found.digest()) & _PART
