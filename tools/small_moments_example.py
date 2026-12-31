"""A world with small moments written by hand, to see how they look on a page (M3, part 1).

Usage: py -3.14 tools/small_moments_example.py <empty folder>

Makes a new world called EXAMPLE there and lives one year in it. Every page of it that shows a small
moment says that it is an example, and nobody in it acts of their own accord. It then says how to
open it, and whose pages to look at. Your own worlds are not touched.
"""
import datetime
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from origin.config import default_config  # noqa: E402
from origin.engine import calendar, places  # noqa: E402
from origin.engine.clock import YEAR  # noqa: E402
from origin.engine.commands import Saves  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.knowledge import player  # noqa: E402
from origin.store import encounters  # noqa: E402
from origin.store.db import open_save  # noqa: E402
from origin.store.encounters import Side  # noqa: E402
from origin.world import lines  # noqa: E402
from origin.world.region import create_world  # noqa: E402

NAME = "EXAMPLE"
PUPIL = ("EXISTS (SELECT 1 FROM education WHERE npc_id = {0}.id AND occupation = 0 AND started < 0"
         " AND ended IS NULL)")


def the_children(conn) -> tuple[int, int, int, int]:
    """(a child of 8 to 11, a brother or sister of 6 to 12, a classmate, their town)."""
    return conn.execute(
        "SELECT me.id, two.id, mate.id, me.region_id FROM npc me JOIN npc two"
        " ON two.household_id = me.household_id AND two.id != me.id JOIN npc mate"
        " ON mate.region_id = me.region_id AND mate.household_id != me.household_id"
        " AND ABS(mate.birth_time - me.birth_time) < ? WHERE -me.birth_time BETWEEN ? AND ?"
        " AND -two.birth_time BETWEEN ? AND ? AND EXISTS (SELECT 1 FROM family_edge a"
        " JOIN family_edge b ON a.from_id = b.from_id WHERE a.to_id = me.id AND b.to_id = two.id)"
        f" AND {PUPIL.format('me')} AND {PUPIL.format('two')} AND {PUPIL.format('mate')}"
        " ORDER BY me.id, two.id, mate.id LIMIT 1",
        (YEAR // 4, 8 * YEAR, 10 * YEAR, 7 * YEAR, 11 * YEAR)).fetchone()


def where(conn, town: int, scene: str) -> int:
    """The first place in a town where the lines for such a scene fit."""
    kinds = places.read(conn)
    return next(place for place in kinds.kinds if kinds.towns[place] == town and kinds.scene(place) == scene)


def the_adults(conn) -> tuple[int, int, int, int, int]:
    """(someone who works in a shop, a coworker, another adult of the town, the shop, a kitchen)."""
    kinds = places.read(conn)
    shops = ", ".join(str(place) for place in kinds.kinds if kinds.scene(place) == "Business")
    *found, town = conn.execute(
        "SELECT a.npc_id, b.npc_id, (SELECT MIN(n.id) FROM npc n WHERE n.region_id = w.region_id"
        " AND n.birth_time < ? AND n.household_id NOT IN (SELECT household_id FROM npc WHERE id IN"
        " (a.npc_id, b.npc_id))), w.id, w.region_id FROM job a JOIN job b ON b.workplace_id = a.workplace_id"
        " AND b.npc_id > a.npc_id JOIN workplace w ON w.id = a.workplace_id JOIN npc one"
        " ON one.id = a.npc_id WHERE a.ended IS NULL AND b.ended IS NULL"
        f" AND w.id IN ({shops})"
        " AND one.birth_time BETWEEN ? AND ? ORDER BY 1, 2 LIMIT 1",
        (-65 * YEAR, -50 * YEAR, -30 * YEAR)).fetchone()
    return *found, where(conn, town, "Hospitality")


def main(folder: pathlib.Path) -> tuple[int, int]:
    if folder.exists() and any(folder.iterdir()):
        raise SystemExit(f"{folder} is not empty")
    saves = Saves(folder)
    create_world(saves.path(NAME), seed=2026, social=False)
    store = open_save(saves.path(NAME))
    kept = lines.read()
    encounters.begin(store, kept, example=True)
    child, sibling, mate, town = the_children(store.conn)
    worker, coworker, elder, shop, kitchen = the_adults(store.conn)
    school, cafe = where(store.conn, town, "Education"), where(store.conn, town, "Hospitality")
    advance(store, default_config(), 1)  # what follows then falls within the year lived below
    codes = {line.code: line for line in kept.lines}

    def act(month: int, day: int, code: str, one: int, two: int, place: int, tie: str,
            inside: bool = False, third: int | None = None, follows: int | None = None) -> int:
        found = codes[code]
        sides = [Side(npc_id, 1) for npc_id in (one, two, third) if npc_id is not None]
        return encounters.save(
            store, at=calendar.to_time(datetime.date(2026, month, day)) + 1, act=found.act,
            answer=found.answer, tie=tie, sides=sides, place=place, inside=inside, line=code,
            follows=follows)

    mates, home, work, near = "schoolmates", "household", "coworkers", "neighbors"
    act(1, 20, "NH09", elder, worker, shop, near)
    act(2, 11, "CP04", child, mate, school, mates)
    act(3, 3, "WH05", worker, coworker, shop, work, inside=True)
    quarrel = act(4, 14, "CA02", mate, child, school, mates)
    act(4, 14, "plain.protect.none", sibling, child, school, home, third=mate, follows=quarrel)
    act(4, 22, "CX02", child, mate, school, mates, follows=quarrel)
    act(5, 9, "FP05", child, sibling, cafe, home, inside=True)
    shouting = act(6, 2, "WA05", worker, coworker, shop, work, inside=True)
    act(6, 12, "plain.apologize.none", coworker, worker, shop, work, follows=shouting)
    act(8, 17, "plain.argue.none", elder, worker, shop, near)
    act(9, 23, "CJ03", child, mate, school, mates)
    act(10, 6, "plain.help.refused", worker, elder, kitchen, near, inside=True)
    act(11, 19, "CH12", child, sibling, school, home)
    act(12, 4, "WH14", coworker, worker, shop, work, inside=True)
    store.close()
    for npc_id in (child, worker):
        saves.set_bookmark(NAME, npc_id, True)
    saves.advance(NAME, "example", saves.status(NAME)["revision"], months=12)
    return child, worker


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    child, worker = main(pathlib.Path(sys.argv[1]))
    print(f'py -3.14 -m origin.web --saves "{sys.argv[1]}" --port 8027 --developer')
    print(f"Then open  http://127.0.0.1:8027/w/{NAME}  , where both are bookmarked,")
    conn = player.open_read(pathlib.Path(sys.argv[1]) / f"{NAME}.save")
    child, worker = map(player.PlayerView(conn).numbers.person, (child, worker))
    conn.close()
    print(f"or  /w/{NAME}/p/{child}  (a child)  and  /w/{NAME}/p/{worker}  (an adult).")
