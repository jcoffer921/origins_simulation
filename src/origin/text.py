"""Comparing names as people type them."""
import unicodedata

_APOSTROPHES = dict.fromkeys(map(ord, "'’‘ʼ`´"))


def plain(text: str) -> str:
    """Without capitals, accents, apostrophes or extra spaces: Renée O'Brien is renee obrien."""
    text = text.translate(_APOSTROPHES)
    if not text.isascii():
        text = "".join(letter for letter in unicodedata.normalize("NFKD", text)
                       if not unicodedata.combining(letter))
    return " ".join(text.casefold().split())
