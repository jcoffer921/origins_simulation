"""Keyed random draws: the result depends only on the key, never on call order."""
import hashlib


def draw(seed: int, subject_id: int, purpose: str, occurrence: int) -> float:
    key = f"{seed}:{subject_id}:{purpose}:{occurrence}".encode()
    number = int.from_bytes(hashlib.blake2b(key, digest_size=8).digest(), "big")
    return (number >> 11) / 2**53


def draw_int(seed: int, subject_id: int, purpose: str, occurrence: int, upper: int) -> int:
    return int(draw(seed, subject_id, purpose, occurrence) * upper)
