"""Draw the portrait parts from the character sheets, once, during development.

Usage: py -3.14 tools/portrait_parts.py

Traces the 15 hairstyles of sheet 03 and the 12 facial hair styles of sheet 10 onto the 64 x 64
grid, draws faces, eyes, brows and tops to the proportions of sheets 07 and 08, and writes
src/origin/web/assets/portraits/parts.txt. The game reads only that file, never the sheets.

A letter is a role, not a color:  o d h l hair, dark to light   s k skin and its outline
t u top and its folds   w v white cloth and its folds   e eyes   . nothing
"""
import collections
import pathlib
import random
import struct
import zlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
SHEETS = (ROOT / "docs/design/characters/references-v2.0/Origin-Character-References-v2.0"
          / "Characters")
OUT = ROOT / "src/origin/web/assets/portraits/parts.txt"
SIZE = 64
CREAM = (255, 247, 233)
# style: (middle between the eyes, their height, the box it is drawn in)
HAIR = {
    "buzz cut": (181, 235, 90, 272, 140, 340), "low fade": (479.2, 235, 385, 570, 115, 340),
    "high top": (770, 235, 680, 860, 105, 340), "twists": (1058.5, 234, 945, 1160, 105, 338),
    "afro": (1355.2, 233.5, 1230, 1480, 85, 338), "cornrows": (180.5, 557, 95, 265, 445, 658),
    "locs": (479.5, 553.5, 370, 585, 440, 658), "box braids": (767.7, 553.2, 662, 872, 438, 658),
    "high puff": (1059, 560.5, 965, 1150, 408, 658),
    "twin puffs": (1358, 561.8, 1230, 1484, 445, 658), "curls": (178.7, 864.5, 78, 275, 750, 963),
    "side part": (476.8, 864.5, 378, 565, 755, 963), "bob": (763.7, 864.5, 660, 868, 762, 963),
    "waves": (1061.5, 863.5, 932, 1180, 748, 963),
    "high pony": (1344.2, 863.5, 1258, 1482, 728, 963)}
UNEVEN = {"twists", "curls", "side part", "waves", "high pony"}  # not mirrored
LONG = {"afro", "locs", "box braids", "bob", "waves", "high pony"}  # reaches below the ears
SCALP = {"cornrows", "box braids", "twin puffs"}  # skin shows between the hair
# style: (middle between the eyes, their height, furthest from the middle, first row, last row)
FACIAL = {
    "mustache": (947.2, 199.5, 8, 45, 48), "handlebar": (1313.5, 199.5, 14, 45, 52),
    "chin puff": (223.5, 509, 3, 51, 55), "goatee": (592, 509, 8, 51, 60),
    "circle beard": (947.2, 509, 8, 45, 57), "van dyke": (1313, 509, 6, 45, 57),
    "chin strap": (223.5, 809.5, 16, 44, 55), "short boxed": (592, 809.5, 16, 42, 56),
    "full beard": (947.2, 809.5, 16, 42, 60), "long beard": (1313.5, 809.5, 16, 42, 63)}
# Half the width of the skin in each row below the ears.
JAWS = {
    "round": [14, 14, 14, 13, 13, 12, 11, 9], "oval": [13, 13, 12, 12, 11, 10, 9, 7],
    "square": [13, 13, 13, 13, 13, 13, 12, 11], "long": [12, 12, 11, 10, 9, 8, 7, 6, 5]}
BELOW_EARS = 45


def read_png(path: pathlib.Path):
    """(width, height, rows of RGB bytes) of an 8-bit RGB picture."""
    data, at, packed = path.read_bytes(), 8, b""
    while at < len(data):
        size, kind = struct.unpack(">I4s", data[at:at + 8])
        body = data[at + 8:at + 8 + size]
        at += 12 + size
        if kind == b"IHDR":
            width, height, *form = struct.unpack(">IIBBBBB", body)
            assert form == [8, 2, 0, 0, 0], (path.name, form)
        elif kind == b"IDAT":
            packed += body
    raw, line, before, rows = zlib.decompress(packed), width * 3, bytearray(width * 3), []
    for y in range(height):
        method, row = raw[y * (line + 1)], bytearray(raw[y * (line + 1) + 1:(y + 1) * (line + 1)])
        for i in range(line if method else 0):
            left, up = row[i - 3] if i > 2 else 0, before[i]
            corner = before[i - 3] if i > 2 else 0
            if method == 4:
                guess = left + up - corner
                near = min((abs(guess - left), 0, left), (abs(guess - up), 1, up),
                           (abs(guess - corner), 2, corner))[2]
            else:
                near = (0, left, up, (left + up) // 2)[method]
            row[i] = (row[i] + near) & 255
        rows.append(row)
        before = row
    return width, height, rows


def role(red: int, green: int, blue: int) -> str:
    most = max(red, green, blue)
    if green > red + 12 or min(red, green, blue) > 170:
        return "."  # the sheet's shirt or its paper
    if red > 190 and green > 130 and blue < 90:
        return "y"  # a hair tie
    if most < 34:
        return "o"
    if red - blue > 38:
        return "s"
    return "d" if most < 48 else "h" if most < 66 else "l" if most < 100 else "."


def trace(sheet, middle: float, eyes: float, box: tuple, step: float) -> list[list[str]]:
    """What most of each grid square is, with the middle between the eyes at (32, 39)."""
    width, height, rows = sheet
    grid = []
    for y in range(SIZE):
        line = []
        for x in range(SIZE):
            found = collections.Counter()
            for i in range(36):
                across = int(middle + (x - 32 + (i % 6 + .5) / 6) * step)
                down = int(eyes + (y - 39 + (i // 6 + .5) / 6) * step)
                inside = box[0] <= across < box[1] and box[2] <= down < box[3]
                found[role(*rows[down][across * 3:across * 3 + 3]) if inside else "."] += 1
            line.append(found.most_common(1)[0][0])
        grid.append(line)
    return grid


def out(x: int) -> int:
    """How far a column is from the middle, from 1."""
    return 32 - x if x < 32 else x - 31


def mirror(grid) -> None:
    for row in grid:
        row[32:] = row[31::-1]


def tidy(grid, least: int) -> None:
    """Drop specks: pieces of fewer squares than `least`."""
    left = {(x, y) for y in range(SIZE) for x in range(SIZE) if grid[y][x] != "."}
    while left:
        piece, todo = set(), [left.pop()]
        while todo:
            x, y = todo.pop()
            piece.add((x, y))
            for near in ((x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                if near in left:
                    left.remove(near)
                    todo.append(near)
        if len(piece) < least:
            for x, y in piece:
                grid[y][x] = "."


def blank() -> list[list[str]]:
    return [["."] * SIZE for _ in range(SIZE)]


def hair(sheet, style: str) -> list[list[str]]:
    middle, eyes, *box = HAIR[style]
    grid = trace(sheet, middle, eyes, box, 54.5 / 12)
    for y, row in enumerate(grid):
        for x, found in enumerate(row):
            far = out(x)
            face = far <= 13 and 36 <= y or far <= 11 and y >= 30 and found == "s"
            below = y >= 38 and not (style in LONG and (style != "high pony" or x >= 45))
            if style in SCALP and found == "s" and y < 30:
                row[x] = "s"
            elif found == "s" or below or face or (y >= 52 and far <= 9):
                row[x] = "."
    if style not in UNEVEN:
        mirror(grid)
    tidy(grid, 12)
    return grid


def facial(sheet, style: str) -> list[list[str]]:
    middle, eyes, furthest, first, last = FACIAL[style]
    grid = trace(sheet, middle, eyes, (0, 1536, 0, 948), 56.3 / 12)
    for y, row in enumerate(grid):
        for x, found in enumerate(row):
            if not first <= y <= last or out(x) > furthest or found in "sy":
                row[x] = "."
    mirror(grid)
    tidy(grid, 5)
    return grid


def stubble(heavy: bool) -> list[list[str]]:
    """Single squares, as the sheet has them: along the jaw, or also round the mouth."""
    grid, scatter = blank(), random.Random(7)
    for y in range(46 if heavy else 48, 53):
        for x in range(SIZE):
            edge = JAWS["oval"][y - BELOW_EARS] - out(x)
            near = edge < (5 if heavy else 3) or y >= 51 or heavy and y in (46, 47) and out(x) < 7
            if edge >= 0 and near and scatter.random() < (0.5 if heavy else 0.3):
                grid[y][x] = "h"
    return grid


def face(shape: str) -> list[list[str]]:
    """The head with its ears and neck. The top of it is always the same, so all hair fits."""
    grid, jaw = blank(), JAWS[shape]
    wide = {y: 8 for y in (22, 23)} | {y: 11 for y in (24, 25)}
    wide |= {y: 14 for y in range(26, 37)} | {y: 15 for y in range(37, BELOW_EARS)}
    wide |= {BELOW_EARS + number: half for number, half in enumerate(jaw)}
    chin = max(wide)
    for y in range(chin + 1, 59):  # the neck, in the shadow of the chin at first
        for x in range(27, 37):
            grid[y][x] = "k" if y < chin + 4 else "s"
    for y, half in wide.items():
        for x in range(32 - half, 32 + half):
            grid[y][x] = "s"
    for y in range(36, chin + 2):  # an outline, below the hair
        half, near = wide.get(y, 0), max(wide.get(y - 1, 0), wide.get(y + 1, 0))
        for x in range(SIZE):
            if half < out(x) <= max(near, half + (y in wide)):
                grid[y][x] = "k"
    return grid


def eyes(style: str) -> list[list[str]]:
    grid = blank()
    first = {"close-set": 28, "wide-set": 22}.get(style, 25)
    for y in range(38, 41) if style == "short" else range(36, 42):
        for x in (first, first + 1):
            grid[y][x] = "e"
    mirror(grid)
    return grid


def brows(style: str) -> list[list[str]]:
    """Level ones, so that they never look like a mood. Set for eyes at the usual distance."""
    grid = blank()
    squares = {"none": [], "fine": [(x, 33) for x in range(23, 28)],
               "thick": [(x, y) for x in range(23, 28) for y in (32, 33)],
               "arched": [(x, 32) for x in range(24, 27)] + [(23, 33), (27, 33)]}
    for x, y in squares[style]:
        grid[y][x] = "d"
    mirror(grid)
    return grid


def top(style: str, broad: int) -> list[list[str]]:
    """Shoulders and a neckline. `broad` is half the width at the bottom."""
    grid = blank() + [["."] * SIZE for _ in range(3)]
    halves = [broad - 7, broad - 7, broad - 4, broad - 4, broad - 2, broad - 1] + [broad] * 5
    for y, half in enumerate(halves, 56):
        for x in range(32 - half, 32 + half):
            far = out(x)
            above = halves[y - 57] if y > 56 else 0
            grid[y][x] = "u" if far == half or far > above or (
                far == broad - 5 and y >= 62) else "t"

    def put(y: int, near: int, far: int, letter: str) -> None:
        for x in range(SIZE):
            if near <= out(x) <= far:
                grid[y][x] = letter

    if style == "crewneck":
        put(56, 1, 5, "."), put(57, 1, 4, "."), put(56, 6, 7, "u"), put(57, 5, 6, "u")
        put(58, 1, 5, "u")
    elif style == "collared shirt":
        for y in range(56, 60):
            put(y, 1, 60 - y, "."), put(y, 61 - y, 64 - y, "w"), put(y, 65 - y, 65 - y, "u")
        for y in range(60, len(grid)):
            put(y, 1, 1, "u")
    elif style == "open jacket":
        for y in range(56, len(grid)):
            put(y, 1, 5, "w"), put(y, 6, 6, "u")
        put(56, 1, 5, "."), put(57, 1, 4, "."), put(57, 5, 5, "v"), put(58, 1, 4, "v")
    elif style == "hoodie":
        put(55, 6, 9, "u"), put(56, 1, 5, "."), put(56, 6, 9, "t"), put(56, 10, 10, "u")
        put(57, 1, 4, "."), put(57, 5, 9, "t"), put(57, 10, 10, "u"), put(58, 1, 9, "u")
        for y in (60, 61, 62):
            put(y, 3, 3, "w")
    elif style == "romper":
        put(56, 1, 4, "."), put(57, 1, 6, "u")
        for y in (59, 61):
            put(y, 1, 1, "u")
    return grid


def baby_hair() -> list[list[str]]:
    """A thin cap with one curl, as on sheet 07."""
    grid = blank()
    for y, half in {20: 8, 21: 9, 22: 11, 23: 12, 24: 13, 25: 14, 26: 14, 27: 14, 28: 15, 29: 15,
                    30: 15, 31: 15}.items():
        inner = {25: 6, 26: 9, 27: 10, 28: 11, 29: 12, 30: 13, 31: 13}.get(y, 0)
        for x in range(SIZE):
            if inner < out(x) <= half:
                grid[y][x] = "o" if y == 20 or out(x) == half else "h"
    for x, y in ((31, 19), (32, 19), (31, 18), (32, 18), (31, 17), (32, 17), (33, 16), (34, 16),
                 (33, 15), (34, 15)):
        grid[y][x] = "o"
    return grid


def main() -> None:
    from_hair, from_beards = (read_png(SHEETS / name) for name in (
        "03-Hairstyles.png", "10-Facial-Hair.png"))
    parts = {f"face {shape}": face(shape) for shape in JAWS}
    parts |= {f"eyes {style}": eyes(style) for style in ("classic", "short", "close-set", "wide-set")}
    parts |= {f"brows {style}": brows(style) for style in ("none", "fine", "thick", "arched")}
    parts |= {f"hair {style}": hair(from_hair, style) for style in HAIR} | {"hair baby": baby_hair()}
    parts |= {"beard light stubble": stubble(False), "beard heavy stubble": stubble(True)}
    parts |= {f"beard {style}": facial(from_beards, style) for style in FACIAL}
    parts |= {f"top {style} {size}": top(style, broad)
              for style in ("crewneck", "collared shirt", "open jacket", "hoodie")
              for size, broad in (("adult", 19), ("teen", 17), ("child", 15))}
    parts["top romper baby"] = top("romper", 14)
    lines = ["# Portrait parts, drawn by tools/portrait_parts.py from docs/design/characters.",
             "# [part] and its first row and column on the 64 x 64 grid, then its rows."]
    for name, grid in parts.items():
        used = [(x, y) for y in range(len(grid)) for x in range(SIZE)
                if grid[y][x] != "."] or [(0, 0)]
        left, right = min(x for x, _ in used), max(x for x, _ in used)
        first, last = min(y for _, y in used), max(y for _, y in used)
        lines += [f"[{name}] {first} {left}",
                  *("".join(grid[y][left:right + 1]) for y in range(first, last + 1))]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(parts)} parts, {OUT.stat().st_size:,} bytes: {OUT}")


if __name__ == "__main__":
    main()
