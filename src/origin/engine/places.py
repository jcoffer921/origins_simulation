"""What each workplace is: a library, a diner, a farm (J2a).

A kind is an entry of the world's own saved settings (`work.places`): when the public may come in, which pupils a
school has, whether people shop or eat there, and which approved lines fit. The sector of a workplace says none of
that. It is still saved, for reports.

Three things are kept apart: when the public may come in (here), who is at work (days.py), and whether a service is
covered (shifts.py). Nothing here reads who works somewhere or who anyone is.

A world made before J2a has no such settings and goes on by sector: `read` gives None. Rules:
docs/superpowers/specs/2026-12-31-j2-real-places.md
"""
import bisect
import datetime
import json

from origin.engine import calendar
from origin.engine.clock import DAY
from origin.engine.rng import draw_int

SCHOOL = "Education"
_SIZES = ((1, "No staff"), (4, "Micro"), (9, "Small"), (21, "Medium"), (41, "Large"))


def size(employees: int) -> str:
    """A label for how many work there now, on all shifts. It never makes or ends a post."""
    at = bisect.bisect_right([start for start, _ in _SIZES], employees)
    return _SIZES[at][1] if at < len(_SIZES) else "Major"


def week(kind: dict) -> tuple:
    """When the public may come in, Monday first: [from, to] in quarter hours, or None."""
    if "hours" not in kind:
        return (None,) * 7
    first = kind.get("from", 0)
    return tuple(tuple(kind["hours"]) if first <= day < first + kind.get("days", 7) else None for day in range(7))


class Places:
    def __init__(self, rules: dict, kinds: dict[int, str], towns: dict[int, int], reach: dict[int, int]):
        """The settings, workplace -> kind, workplace -> town, and town -> county."""
        self.rules, self.kinds, self.towns, self.reach = rules, kinds, towns, reach
        self._weeks = {name: week(kind) for name, kind in rules["kinds"].items()}
        self._schools: dict[tuple, list[int]] = {}

    def of(self, place: int) -> dict:
        return self.rules["kinds"][self.kinds[place]]

    def scene(self, place: int) -> str:
        """Whose approved lines fit a small moment there. Empty: only those that fit anywhere."""
        return self.of(place).get("scene", "")

    def week(self, place: int) -> tuple:
        return self._weeks[self.kinds[place]]

    def schools(self, town: int, began: int, day: int) -> list[int]:
        """The schools for a pupil of this town who began in the year `began`: those at home, or else those of the
        first town of the county that has this year of school."""
        date = calendar.to_date(day * DAY)
        year = max(1, (date.year if date.month >= 9 else date.year - 1) - began + 1)
        if (town, year) not in self._schools:  # schools never close
            county = [place for place in self.kinds if "grades" in self.of(place)
                      and self.reach[self.towns[place]] == self.reach[town]]
            last = max((self.of(place)["grades"][1] for place in county), default=0)
            fit = [place for place in county
                   if self.of(place)["grades"][0] <= min(year, last) <= self.of(place)["grades"][1]]
            self._schools[town, year] = [place for place in fit if self.towns[place] == town] or [
                place for place in fit if self.towns[place] == self.towns[fit[0]]]
        return self._schools[town, year]


    def moves(self, years: range) -> list[tuple[int, int, int, int]]:
        """(town, year, from when, other town) for the pupils who began in each of these years in a town that does not
        have all the years of school: from when they go to school in the other one."""
        last = max((self.of(place)["grades"][1] for place in self.kinds if "grades" in self.of(place)), default=0)
        found = []
        for town in sorted(set(self.towns.values())):
            for year in range(1, last + 1):
                there = self.schools(town, 2000, calendar.to_time(datetime.date(2000 + year, 1, 1)) // DAY)
                if there and self.towns[there[0]] != town:
                    found += [(town, began, calendar.to_time(datetime.date(began + year - 1, 9, 1)), self.towns[there[0]]) for began in years]
                    break
        return found


def read_kinds(conn) -> dict[int, str]:
    return dict(conn.execute("SELECT workplace_id, kind FROM workplace_kind ORDER BY workplace_id"))


def read(conn) -> Places | None:
    row = conn.execute("SELECT settings FROM world_policy").fetchone()
    rules = row and json.loads(row[0]).get("work", {}).get("places")
    return rules and Places(
        rules, read_kinds(conn), dict(conn.execute("SELECT id, region_id FROM workplace")),
        dict(conn.execute("SELECT id, COALESCE(parent_id, id) FROM region")))


def kind_of(conn, place: int) -> str | None:
    row = conn.execute("SELECT kind FROM workplace_kind WHERE workplace_id = ?", (place,)).fetchone()
    return row and row[0]


def name(rules: dict, seed: int, place: int, kind: str, town: str, used) -> str:
    """From the list for this kind, by draws of its own. Never one that is or was in use in the county."""
    names = [one.replace("{town}", town) for one in rules["names"][kind]]
    free, again = [one for one in names if one not in used], 2
    while not free:
        free = [one for one in (f"{one} {again}" for one in names) if one not in used]
        again += 1
    return free[draw_int(seed, place, "place name", 0, len(free))]


def owner(rules: dict, seed: int, place: int, kind: str) -> str:
    """A label only."""
    owners = rules["kinds"][kind]["owners"]
    return owners[draw_int(seed, place, "place owner", 0, len(owners))]


def put(conn, place: int, kind: str, used_property: int, ownership: str) -> None:
    conn.execute("INSERT INTO workplace_kind VALUES (?, ?, ?, ?)", (place, kind, used_property, ownership))
