"""The picture that portraits are judged by: residents and families of a new world.

Usage: py -3.14 tools/portrait_sheet.py <empty folder> [seed]

Makes a world, picks 40 residents at random and three families of three generations by a fixed
rule, and saves portraits.html and portraits.png there: once on the light page and once on the
dark one, at the size the game uses. Nothing is chosen for its looks. Needs Edge or Chrome.
"""
import base64
import collections
import html
import pathlib
import random
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

from browser_acceptance import BROWSERS  # noqa: E402
from origin.engine import calendar  # noqa: E402
from origin.knowledge import looks, player  # noqa: E402
from origin.web import portrait  # noqa: E402
from origin.world.region import create_world  # noqa: E402

WIDTH, HEIGHT = 1840, 1910
STYLE = """
body { max-width: none; margin: 0; padding: 0; display: flex; }
section { width: 920px; padding: 16px 20px; background: var(--page); color: var(--text);
  min-height: 1910px; }
h1 { font-size: 22px; margin: 0; } h2 { font-size: 16px; margin: 14px 0 6px; } p { margin: 0; color: var(--soft); }
.row { display: flex; flex-wrap: wrap; gap: 6px 4px; justify-content: flex-start; }
figure { margin: 0; width: 84px; text-align: center; font-size: 11px; line-height: 1.25; }
figure img { width: 64px; height: 64px; display: block; margin: 0 auto 2px; border-radius: 6px;
  background: var(--tile); image-rendering: pixelated; }
figure.big { width: 132px; } figure.big img { width: 128px; height: 128px; }
.elders { display: flex; justify-content: center; }
.branches { display: flex; justify-content: center; gap: 10px; }
.branch { border-top: 2px solid var(--line); padding-top: 5px; }
.branch .row { justify-content: center; max-width: 264px; }
"""


def families(conn) -> list[tuple]:
    """(two elders, [(child, [grandchildren])]): the two couples with the most descendants, then
    the one with the most that has adopted. Nobody appears twice."""
    children, adopted = collections.defaultdict(set), set()
    for parent, child, kind in conn.execute("SELECT from_id, to_id, kind FROM family_edge"
                                            " WHERE kind IN ('biological', 'adoptive')"):
        children[parent].add(child)
        if kind == "adoptive":
            adopted.add(child)
    found = []
    for one, two in conn.execute("SELECT from_id, to_id FROM family_edge WHERE kind = 'partner'"):
        shared = sorted(children.get(one, set()) & children.get(two, set()))
        branches = [(child, sorted(children.get(child, ()))) for child in shared]
        size = len(shared) + sum(len(young) for _, young in branches)
        # Three to four branches fit across the picture.
        if 2 <= len(shared) <= 4 and any(young for _, young in branches):
            everyone = {one, two, *shared, *(who for _, young in branches for who in young)}
            found.append((-size, one, two, branches, bool(everyone & adopted), everyone))
    found.sort(key=lambda row: row[:3])
    chosen, seen = [], set()
    for wanted in (False, False, True):
        row = next(row for row in found if not row[5] & seen and (row[4] or not wanted))
        seen |= row[5]
        chosen.append(row[1:4])
    return chosen, adopted


def main(folder: pathlib.Path, seed: int) -> None:
    if folder.exists() and any(folder.iterdir()):
        raise SystemExit(f"{folder} is not empty")
    folder.mkdir(parents=True, exist_ok=True)
    create_world(folder / "portraits.save", seed=seed)
    conn = player.open_read(folder / "portraits.save")
    view, seen = player.PlayerView(conn), looks.Looks(conn, seed)
    births = dict(conn.execute("SELECT id, birth_time FROM npc WHERE death_time IS NULL"))
    chosen, adopted = families(conn)
    parents = collections.defaultdict(list)
    for parent, child in conn.execute("SELECT from_id, to_id FROM family_edge WHERE kind IN"
                                      " ('biological', 'adoptive')"):
        parents[child].append(parent)

    def show(who: int, *, big: bool = False, partner: bool = False) -> str:
        picture = base64.b64encode(portrait.draw(seen.at(who, view.as_of))).decode()
        name, age = view._name(who), calendar.age(births[who], view.as_of)
        note = ", partner" if partner else ", adopted" if who in adopted else ""
        return (f'<figure class="{"big" if big else ""}"><img alt="" src="data:image/png;base64,{picture}">'
                f"{html.escape(name)}<br>{age}{note}</figure>")

    picked = random.Random(seed).sample(sorted(births), 40)
    body = ["<h2>40 residents, picked at random</h2>",
            f'<div class="row">{"".join(map(show, picked))}</div>']
    for number, (one, two, branches) in enumerate(chosen, 1):
        parts = []
        for child, young in branches:
            partners = sorted({parent for grandchild in young for parent in parents[grandchild]}
                              - {child})
            parts.append(f'<div class="branch"><div class="row">{show(child)}'
                         f'{"".join(show(who, partner=True) for who in partners)}'
                         f'</div><div class="row">{"".join(map(show, young))}</div></div>')
        body.append(f"<h2>Family {number}</h2><div class='elders'>{show(one)}{show(two)}</div>"
                    f'<div class="branches">{"".join(parts)}</div>')
    body.append('<h2>Twice the size, for a person\'s own page</h2><div class="row">'
                + "".join(show(who, big=True) for who in picked[:6]) + "</div>")
    css = (ROOT / "src/origin/web/style.css").read_text("utf-8")
    light, dark = re.findall(r":root \{(.*?)\}", css, re.S)
    sections = "".join(
        f'<section style="{re.sub(chr(10), " ", colors)} --tile: {tile}"><h1>{name}</h1>'
        f"{''.join(body)}</section>"
        for name, colors, tile in (("Light page", light, "#d9d2c3"), ("Dark page", dark, "#737a84")))
    page = folder / "portraits.html"
    page.write_text(f"<!DOCTYPE html><meta charset='utf-8'><style>{css}{STYLE}</style>{sections}", "utf-8")
    conn.close()
    browser = next(path for path in BROWSERS if pathlib.Path(path).exists())
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--user-data-dir={folder / 'browser'}", f"--window-size={WIDTH},{HEIGHT}",
                    f"--screenshot={folder / 'portraits.png'}", page.as_uri()],
                   check=True, capture_output=True, timeout=60)
    print(folder / "portraits.png")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    main(pathlib.Path(sys.argv[1]).resolve(), int(sys.argv[2]) if len(sys.argv) == 3 else 2026)
