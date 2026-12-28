"""Draws a look as a 64 x 64 picture, from small transparent parts on one grid.

The parts are letters in a text file, one for each role, and are colored here, so one hairstyle
serves every hair color. Everyone looks straight ahead with a level brow: no part shows a mood.
"""
import functools
import pathlib
import struct
import zlib

from origin.knowledge.looks import Look

SIZE = 64
_FILE = pathlib.Path(__file__).with_name("assets") / "portraits" / "parts.txt"
# Sheet 02, read from the picture: warm, neutral and cool, each from dark to light.
SKIN = ((105, 60, 37), (148, 79, 43), (173, 103, 57), (206, 142, 88), (230, 170, 109), (246, 203, 155),
        (111, 65, 43), (145, 86, 54), (175, 116, 75), (209, 152, 109), (235, 184, 136), (248, 215, 180),
        (105, 54, 46), (139, 75, 61), (189, 121, 91), (215, 157, 127), (234, 185, 157), (251, 220, 199))
# From the outline to the light parts.
_HAIR = {"black": ((20, 15, 19), (38, 29, 33), (56, 44, 49), (76, 62, 68)),
         "dark brown": ((36, 20, 18), (62, 36, 32), (88, 54, 46), (112, 72, 60)),
         "brown": ((58, 33, 20), (94, 56, 34), (130, 82, 50), (156, 104, 68)),
         "auburn": ((66, 26, 16), (108, 46, 26), (148, 68, 38), (176, 92, 56)),
         "blond": ((104, 70, 36), (160, 116, 60), (206, 160, 92), (230, 192, 128))}
_GREY = ((66, 60, 68), (112, 106, 112), (152, 146, 152), (184, 178, 182))
_WHITE = ((116, 110, 112), (176, 170, 170), (214, 209, 206), (236, 232, 228))
# Top and its folds, from the clothes on sheet 01.
_CLOTH = (((28, 94, 90), (12, 50, 52)), ((228, 168, 40), (150, 98, 16)), ((150, 48, 62), (92, 24, 38)),
          ((112, 136, 96), (62, 80, 54)), ((160, 124, 200), (104, 74, 146)), ((52, 76, 134), (26, 38, 78)),
          ((214, 106, 42), (140, 58, 18)), ((226, 110, 88), (156, 62, 50)))
BROWS_ASIDE = {"close-set": -2, "wide-set": 3}  # brows follow the eyes, and never meet
_UP = 3  # the parts leave this much free above the tallest hair, and the top is drawn below it
# How each age is drawn: columns and rows left out of the head, by their distance from the middle
# and by number; how far the head and the top move down; and the size of the top.
_STAGES = {"adult": ((), (), 0, 0, "adult"), "teen": ((), (), 0, 0, "teen"),
           "child": ((8, 12), (30, 46), 4, 1, "child"),
           "toddler": ((8, 11, 13), (28, 31, 43, 47), 8, 2, "child"),
           "baby": ((8, 11, 13), (28, 31, 43, 47), 9, 3, "baby")}


def _read() -> dict[str, tuple[int, int, tuple[str, ...]]]:
    """part -> (first row, first column, rows of letters)."""
    parts = {}
    for block in _FILE.read_text("utf-8").split("\n[")[1:]:
        head, *rows = block.strip("\n").split("\n")
        name, place = head.split("] ")
        parts[name] = (*map(int, place.split()), tuple(rows))
    return parts


PARTS = _read()


def _squares(part: str):
    first, left, rows = PARTS[part]
    for y, row in enumerate(rows, first):
        for x, letter in enumerate(row, left):
            if letter != ".":
                yield x, y, letter


@functools.lru_cache(4096)
def draw(look: Look) -> bytes:
    """A PNG with nothing behind the person."""
    columns, lines, down, lower, size = _STAGES[look.stage]
    xs = [x for x in range(SIZE) if (32 - x if x < 32 else x - 31) not in columns]
    ys = [y for y in range(SIZE) if y not in lines]
    across = {x: number + (SIZE - len(xs)) // 2 for number, x in enumerate(xs)}
    along = {y: number + down for number, y in enumerate(ys)}
    skin, natural = SKIN[look.skin], _HAIR[look.color]
    whole = (natural, natural, _GREY, _WHITE)[look.grey]
    temples = _GREY if look.grey == 1 else whole
    fixed = {"s": skin, "k": tuple(value * 11 // 20 for value in skin), "e": (12, 10, 14),
             "w": (250, 240, 220), "v": (206, 190, 164), "y": (245, 175, 30)}
    fixed["t"], fixed["u"] = _CLOTH[look.cloth]
    picture = [[None] * SIZE for _ in range(SIZE)]

    def put(x: int, y: int, color: tuple, head: bool = True) -> None:
        if head:
            if x not in across or y not in along:
                return
            x, y = across[x], along[y] - _UP
        else:
            y += lower - _UP
        if 0 <= y < SIZE:
            picture[y][x] = color

    def lay(part: str, *, aside: int = 0) -> None:
        kind = part.split()[0]
        for x, y, letter in _squares(part):
            if letter in fixed:
                color = fixed[letter]
            else:
                side = 16 <= x < 22 or 42 <= x < 48  # beside the face
                grey = kind == "beard" and y >= 50 or kind == "hair" and side and 26 <= y <= 44
                color = (temples if grey else whole)["odhl".index(letter)]
            put(x + (-aside if x < 32 else aside), y, color, kind != "top")

    hair = "baby" if look.stage == "baby" else look.hair
    first, left, rows = PARTS[f"hair {hair}"]
    for y, row in enumerate(rows, first):  # hair on both sides also falls behind the jaw
        if y >= 28 and left + len(row) - len(row.lstrip(".")) <= 20 and left + len(row.rstrip(".")) >= 44:
            for x in range(18, 46):
                put(x, y, whole[0])
    lay(f"face {look.face}")
    lay("top romper baby" if size == "baby" else f"top {look.top} {size}")
    lay(f"eyes {look.eyes}")
    lay(f"brows {look.brows}", aside=BROWS_ASIDE.get(look.eyes, 0))
    if look.beard:
        lay(f"beard {look.beard}")
    lay(f"hair {hair}")
    return _png(picture)


def _png(picture) -> bytes:
    def chunk(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    rows = b"".join(b"\0" + b"".join(bytes((*color, 255)) if color else b"\0\0\0\0" for color in row)
                    for row in picture)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))
