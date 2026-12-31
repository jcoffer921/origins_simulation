"""The towns of a new world and who works where (J2a).

Working lives are made first, by the same recipe as before (lives.py): when, in what and in which town somebody
worked. Only then does each post, held or empty, get a real place, and each earlier job as well. So a smallest crew
can neither qualify anybody nor give them a past they did not have, and no post is added to fill one.

    1. The posts of each occupation are counted in each town, or in the county for those of `county`.
    2. The smallest crews get theirs, in the order of towns.toml. If there are too few, somebody is short.
    3. The rest go, one at a time, to whichever place is furthest below its share by the table.

Who takes which place is drawn. For work that is counted in the county, those who live in the town come first.

To check towns.toml and config/place-names.toml after a change: py -3.14 -m origin.world.places
"""
import collections
import dataclasses
import functools
import pathlib
import re
import tomllib
import typing

from origin.config import default_config
from origin.engine import places
from origin.engine.occupations import OCCUPATIONS
from origin.engine.rng import draw
from origin.text import plain
from origin.world import names as people_names

_FILE = pathlib.Path(__file__).with_name("towns.toml")
_NUMBER = {o.name: o.id for o in OCCUPATIONS.values()}
_NOT_USED = ("Millbrook Pottery",)  # belongs to a handwritten case
# Words that places of different kinds may share. Any other word belongs to one kind, so that unrelated places do not
# look like a chain.
ORDINARY = frozenset("""
    & a and of the to
    crestwood county country town
    lane line main road square street
    blue golden green red silver white
    9 four two
    bright clear early fresh full long morning old open
    company farm grill house market office repair services supply
""".split())


class PlacesError(Exception):
    """For whoever edits the files."""


@dataclasses.dataclass(frozen=True)
class Spot:
    kind: str
    name: str | None  # None: a private place
    first: str | None  # what this private place is called in every new world. None: drawn from the names for its kind
    staff: dict  # occupation -> its posts here on average
    crew: dict  # occupation -> its smallest crew
    rank: int  # which smallest crews come first


class Plan(typing.NamedTuple):
    towns: dict[str, tuple[Spot, ...]]
    county: frozenset
    move: tuple
    names: dict[str, list[str]]


class Post(typing.NamedTuple):
    """One post to be placed. `holder` None: an empty one."""
    town: int
    occupation: int
    holder: int | None
    home: int | None
    number: int  # its own, for drawing


def check_names(lists: dict) -> None:
    """`lists`: kind -> the names for its places."""
    blocked = {plain(name) for name in people_names.lines(people_names.FOLDER / "blocked-full-names.txt")}
    lasts = {plain(name) for name in people_names.lines(people_names.FOLDER / "blocked-last-names.txt")}
    seen: dict[str, str] = {plain(name): "a handwritten case" for name in _NOT_USED}
    for kind, names in lists.items():
        if not names:
            raise PlacesError(f"there is no name for: {kind}")
        for name in names:
            if name != " ".join(name.split()) or not name or re.search(r"[{}]", name.replace("{town}", "")):
                raise PlacesError(f"{name!r} is empty, or has spaces or marks that do not belong")
            words = plain(name.replace("{town}", "")).split()
            if any(" ".join(pair) in blocked for pair in zip(words, words[1:])) or lasts.intersection(words):
                raise PlacesError(f"{name!r} is like a blocked name")
            for whole in {name.replace("{town}", town) for town in ("Millbrook", "Oakridge", "Fairmont")}:
                if seen.setdefault(plain(whole), kind) != kind or names.count(name) > 1:
                    raise PlacesError(f"{whole!r} is there twice: {seen[plain(whole)]} and {kind}")
        if len({plain(name) for name in names}) < len(names):
            raise PlacesError(f"a name is there twice: {kind}")
    of_word: dict[str, tuple] = {}
    for kind, names in lists.items():
        for name in names:
            for word in set(plain(name.replace("{town}", "")).replace("-", " ").split()) - ORDINARY:
                other, where = of_word.setdefault(word, (name, kind))
                if where != kind:
                    raise PlacesError(f"{word!r} belongs to one kind of place, but is in {other!r} ({where}) and {name!r} ({kind})")


@functools.cache
def read() -> Plan:
    raw = tomllib.loads(_FILE.read_text("utf-8"))
    settings = default_config().work
    kinds, names = settings["places"]["kinds"], settings["places"]["names"]
    first = [(spot["kind"], spot["first"]) for spots in raw.values() if isinstance(spots, list)
             for spot in spots if "first" in spot]
    check_names({kind: these + [name for of, name in first if of == kind] for kind, these in names.items()})
    county, move, crews = raw.pop("county"), raw.pop("move"), raw.pop("crew")
    towns = {}
    for town, spots in raw.items():
        found = []
        for spot in spots:
            if spot["kind"] not in kinds or ("name" in spot) == (spot["kind"] in names):
                raise PlacesError(f"{spot['kind']}: not in the settings, or named both ways or neither way")
            if "first" in spot and spot["kind"] not in names:
                raise PlacesError(f"{spot['kind']}: only a private place has a first name")
            rank = next((n for n, crew in enumerate(crews) if spot["kind"] in crew["kinds"]), len(crews))
            staff = {_NUMBER[name]: posts for name, posts in spot["staff"].items()}
            crew = {_NUMBER[name]: posts for name, posts in crews[rank]["posts"].items()} if rank < len(crews) else {}
            # Shops open every day and all other places: at least one in each main occupation as well.
            if "Retail worker" in (crews[rank]["posts"] if rank < len(crews) else ("Retail worker",)):
                crew = {o: 1 for o, posts in staff.items() if posts >= 1} | crew
                rank = len(crews)
            if not crew.keys() <= staff.keys():
                raise PlacesError(f"{spot['kind']}: its smallest crew is not among its staff")
            found.append(Spot(spot["kind"], spot.get("name"), spot.get("first"), staff, crew, rank))
        towns[town] = tuple(found)
    return Plan(towns, frozenset(county), tuple(move), names)


def named(rules: dict, seed: int, spots: list[tuple[int, Spot]], reach: dict[int, tuple[int, str]]) -> list[str]:
    """The name of each place, in order. `rules`: the settings of `places`. `reach`: town -> (its county, its name)."""
    kept, used, found = {name for _, spot in spots for name in (spot.name, spot.first)}, {}, []
    for place, (region, spot) in enumerate(spots, 1):
        county, town = reach[region]
        taken = used.setdefault(county, set(kept))
        found.append(spot.name or spot.first or places.name(rules, seed, place, spot.kind, town, taken))
        taken.add(found[-1])
    return found


def names(seed: int) -> list[tuple[str, str, str]]:
    """(town, kind, name) of every place a new world of three towns starts with."""
    towns = read().towns
    spots = [(town, spot) for town in towns for spot in towns[town]]
    found = named(default_config().work["places"], seed, spots, {town: (1, town) for town in towns})
    return [(town, spot.kind, name) for (town, spot), name in zip(spots, found)]


def share(posts: int, weights: list[float], crews: list[int]) -> list[int]:
    """How many posts of one occupation each place gets. The places come in the order of their crews."""
    found, left, whole = [], posts, sum(weights)
    for crew in crews:
        found.append(min(crew, left))
        left -= found[-1]
    for _ in range(left):
        found[max(range(len(found)), key=lambda n: (posts * weights[n] / whole - found[n], -n))] += 1
    return found


class Placing:
    """`spots`: workplace -> (its town, what it is). `reach`: town -> (its county, its name)."""

    def __init__(self, seed: int, spots: dict[int, tuple[int, Spot]], reach: dict[int, tuple[int, str]], plan: Plan):
        self.seed, self.reach, self.plan = seed, reach, plan
        self.town_of = {place: town for place, (town, _) in spots.items()}
        self.county = {_NUMBER[name] for name in plan.county}
        self.spots = {place: spot for place, (_, spot) in spots.items()}
        self.at: dict[tuple, list[int]] = collections.defaultdict(list)  # (where, occupation) -> workplaces
        for place, spot in sorted(self.spots.items(), key=lambda one: (one[1].rank, one[0])):
            town = self.town_of[place]
            for occupation in spot.staff:
                self.at["town", town, occupation].append(place)
                self.at["county", reach[town][0], occupation].append(place)

    def _pool(self, town: int, occupation: int) -> tuple:
        if occupation in self.county or not self.at.get(("town", town, occupation)):
            return "county", self.reach[town][0], occupation
        return "town", town, occupation

    def _drawn(self, posts, what: str) -> list[Post]:
        """In an order by lot. Held posts first, so that the smallest crews do not begin with an empty one."""
        return sorted(posts, key=lambda post: (post.holder is None, draw(self.seed, post.number, what, post.occupation),
                                               post.number))

    def _moved(self, posts: list[Post]) -> dict[Post, int]:
        """post -> its new town, for the few that change town."""
        found, towns = {}, {(county, name): town for town, (county, name) in self.reach.items()}
        for move in self.plan.move:
            for county in {county for county, _ in self.reach.values()}:
                one, other = towns.get((county, move["from"])), towns.get((county, move["to"]))
                if one is None or other is None:
                    continue
                those = [p for p in posts if p.town == one and p.occupation == _NUMBER[move["occupation"]]]
                those = self._drawn(those, "moved post")
                those.sort(key=lambda post: post.home != other)
                found |= {post: other for post in those[:move["posts"]]}
        return found

    def posts(self, posts: list[Post]) -> list[int]:
        """The workplace of each, in the same order."""
        moved, pools = self._moved(posts), collections.defaultdict(list)
        for post in posts:
            pools[self._pool(moved.get(post, post.town), post.occupation)].append(post)
        found = {}
        for pool, those in pools.items():
            occupation, places = pool[2], self.at[pool]
            counts = share(len(those), [self.spots[place].staff[occupation] for place in places],
                           [self.spots[place].crew.get(occupation, 0) for place in places])
            crews = [min(count, self.spots[place].crew.get(occupation, 0)) for place, count in zip(places, counts)]
            seats = [place for place, crew in zip(places, crews) for _ in range(crew)] + [
                place for place, count, crew in zip(places, counts, crews) for _ in range(count - crew)]
            waiting = self._drawn(those, "workplace")
            by_home: dict[int | None, collections.deque] = collections.defaultdict(collections.deque)
            for post in waiting:
                by_home[post.home if post.holder is not None else None].append(post)
            line = collections.deque(waiting)
            for place in seats:
                near = by_home[self.town_of[place]] if pool[0] == "county" else line
                while near and near[0] in found:
                    near.popleft()
                if not near:
                    near = line
                    while near[0] in found:
                        near.popleft()
                found[near.popleft()] = place
        return [found[post] for post in posts]

    def earlier(self, npc_id: int, number: int, town: int, occupation: int, following: int | None) -> int:
        """Where a job from before was: by the same shares, and not where they went next, if it was also done
        anywhere else."""
        pool = self._pool(town, occupation)
        for places in (self.at[pool], self.at["county", self.reach[town][0], occupation]):
            if places := [place for place in places if place != following]:
                break
        else:
            return following
        left = draw(self.seed, npc_id, "earlier workplace", number) * sum(
            self.spots[place].staff[occupation] for place in places)
        for place in places:
            left -= self.spots[place].staff[occupation]
            if left < 0:
                break
        return place


if __name__ == "__main__":
    try:
        kept = read()
    except (PlacesError, OSError, KeyError, ValueError) as problem:
        raise SystemExit(f"The towns or their names cannot be used: {problem}")
    print("The towns are good:", ", ".join(f"{len(spots)} places in {town}" for town, spots in kept.towns.items()) + ",",
          sum(map(len, kept.names.values())), f"names for {len(kept.names)} kinds of private place.")
