"""Keyed random draws: the result depends only on the key, never on call order."""
import hashlib
import struct

UNIT = 2**-53  # (number >> 11) * UNIT is in [0, 1)
_NUMBERS = {8 * count: struct.Struct(f">{count}Q").unpack for count in range(1, 9)}
_EIGHT, _hash = _NUMBERS[64], hashlib.blake2b


def draw(seed: int, subject_id: int, purpose: str, occurrence: int) -> float:
    key = f"{seed}:{subject_id}:{purpose}:{occurrence}".encode()
    number = int.from_bytes(hashlib.blake2b(key, digest_size=8).digest(), "big")
    return (number >> 11) / 2**53


def draw_raw(seed: int, subject_id: int, purpose: str, occurrence: int,
             count: int) -> tuple[int, ...]:
    """The numbers behind `draw_many`, for whoever may need only the first few of them."""
    if not 1 <= count <= 8:  # blake2b gives at most 64 bytes
        raise ValueError("one hash carries one to eight values")
    if count == 8:  # what is wanted most often, and what blake2b gives of itself
        return _EIGHT(_hash(f"{seed}:{subject_id}:{purpose}:{occurrence}".encode()).digest())
    size = 8 * count
    return _NUMBERS[size](_hash(
        f"{seed}:{subject_id}:{purpose}:{occurrence}".encode(), digest_size=size).digest())


def draw_many(seed: int, subject_id: int, purpose: str, occurrence: int,
              count: int) -> list[float]:
    """Up to eight values from one hash, each in [0, 1)."""
    return [(number >> 11) * UNIT
            for number in draw_raw(seed, subject_id, purpose, occurrence, count)]


def draw_int(seed: int, subject_id: int, purpose: str, occurrence: int, upper: int) -> int:
    return int(draw(seed, subject_id, purpose, occurrence) * upper)


def stream(seed: int, subject_id: int, purpose: str):
    """A function giving one value in [0, 1) after another, all from this key. For drawing a
    whole life at once, where the number of draws depends on what came before."""
    def values():
        block = 0
        while True:
            key = f"{seed}:{subject_id}:{purpose}:{block}".encode()
            for number in struct.unpack(">64Q", hashlib.shake_128(key).digest(512)):
                yield (number >> 11) / 2**53
            block += 1

    return values().__next__
