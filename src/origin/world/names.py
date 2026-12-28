"""What people in a new world are called (N-008). Three files beside this one are made to be edited.

names.json holds the lists:
    "f", "m", "any"   groups of first names for women, men and anyone:
                      {"born": [first year, last year], "names": [...]}
                      Either year may be null, and "born" may be left out: then they suit any year.
    "family"          last names
    "counts"          how many names each list should hold, to notice one that was cut short
blocked-full-names.txt and blocked-last-names.txt hold names never to use, one on each line. Lines
that start with # are notes. Capitals, accents and apostrophes make no difference there. They are
never shown to a player.

To check the files after a change: py -3.14 -m origin.world.names

Names are drawn once, when a world is made, and saved in it, so a change is for new worlds only.
Give region.py a new PRESET_VERSION with it. Nothing in the simulation reads a name, and only the
seed, sex at birth, year of birth and family decide one.
"""
import collections
import json
import pathlib

from origin.text import plain

FOLDER = pathlib.Path(__file__).parent
YEARS = (*range(1935, 2028), 3026)  # when people in a new world were born, and the last year
FEWEST = 20  # first names for each sex in any year: more than the closest relatives anyone can have
_ROOM = 12  # free first names of each sex that a new household's last name should still have
_TRIES = 40
_KEYS = {"f": "names for women", "m": "names for men", "any": "names for anyone",
         "family": "last names"}


class NamesError(Exception):
    """For whoever edits the lists. It may quote a blocked name, so no player sees it."""


def lines(path: pathlib.Path) -> list[str]:
    found = (line.strip() for line in path.read_text("utf-8-sig").splitlines())
    return [line for line in found if line and not line.startswith("#")]


def read(folder: pathlib.Path | None = None) -> dict:
    """The lists, with the blocked full names in plain letters, or why they cannot be used."""
    folder = folder or FOLDER
    lists = json.loads((folder / "names.json").read_text("utf-8-sig"))
    if missing := [key for key in (*_KEYS, "counts") if key not in lists]:
        raise NamesError(f"names.json has no list called {', '.join(missing)}")
    firsts = {key: [name for group in lists[key] for name in group["names"]]
              for key in ("f", "m", "any")}
    for key, found in (firsts | {"family": lists["family"]}).items():
        for name in found:
            if not isinstance(name, str) or not name or name != " ".join(name.split()):
                raise NamesError(f"{name!r} is empty or has spaces that do not belong")
        if len(found) != lists["counts"].get(key):
            raise NamesError(f"there are {len(found)} {_KEYS[key]}, not {lists['counts'].get(key)}")
    # A name for anyone must not be on the other two lists as well.
    for found in (firsts["f"] + firsts["any"], firsts["m"] + firsts["any"], lists["family"]):
        if twice := [name for name, times in collections.Counter(map(plain, found)).items()
                     if times > 1]:
            raise NamesError(f"these names are there twice: {', '.join(twice)}")
    blocked = [plain(name) for name in lines(folder / "blocked-full-names.txt")]
    if wrong := [name for name in blocked if " " not in name]:
        raise NamesError(f"a blocked full name needs a first and a last name: {', '.join(wrong)}")
    lasts = {plain(name) for name in lines(folder / "blocked-last-names.txt")}
    if wrong := [name for name in lists["family"] if plain(name) in lasts]:
        raise NamesError(f"these last names are blocked: {', '.join(wrong)}")
    most = max(collections.Counter(name.split()[-1] for name in blocked).values(), default=0)
    for sex, who in (("f", "girls"), ("m", "boys")):
        for year in YEARS:
            found = len(_suiting(lists[sex] + lists["any"], year))
            if found < FEWEST:
                raise NamesError(f"there are {found} names for {who} born in {year}; "
                                 f"at least {FEWEST} are needed")
            if found - most < FEWEST:
                raise NamesError("too many full names are blocked for one last name")
    return lists | {"blocked": frozenset(blocked)}


def _suiting(groups: list[dict], year: int) -> list[str]:
    """The first names for this year of birth, each once, in the order of the file."""
    found = {}
    for group in groups:
        first, last = group.get("born", (None, None))
        if (first is None or first <= year) and (last is None or year <= last):
            found |= dict.fromkeys(group["names"])
    return list(found)


def close(one: str, two: str) -> bool:
    """Whether two first names are the same or one letter apart, such as Ava and Eva."""
    one, two = sorted((plain(one), plain(two)), key=len)
    if len(two) - len(one) > 1:
        return False
    same = next((at for at, (a, b) in enumerate(zip(one, two)) if a != b), len(one))
    return one[same + (len(one) == len(two)):] == two[same + 1:]


class Names:
    """Hands out the names of one new world, where everyone is living. `roll` gives a whole number
    below its second argument, for the purpose and attempt it is asked about."""

    def __init__(self, lists: dict):
        self.lists = lists
        self._used = collections.Counter()  # (last name, first name) -> people who have it
        self._by_year: dict[tuple[str, int], list[str]] = {}
        self._barred: dict[str, set[str]] = {}  # last name -> first names it may not have

    def suiting(self, sex: str, year: int) -> list[str]:
        if (sex, year) not in self._by_year:
            self._by_year[sex, year] = _suiting(self.lists[sex] + self.lists["any"], year)
        return self._by_year[sex, year]

    def _blocked(self, given: str, family: str) -> bool:
        if family not in self._barred:
            self._barred[family] = {
                name for key in ("f", "m", "any") for group in self.lists[key]
                for name in group["names"] if plain(f"{name} {family}") in self.lists["blocked"]}
        return given in self._barred[family]

    def family(self, year: int, roll) -> str:
        """A last name for a new household, whose first adult was born about this year. One that
        many people already have is passed over while others still have room."""
        lasts = self.lists["family"]

        def room(family: str) -> int:
            return min(sum(not self._used[family, name] and not self._blocked(name, family)
                           for name in self.suiting(sex, year)) for sex in "fm")

        for attempt in range(_TRIES):
            family = lasts[roll("family", len(lasts), attempt)]
            if room(family) >= _ROOM:
                return family
        return max(lasts, key=room)  # the first of the roomiest

    def _choose(self, names: list[str], family: str, near, roll) -> str:
        """Never a first name in `near`: those of parents, children, brothers, sisters and partner.
        Rather one that nobody living has with this last name, and then one that is more than a
        letter apart from those in `near`."""
        choices = [name for name in names if name not in near]
        ranks = [(self._used[family, name], any(close(name, other) for other in near))
                 for name in choices]
        best = min(ranks)
        choices = [name for name, rank in zip(choices, ranks) if rank == best]
        return choices[roll("given", len(choices), 0)]

    def take(self, sex: str, year: int, family: str, near, roll) -> str:
        """A first name for someone with this last name. Never a blocked name."""
        given = self._choose([name for name in self.suiting(sex, year)
                              if not self._blocked(name, family)], family, near, roll)
        self._used[family, given] += 1
        return given

    def join(self, sex: str, year: int, family: str, near, roll) -> tuple[str, str]:
        """The name of someone who takes a partner's last name. They were named before they met, so
        if it would give them a blocked name they keep a last name of their own."""
        given = self._choose(self.suiting(sex, year), family, near, roll)
        if self._blocked(given, family):
            others = [name for name in self.lists["family"] if not self._blocked(given, name)]
            fewest = min(self._used[name, given] for name in others)
            others = [name for name in others if self._used[name, given] == fewest]
            family = others[roll("family", len(others), 0)]
        self._used[family, given] += 1
        return given, family


if __name__ == "__main__":
    try:
        kept = read()
    except (NamesError, OSError, ValueError) as problem:
        raise SystemExit(f"The name lists cannot be used: {problem}")
    print("The name lists are good:",
          ", ".join(f"{size} {_KEYS[key]}" for key, size in kept["counts"].items()) + ",",
          len(kept["blocked"]), "blocked full names and",
          len(lines(FOLDER / "blocked-last-names.txt")), "blocked last names.")
