"""Keyed random draws: the result depends only on the key, never on call order."""
import hashlib
import struct

_NUMBERS = [struct.Struct(f">{count}Q").unpack for count in range(1, 9)]


def draw(seed: int, subject_id: int, purpose: str, occurrence: int) -> float:
    key = f"{seed}:{subject_id}:{purpose}:{occurrence}".encode()
    number = int.from_bytes(hashlib.blake2b(key, digest_size=8).digest(), "big")
    return (number >> 11) / 2**53


def draw_many(seed: int, subject_id: int, purpose: str, occurrence: int,
              count: int) -> list[float]:
    """Up to eight values from one hash, each in [0, 1)."""
    if not 1 <= count <= 8:  # blake2b gives at most 64 bytes
        raise ValueError("one hash carries one to eight values")
    key = f"{seed}:{subject_id}:{purpose}:{occurrence}".encode()
    digest = hashlib.blake2b(key, digest_size=count * 8).digest()
    return [(number >> 11) * 2**-53 for number in _NUMBERS[count - 1](digest)]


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
