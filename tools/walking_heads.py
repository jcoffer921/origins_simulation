"""Draws the heads, hairstyles and skin tones for the walking figure, on the pixel grid of its sheet.

Usage: py -3.14 tools/walking_heads.py <empty folder>

It writes PNG sheets with nothing behind them. They are art for review: the game loads none of them. The first
head and its hair are Jay's own (docs/design/animations/taller-walk-v1.0/head.webp), kept below as letters. The rest is
drawn here in the same colors. The styles follow sheet 03, and the faces and tones follow the portraits.

A cell is 80 by 64: the top of a cell of the walking sheet, with 16 more rows above it for tall hair. So a head drawn
at (0, -16) in a cell of that sheet sits on the neck. Rows: front, back, left. The right side is the left one, mirrored.
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from origin.web import portrait  # noqa: E402

WIDE, HIGH, ABOVE, LEFT = 80, 64, 16, 20  # LEFT: the column where the letters begin
VIEWS = ("front", "back", "left")
FACES = ("round", "oval", "square", "long")
STYLES = ("low fade", "buzz cut", "high top", "twists", "afro", "cornrows", "locs", "box braids", "high puff",
          "twin puffs", "curls", "side part", "bob", "waves", "high pony")
LINE = {"#": (24, 15, 34), "%": (48, 26, 44), "W": (255, 243, 211), "V": (255, 251, 234)}
SKIN = {"a": (80, 39, 54), "b": (129, 58, 50), "c": (181, 84, 52), "d": (203, 101, 53), "e": (239, 136, 73),
        "f": (255, 167, 105)}
HAIR = {"0": (32, 22, 39), "1": (50, 32, 53), "2": (73, 49, 70), "3": (100, 69, 81)}

# Jay's head, from row 3 down. Letters: # and % lines, 0 to 3 hair, a to g skin, W and V eyes
JAYS = {"front": """
...................###....................
...............###########................
............#######132#####...............
...........####13#1211#132###.............
..........##1#1210021#1211####............
.........##120021#00###21#132##...........
.........#002#0######22#########..........
.........##000#12#122#1#122#22##..........
........##1#0#12#12111#12111#11##.........
........#002#0020021000021000000#.........
........##000#00#00000#00000#00##.........
.........##00##00#00####00##0###..........
..........####0######000#######...........
..........#%0cdeeeeeeeeeeeeec0%#..........
..........#%0cd####eee####ec0%#...........
.........#c%0c#ddddeeedddd#c0%c#..........
........#ce%0cd%V#%eee%#V%ec0%ec#.........
........#cc%cdcW##WeeeW##Wcdc%cc#.........
........#ccbcdgc##cegec##cgdcbcc#.........
.........#cccdeeeeeegceeeeedccc#..........
..........#%ccdddeecbceeddddc%#...........
...........##cddddeeeeebdddc##............
............#ccdddaaaaaddddc#.............
.............#ccdeefffedddc#..............
..............#ccdddddddcc#...............
...............##ccccccc##................
.................#######..................""", "back": """
...................###....................
...............###########................
............#######132#####...............
...........####13#1211#132###.............
..........##1#1210021#1211####............
.........##120021#00###21#132##...........
.........#002#0#####122#########..........
.........##000#122###11#122#22##..........
........##1#0#121#122##12111#11##.........
........#002###2#121###02###0000#.........
........##0#122#####122##122#00##.........
.........##1211#12#1211#12111###..........
.........#0021#121002100021000#...........
.........##0000021#0000#00000##...........
..........##00#0000#00###00##0#...........
.........#c%####00#####00###0%c#..........
........#ce%0021###0011111100%ec#.........
........#cc%c012200001111110c%cc#.........
........#ccbcc1112222221111ccbcc#.........
.........#ccccb00000000000bcccc#..........
..........#%ccb00000000000bcc%#...........
...........##ccb111111111bbc##............
............#ccbbbbbbbbbbbcc#.............
.............#cbbbbbbbbbbbc#..............
..............#ccccccccccc#...............
...............##ccccccc##................
.................#######..................""", "left": """
...................###....................
...............###########................
..............#####231#######.............
............###231#1121#31####............
...........####1121#1200121#1##...........
..........##231#12###00#120021##..........
.........#########221#####0#200#..........
.........##22#221#11###221#000##..........
........##11#11121##221#121#0#1##.........
........#000000120#11121#200#200#.........
........##00#00000000120000#000##.........
........#c##0##00##00000#0##00##..........
.......#%cd######000#00###0####...........
.......#%cdeeeeee000###1111110#...........
.......#%c####eee000%111111110#...........
.......#%ceeee#ee00cec11111110#...........
.......#%ce#V##eeeceeec1111110#...........
........#ce##WWeeeccbcc1111210#...........
.......#cff##eeeeeccbcc111210#............
......#ceeeeeeeeeedcdcc01210#.............
.......#cbbdeeeeeddd%cc01110#.............
........#cdddbedddddcccc010#..............
........#aaaadddddddcccc00#...............
........#ceedddddddccc%%##................
.........#cddddddccc%###..................
..........#ccccccc###.....................
...........#######........................"""}


def read(rows: str) -> dict:
    return {(x, y): "e" if letter == "g" else letter for y, row in enumerate(rows.strip("\n").split("\n"), 3)
            for x, letter in enumerate(row) if letter != "."}


def oval(cx, cy, rx, ry) -> set:
    return {(x, y) for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1)
            for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1)
            if ((x - cx) / (rx + 0.35)) ** 2 + ((y - cy) / (ry + 0.35)) ** 2 <= 1}


def box(x0, y0, x1, y1) -> set:
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def around(x, y) -> tuple:
    return (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)


# --- Heads without hair ---

SKULL = {"front": oval(20, 15, 10, 10), "back": oval(20, 15, 10, 10), "left": {(x, y) for x, y in oval(19.5, 14.5, 12, 9.5) if y < 15 or x < 31}}


def bald(view: str) -> dict:
    """Jay's face, with the hair replaced by a skull in the same light."""
    jays, head = read(JAYS[view]), {}
    lowest = {"front": 16, "back": 27, "left": 16}[view]
    for (x, y) in SKULL[view]:
        if y <= lowest:
            edge = any(p not in SKULL[view] for p in around(x, y)) and y < lowest - (view != "front")
            away = (x - 18) / 11 + (y - 11) / 14
            head[x, y] = "#" if edge else "f" if (x - 16) ** 2 + 2 * (y - 9) ** 2 < 9 else "d" if x < 12 and y > 12 and view == "front" else "e" if away < 0.55 else "d" if away < 0.95 else "c"
    for (x, y), letter in jays.items():
        if y < 16 or view == "back" and letter in "0123":
            continue
        if letter in "0123":  # hair beside the face, or on the back of the head seen from the side
            letter = "d" if view == "left" and x < 26 or view == "front" and x < 14 else "c"
        elif letter in "#%" and view == "left" and x > 14 and 15 < y < 24 and (x + 1, y) in jays and (x - 1, y) in jays:
            letter = "c"
        elif letter == "%" and view != "left" and 15 < y < 21 and (x < 13 or x > 27):
            letter = "c" if x > 27 else "d"
        elif letter == "%" and view == "left" and x < 10:
            letter = "d"
        head[x, y] = letter
    if view == "back":  # the neck below the skull
        for (x, y), letter in list(head.items()):
            if letter in "#%" and all(p in head for p in around(x, y)):
                letter = "d" if y < 22 else "c"
            head[x, y] = "d" if y > 21 and letter == "e" else letter
    for x, y in list(head):  # one line all around
        if y < 24 and any(p not in head for p in around(x, y)):
            head[x, y] = "#"
    return head


def shaped(face: str, view: str) -> dict:
    """The four faces of the portraits. Only the jaw differs, and nothing above the eyes."""
    head = bald(view)
    if face == "round" or view == "back":
        return head
    out = {p: letter for p, letter in head.items() if p[1] < 22}
    if view == "front":
        halves = {"oval": (9, 9, 8, 7, 6, 4, 3), "square": (11, 10, 10, 10, 9, 8, 6), "long": (10, 9, 9, 8, 7, 6, 5, 3)}[face]
        for n, half in enumerate(halves):
            y = 22 + n
            for x in range(20 - half - 1, 20 + half + 2):
                far = abs(x - 20)
                inside = head.get((x, y), "d") if far < 8 else "d"
                out[x, y] = "#" if far > half else "c" if far > half - 2 else inside if inside in "abcdef" else "d"
        y = 22 + len(halves)
        out |= {(x, y): "#" for x in range(20 - halves[-1], 20 + halves[-1] + 1)}
        if face == "long":  # the mouth sits a row lower
            for x in range(18, 23):
                out[x, 25], out[x, 26], out[x, 27] = "d", "a", "e"
    else:
        for (x, y), letter in head.items():
            if y >= 22:
                out[x, y] = letter
        if face == "oval":
            for y in (26, 27, 28):
                row = sorted(x for x, yy in head if yy == y)
                out.pop((row[0], y))
                out[row[0] + 1, y] = "#"
        if face == "square":
            for y, x in ((26, 8), (27, 8), (28, 9)):
                for a in range(x + 1, 13):
                    out[a, y] = "c" if y == 28 else "d"
                out[x, y] = "#"
            out |= {(x, 29): "#" for x in range(10, 18)}
        if face == "long":
            for x in range(9, 19):
                out[x, 28], out[x, 29], out[x, 30] = "d", "c", "#"
            out[9, 28] = out[9, 29] = out[18, 29] = "#"
            for x in (9, 18):
                out.pop((x, 30), None)
    return out


# --- Hair ---

class Hair:
    """What lies over a head without hair. Later parts lie over earlier ones."""

    def __init__(self, view: str, seed: str):
        self.view, self.dots, self.roll = view, {}, random.Random(f"{seed} {view}")
        self.head = bald(view)

    def lay(self, shape: set, tone, low: float = 99) -> None:
        """One mass of hair: its tone, darker below `low`, and a line around it. The line is soft on skin."""
        for x, y in shape:
            letter = tone(x, y)
            if y > low + (x + y) % 2 * 2 and letter in "123":
                letter = "0" if letter == "1" else str(int(letter) - 1)
            if any(p not in shape for p in around(x, y)):
                inside = all(p in shape or p in self.head and self.head[p] != "#" for p in around(x, y))
                letter = "0" if inside else "#"
            self.dots[x, y] = letter

    def curls(self, size=5, line=5.2):
        """Small round clumps, lit from the upper left like Jay's."""
        spots = [(x + (row % 2) * size / 2 + self.roll.uniform(-.7, .7), row * (size - 1) + self.roll.uniform(-.6, .6))
                 for row in range(-5, 14) for x in range(-size, 46, size)]

        def tone(x, y):
            dx, dy = min(((x - a, y - b) for a, b in spots), key=lambda d: d[0] ** 2 + 1.4 * d[1] ** 2)
            far = dx * dx + 1.4 * dy * dy
            return "#" if far > line else "2" if dx + dy < -1.2 else "1" if dx + dy < 0.9 else "0"
        return tone

    @staticmethod
    def strands(along, shine=lambda x, y: False):
        """Smooth hair. `along` is the same all the way down one strand."""
        def tone(x, y):
            letter = "1011021"[int(math.floor(along(x, y))) % 7]
            return {"0": "1", "1": "2", "2": "3"}[letter] if shine(x, y) else letter
        return tone

    def rope(self, points, beat=3, start=0) -> None:
        """A braid, a twist or a loc: a line around it, a light and a dark side, and a mark at each turn."""
        path = []
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            n = max(1, round(max(abs(x1 - x0), abs(y1 - y0))))
            path += [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), abs(x1 - x0) > abs(y1 - y0)) for i in range(n)]
        path.append((round(points[-1][0]), round(points[-1][1]), path[-1][2]))
        for x, y, _ in path:
            for a in range(-1, 3):
                for b in (-1, 0, 1):
                    self.dots[x + a, y + b] = "#"
        for n, (x, y, flat) in enumerate(path):
            turn = (n + start) % beat == beat - 1
            first, second = ((x, y), (x, y + 1)) if flat else ((x, y), (x + 1, y))
            self.dots[first] = "1" if turn else "2"
            self.dots[second] = "#" if turn else "0"


def cap(view: str, hairline: int = 12, grow: float = 0.6, nape: int = 23) -> set:
    """Hair close to the skull, down to the hairline, the ears and the nape."""
    if view == "left":
        skull = oval(20, 14.5, 11.5 + grow, 9.5 + grow)
        return {(x, y) for x, y in skull if y <= hairline + max(0, 10 - x) * -0.8 or x >= 17 and y <= 17 or x >= 23 and y <= nape}
    skull = oval(20, 15, 10 + grow, 10 + grow)
    if view == "back":
        return {(x, y) for x, y in skull if y <= nape and (y < 18 or 11 < x < 29)}
    return {(x, y) for x, y in skull if y <= hairline + max(0, abs(x - 20) - 6) * 1.1 and (y <= 17)}


def face_hole(top: int, half: int, lower: int = 60) -> set:
    """The face, left free by hair that hangs beside it."""
    return {(x, y) for x in range(20 - half, 21 + half) for y in range(top, lower)
            if y >= top + max(0, abs(x - 20) - half + 3) * 1.2}


def low_fade(view):
    h = Hair(view, "low fade")
    h.dots = {p: letter for p, letter in read(JAYS[view]).items() if h.head.get(p) != letter}  # his own head, dot for dot
    return h


def buzz_cut(view):
    h = Hair(view, "buzz cut")
    dots = {p: h.roll.random() for p in box(-2, -16, 44, 40)}
    h.lay(cap(view, 11, 0.4, 22), lambda x, y: "2" if dots[x, y] > 0.93 and y < 12 else "1" if dots[x, y] > 0.45 - (x < 18 and y < 11) * 0.35 else "0", 16)
    return h


def high_top(view):
    h = Hair(view, "high top")
    sides = cap(view, 12, 0.4, 22)
    h.lay(sides, lambda x, y: "0" if h.roll.random() < 0.7 else "1")
    x0, x1 = (8, 33) if view == "left" else (8, 32)
    top = {(x, y) for x, y in box(x0, -3, x1, 13) if not (y == -3 and x in (x0, x1)) and (view == "back" or y <= 11 or x > 16 and view == "left" or abs(x - 20) > 8 and view == "front")}
    h.lay(top, h.curls(4, 3.7), 8)
    return h


def twists(view):
    h = Hair(view, "twists")
    h.lay(cap(view, 12, 0.6, 22), h.curls(4, 3.7), 14)
    middle = 20
    for angle in (-100, 100, -78, 78, -56, 56, -36, 36, -18, 18, 0):
        a = math.radians(angle + h.roll.uniform(-5, 5))
        long = 8 + h.roll.uniform(-1, 1.5)
        x, y = middle + math.sin(a) * 8, 12 - math.cos(a) * 6
        out = (x + math.sin(a) * long * .7, y - math.cos(a) * long)
        h.rope([(x, y), out, (out[0] + (2 if angle > 0 else -2), out[1] + 2.5)], start=abs(angle) // 9)
    rows = {"front": [(12, 9), (16, 7), (20, 8), (24, 7), (27, 9)], "back": [(x, y) for y in (6, 11, 16) for x in range(11 + y % 2, 28, 4)],
            "left": [(12, 8), (17, 7), (22, 8), (27, 10), (19, 12), (24, 14), (28, 16)]}[view]
    for n, (x, y) in enumerate(rows):
        h.rope([(x, y), (x + (n % 3 - 1), y + 4)], start=n)
    return h


def afro(view):
    h = Hair(view, "afro")
    whole = oval(21 if view == "left" else 20, 9, 18, 16)
    edge = {p for p in whole if any(q not in whole for q in around(*p))}
    whole -= {p for p in edge if h.roll.random() < 0.3}  # not perfectly round
    if view == "front":
        whole -= face_hole(13, 10)
    if view == "left":
        whole -= {(x, y) for x, y in whole if x < 18 and y > 12 + max(0, x - 14) * 0.6}
    h.lay(whole, h.curls(4, 3.9), 14)
    return h


def cornrows(view):
    """Rows lying flat on the head, with the skin in between, from the forehead to the nape."""
    h = Hair(view, "cornrows")
    if view == "left":
        rows, turns = lambda x, y: y - 4 + (x - 18) ** 2 * (0.022 if x > 18 else 0.012) * -1 + max(0, x - 24) * 0.2, lambda x, y: x + y // 2
    else:
        rows, turns = lambda x, y: (x - 20) * (1 + abs(y - 14) * 0.02) + 22.5, lambda x, y: y

    def tone(x, y):
        across = int(math.floor(rows(x, y))) % 5
        if across == 4:
            return "d" if y > 8 or x > 22 else "e"
        return "#" if across == 3 or turns(x, y) % 3 == 2 and across != 1 else "120"[across]
    h.lay(cap(view, 11, 0.9, 24), tone)
    return h


def _hanging(view, name, long, uneven, beat):
    """Locs and braids: they hang from a part in the middle, beside the face and over the back."""
    h = Hair(view, name)
    ends = lambda n: long - (n * 7 % 5) * uneven  # noqa: E731
    if view == "front":
        for n, x in enumerate((9, 6, 3) if uneven > 1 else (9, 6)):
            for side in (-1, 1):
                a = 20 + side * (20 - x) - (side > 0)
                h.rope([(20 + side * (4 + n), 9), (a - side * 2, 13), (a, 19), (a + side * (n == 2), ends(n))], beat, n)
        h.lay(cap(view, 9, 1.4), lambda x, y: "1", 99)
        for n, reach in enumerate((13, 10.5, 7.5, 4.5, 2)):
            for side in (-1, 1):
                h.rope([(20 + side * 1.5 - (side > 0) * .6, 3), (20 + side * reach * 0.6, 3 + (reach * 0.6) ** 2 / 14 + n * 0.3), (20 + side * reach - (side > 0), 9 + n * (1.1 if n < 4 else 1))], beat, n)
    elif view == "back":
        h.lay(cap(view, 9, 1.2, 24), lambda x, y: "0")
        for n, x in enumerate((6, 32, 9, 29, 12, 26, 15, 23, 18, 20)):
            far = x - 19
            h.rope([(19 + far * 0.2, 3), (19 + far * 0.6, 3 + (far * 0.6) ** 2 / 14), (19 + far * 0.95, 5 + far ** 2 / 17), (x, 19), (x, ends(n))], beat, n)
    else:
        h.lay(cap(view, 9, 1.2, 24), lambda x, y: "0")
        for n, x in enumerate((31, 28, 25, 22, 19, 16)):
            far = x - 18
            h.rope([(18 + far * 0.2, 3), (18 + far * 0.6, 3 + (far * 0.6) ** 2 / 14), (18 + far, 5 + far ** 2 / 17), (x + 1, 20), (x, ends(n) - (n == 5) * 3)], beat, n)
        h.rope([(17, 5), (11, 7), (9, 12)], beat)
    return h


def locs(view):
    return _hanging(view, "locs", 31, 1.4, 4)


def box_braids(view):
    return _hanging(view, "box braids", 45, 0.5, 3)


def _pulled(h, view, toward):
    """Smooth hair drawn up to one point."""
    def along(x, y):
        return math.atan2(y - toward[1], x - toward[0]) * 9
    h.lay(cap(view, 11, 0.7, 23), h.strands(along, lambda x, y: 7 <= y <= 8 and 12 < x < 24), 17)


def high_puff(view):
    h = Hair(view, "high puff")
    x = 23 if view == "left" else 20
    _pulled(h, view, (x, 2))
    puff = oval(x, -2, 12, 8.5)
    puff -= {p for p in puff if any(q not in puff for q in around(*p)) and h.roll.random() < 0.3}
    h.lay(puff, h.curls(4, 3.9), 1)
    return h


def twin_puffs(view):
    h = Hair(view, "twin puffs")
    if view == "left":
        _pulled(h, view, (24, 6))
        puffs = [(25, 6)]
    else:
        for side in (-1, 1):
            half = {(x, y) for x, y in cap(view, 11, 0.7, 23) if (x - 20) * side >= 0.5}
            h.lay(half, h.strands(lambda x, y, s=side: math.atan2(y - 6, x - 20 - s * 14) * 9), 16)
        puffs = [(5, 5), (35, 5)]
    for x, y in puffs:
        puff = oval(x, y, 7.5, 7)
        puff -= {p for p in puff if any(q not in puff for q in around(*p)) and h.roll.random() < 0.3}
        h.lay(puff, h.curls(4, 3.9), y + 2)
    return h


def curls(view):
    h = Hair(view, "curls")
    whole = oval(20.5 if view == "left" else 20, 9.5, 14.5, 10.5)
    for n in range(11):  # an uneven edge
        a = math.radians(-105 + n * 21)
        whole |= oval(20 + math.sin(a) * 13.5, 9.5 - math.cos(a) * 9.5, 2.5, 2.2)
    if view == "front":
        whole = {(x, y) for x, y in whole if y <= 13 + (0, 1, 2, 2, 1, 0, 0, 1)[x % 8] - (13 < x < 16) or not 10 < x < 30 and y < 19}
    elif view == "back":
        whole |= {(x, y) for x, y in box(11, 14, 29, 24) if y <= 23 + (x // 3) % 2 and abs(x - 20) <= 9 - max(0, y - 21)}
    else:
        whole |= box(22, 12, 32, 22) & oval(22, 13, 11.5, 11)
        whole = {(x, y) for x, y in whole if x > 21 or y <= 12 + (x % 4 > 1) + max(0, x - 15) * 0.7}
    h.lay(whole, h.curls(5, 5.0), 15)
    return h


def side_part(view):
    h = Hair(view, "side part")
    if view == "front":
        whole = {(x, y) for x, y in oval(19.5, 12.5, 12.5, 10) if y <= (8 + (27 - x) * 0.42 if x <= 27 else 8 + (x - 27) * 2.4) or (x < 11 or x > 29) and y < 17}
        h.lay(whole, h.strands(lambda x, y: (y * 1.3 + x * 0.55 if x < 27 else x * 1.2 - y * 0.4), lambda x, y: x < 26 and 0 <= y + x * 0.35 - 12 < 2), 14)
        for y in range(4, 9):
            h.dots[27, y] = "#"
    elif view == "back":
        h.lay(cap(view, 9, 1.8, 22), h.strands(lambda x, y: x + (x - 20) * y * -0.012, lambda x, y: 7 <= y + abs(x - 18) * 0.3 < 9), 17)
    else:
        whole = {(x, y) for x, y in oval(20, 13, 13.5, 10.5) if y <= 12 - max(0, 11 - x) or x > 16 and y < 17 or x > 22 and y < 23}
        whole |= oval(11, 8, 4.5, 3.5)
        h.lay(whole, h.strands(lambda x, y: y * 1.2 - x * 0.45 if y < 13 else x * 1.1 + y * .3, lambda x, y: 0 <= y - x * 0.25 - 1.5 < 2 and x < 27), 16)
    return h


def bob(view):
    h = Hair(view, "bob")
    dome = oval(20, 13, 13.5, 11)
    shine = lambda x, y: 7 <= y + abs(x - 18) * 0.25 < 9  # noqa: E731
    if view == "front":
        whole = dome | box(6, 13, 34, 26) - box(6, 26, 6, 26) - box(34, 26, 34, 26)
        whole -= {(x, y) for x, y in face_hole(14, 9) if not (y == 14 and x % 5)}
        h.lay(whole, h.strands(lambda x, y: x + (x - 20) * max(0, 12 - y) * 0.05, shine), 20)
    elif view == "back":
        whole = dome | box(6, 13, 34, 27) - box(6, 27, 6, 27) - box(34, 27, 34, 27)
        h.lay(whole, h.strands(lambda x, y: x + (x - 20) * max(0, 12 - y) * 0.05, shine), 21)
    else:
        whole = dome | box(17, 13, 33, 26)
        whole = {(x, y) for x, y in whole if x >= 15 or y <= 13} - {(33, 26), (17, 26)}
        h.lay(whole, h.strands(lambda x, y: x + (x - 20) * max(0, 12 - y) * 0.05, shine), 20)
    return h


def waves(view):
    h = Hair(view, "waves")
    swing = lambda y: math.sin(y / 2.6) * 1.7 * max(0, min(1, (y - 13) / 7))  # noqa: E731
    tone = h.strands(lambda x, y: x * 1.1 + swing(y) * 1.2 + (x - 23) * max(0, 12 - y) * 0.05, lambda x, y: 6 <= y + abs(x - 17) * 0.3 < 9 or 25 <= y + x % 9 * 0.4 < 27)
    dome = oval(20, 12.5, 13.5, 11.5)
    if view == "left":
        whole = {(x, y) for x, y in dome if x > 15 or y <= 11 - max(0, 12 - x) * 0.3}
        whole |= {(x, y) for y in range(12, 41) for x in range(round(17 + swing(y) * 0.6 + max(0, y - 30) * 0.3), round(33 + swing(y + 3) - max(0, y - 34) * 0.7) + 1)
                  if y <= 38 + 1.6 * math.sin(x * 1.1)}
    elif view == "back":
        whole = dome | {(x, y) for y in range(12, 41) for x in range(round(6 + swing(y) + max(0, y - 34) * 0.4), round(34 + swing(y + 4) - max(0, y - 34) * 0.4) + 1)
                        if y <= 38 + 1.6 * math.sin(x * 1.1)}
    else:
        whole = {(x, y) for x, y in dome - face_hole(9, 9) if y < 15} | {(x, y) for x, y in dome if y < 9 + abs(x - 23) * 0.55 and y < 17}
        for side in (-1, 1):
            for y in range(12, 40):
                thin = max(0, y - 34) * 0.6
                a, b = 5.5 + swing(y) + thin, 12 + max(0, y - 22) * 0.12 + swing(y + 2) * 0.5 * (y > 24) - thin
                whole |= {(x if side < 0 else 40 - x, y) for x in range(round(a), round(b) + 1)}
    h.lay(whole, tone, 34)
    return h


def high_pony(view):
    h = Hair(view, "high pony")
    swing = lambda y: math.sin(y / 3.2) * 1.3  # noqa: E731
    tone = h.strands(lambda x, y: x * 1.2 + swing(y), lambda x, y: -5 <= y < -2 or 12 <= y + x % 6 * 0.5 < 14)
    start, side = {"front": ((27, 0), 34), "back": ((20, 1), 20), "left": ((29, 1), 36)}[view]
    tail = {(x, y) for y in range(0, 31) for x in range(round(side - 4 + swing(y) * .7 + max(0, y - 24) * 0.5), round(side + 4 + swing(y + 2) - max(0, y - 24) * 0.7) + 1)}
    tail |= oval(*start, 7, 5.5) | oval(side - 3 * (side > 20), 0, 7, 5)
    if view == "back":
        _pulled(h, view, start)
        h.lay(tail, tone, 20)
    else:
        h.lay({p for p in tail if p not in SKULL[view] or view == "left" and p[0] > 30}, tone, 20)
        _pulled(h, view, start)
        h.lay(oval(*start, 6 if view == "left" else 5, 4), tone)
    return h


def drawn(style: str, view: str, face: str = "round") -> dict:
    """Head and hair together, in letters."""
    return shaped(face, view) | globals()[style.replace(" ", "_")](view).dots


# --- Colors ---

def skin_ramp(tone: tuple) -> dict:
    """Jay's shading, for another main color. Pale skin gets gentler shadows, dark skin a softer light."""
    light = sum(tone) / 765
    soft = 1 - 0.38 * max(0, (light - 0.5) / 0.4)
    ramp = {}
    for letter in "abcd":
        red, green = (shade / source for shade, source in zip(SKIN[letter][:2], SKIN["e"]))
        ramp[letter] = tuple(round(main * (1 - (1 - part) * soft)) for main, part in zip(tone, (red, green, (red + green) / 2)))
    return ramp | {"e": tone, "f": tuple(round(main + (warm - main) * (0.2 if light < 0.4 else 0.35)) for main, warm in zip(tone, (255, 226, 190)))}


def colors(skin=None, hair=None) -> dict:
    """What each letter becomes. Without a choice: the colors of Jay's sheet."""
    found = LINE | (skin_ramp(portrait.SKIN[skin]) if skin is not None else SKIN) | HAIR
    if hair:
        ramp = {"gray": portrait._GREY, "white": portrait._WHITE}.get(hair) or portrait._HAIR[hair]
        found |= dict(zip("0123", ramp))
    return found


def cell(picture, column: int, row: int, dots: dict, palette: dict, high: int = HIGH) -> None:
    for (x, y), letter in dots.items():
        a, b = x + LEFT, y + ABOVE
        if 0 <= a < WIDE and 0 <= b < high:
            picture[row * high + b][column * WIDE + a] = palette[letter]


def blank(wide: int, high: int) -> list:
    return [[None] * wide for _ in range(high)]


HAIR_COLORS = ("black", "dark brown", "brown", "auburn", "blond", "gray", "white")


def sheets() -> dict:
    made = {}
    heads = blank(WIDE * len(FACES), HIGH * 3)
    hair = blank(WIDE * len(STYLES), HIGH * 3)
    worn = blank(WIDE * len(STYLES), HIGH * 3)
    for row, view in enumerate(VIEWS):
        for column, face in enumerate(FACES):
            cell(heads, column, row, shaped(face, view), colors())
        for column, style in enumerate(STYLES):
            cell(hair, column, row, globals()[style.replace(" ", "_")](view).dots, colors())
            cell(worn, column, row, drawn(style, view), colors())
    tones = blank(WIDE * 6, HIGH * 3)
    for number in range(18):
        cell(tones, number % 6, number // 6, bald("front"), colors(number))
    dyed = blank(WIDE * len(HAIR_COLORS), HIGH)
    for column, color in enumerate(HAIR_COLORS):
        cell(dyed, column, 0, drawn("curls", "front"), colors(hair=color))
    return {"heads": heads, "hair": hair, "hair-worn": worn, "skin-tones": tones, "hair-colors": dyed}


def png(picture) -> bytes:
    import struct
    import zlib

    def chunk(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    rows = b"".join(b"\0" + b"".join(bytes((*color, 255)) if color else b"\0\0\0\0" for color in row) for row in picture)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", len(picture[0]), len(picture), 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    if any(folder.iterdir()):
        raise SystemExit("Choose an empty folder.")
    for name, picture in sheets().items():
        (folder / f"{name}.png").write_bytes(png(picture))
        print(f"{name}.png  {len(picture[0])} x {len(picture)}")
