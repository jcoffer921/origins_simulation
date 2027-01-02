"""The test region: one region, three settlements, 2,000 people.

Each settlement gets a list of ages first, spread as in a population with steady births. Its adults
form households, and then every child joins a family whose ages allow it.

A PROTOTYPE fixture. It sets no global population, limit or player spawn point. Every
value comes from keyed draws, so a seed and preset version always give the same world.
"""
import bisect
import dataclasses
import functools
import itertools
import json
import pathlib

from origin.config import Config, default_config
from origin.engine import calendar, friends, places as kinds_of, population, processes, social as between
from origin.engine.occupations import SECTORS
from origin.engine.rng import draw, draw_int
from origin.store import encounters, people
from origin.store.db import SaveError, Store, create_save, discard, set_aside
from origin.store.events import record_event
from origin.store.policy import effective_config
from origin.world import lines, names, places
from origin.world.working import Economy

PRESET, PRESET_VERSION = "three-settlements", 24
REGION = "Crestwood County"
SETTLEMENTS = (("Millbrook", 1100), ("Oakridge", 600), ("Fairmont", 300))
CAP = 2600
# What work is found where. Entry-level work is found everywhere.
_RURAL = ("Agriculture", "Education", "Business", "Transportation", "Hospitality", "Facilities")
_SUBURBAN = ("Skilled trades", "Education", "Public safety", "Business", "Transportation",
             "Hospitality", "Facilities")
SECTORS_FOUND = {"Millbrook": tuple(s for s in SECTORS if s != "Agriculture"),
                 "Oakridge": _SUBURBAN, "Fairmont": _RURAL}
# Preset 14, as before J1: Oakridge and Fairmont the other way round, and no saved hours of work. The
# first handwritten case needs exactly its people.
BEFORE_HOURS = 14
_BEFORE = (("Millbrook", "Millbrook", 1100), ("Fairmont", "Oakridge", 600), ("Oakridge", "Fairmont", 300))
_AGES = pathlib.Path(__file__).with_name("ages_v1.json")
_OLDEST = 88
_WITH_PARENTS = 22  # younger people live with the family they were born into
_ELDER = 55
_APART = 8  # the most whole years between partners
_PAIRED = {True: 0.6, False: 0.65}  # the share of households with two partners, elders and others
_CHILDREN = 5  # the most that live in one household
_PSYCHOLOGY = 10
_NEEDS = 6
_SIBLING_GAP = 300 * 86_400  # between two births by one mother; a fixture value


def _names() -> names.Names:
    return names.Names(names.read())


def spread(size: int) -> list[int]:
    """`size` whole ages, as close to the life table as whole people allow."""
    lived = json.loads(_AGES.read_text(encoding="utf-8"))["lived"][:_OLDEST + 1]
    total = list(itertools.accumulate(lived))
    return [bisect.bisect_left(total, (number + 0.5) / size * total[-1])
            for number in range(size)]


@dataclasses.dataclass
class _Home:
    household: int
    adults: tuple[int, ...]
    family: str
    births: list[int] = dataclasses.field(default_factory=list)  # of those who live here
    grown: int = 0  # children with a household of their own
    children: list[int] = dataclasses.field(default_factory=list)  # wherever they live


class _Builder:
    def __init__(self, store: Store, config: Config):
        self.store, self.config = store, config
        self.names = _names()
        self.count = 0
        self.births: dict[int, int] = {}
        self.given: dict[int, str] = {}
        self.sex: dict[int, str] = {}
        self.children: dict[int, list[int]] = {}  # biological children's birth times
        self.first_shared: dict[tuple, int] = {}  # a couple's earliest child

    def roll(self, subject: int, purpose: str, upper: int, occurrence: int = 0) -> int:
        return draw_int(self.store.seed, subject, f"region:{purpose}", occurrence, upper)

    def chance(self, subject: int, purpose: str) -> float:
        return draw(self.store.seed, subject, f"region:{purpose}", 0)

    def born(self, subject: int, age: int) -> int:
        """A birth date giving this age at the start."""
        newest = calendar.add_years(0, -age)
        oldest = calendar.add_years(0, -(age + 1))
        days = (newest - oldest) // 86_400
        return oldest + (1 + self.roll(subject, "birth", days)) * 86_400

    def event(self, kind: str, when: int, participants, payload: dict | None = None) -> None:
        record_event(self.store, sim_time=when, kind=kind, payload=payload or {},
                     participants=participants, origin="initialization")

    def partner_sex(self, first: int) -> str:
        """Same as the first partner's with the configured probability."""
        alike = self.chance(first, "same_sex") < self.config.p_same_sex_partnership
        return self.sex[first] if alike else {"f": "m", "m": "f"}[self.sex[first]]

    def person(self, settlement: int, household: int, birth: int, family: str,
               sex: str | None = None, near=(), joining: bool = False) -> int:
        """`near` are the closest relatives already made, who never share a first name. Someone
        `joining` takes the last name of a partner, unless that would make a blocked name."""
        number = self.count = self.count + 1
        sex = sex or ("f" if self.chance(number, "sex") < 0.5 else "m")
        traits: list[int] = []
        attempt = 0
        while len(traits) < 3:
            trait = 1 + self.roll(number, "trait", 72, attempt)
            attempt += 1
            if trait not in traits:
                traits.append(trait)
        npc_id = people.insert_person(self.store, birth_time=birth, sex=sex, region_id=settlement,
                                      household_id=household, traits=tuple(traits))
        asked = (sex, calendar.to_date(birth).year, family, {self.given[one] for one in near},
                 functools.partial(self.roll, number))
        given, family = self.names.join(*asked) if joining else (self.names.take(*asked), family)
        self.given[npc_id] = given
        self.store.conn.execute("INSERT INTO person_name VALUES (?, ?, ?, ?)",
                                (npc_id, birth, given, family))
        self.store.conn.execute(
            f"INSERT INTO psychology VALUES ({', '.join('?' * (_PSYCHOLOGY + 1))})",
            (npc_id, *[draw(self.store.seed, number, "region:mind", i)
                       for i in range(_PSYCHOLOGY)]))
        self.store.conn.execute(
            f"INSERT INTO needs VALUES ({', '.join('?' * (_NEEDS + 2))})",
            (npc_id, *[0.25 + 0.5 * draw(self.store.seed, number, "region:need", i)
                       for i in range(_NEEDS)], 0))
        self.births[npc_id], self.sex[npc_id] = birth, sex
        return npc_id

    def lineage(self, adults) -> tuple[list[int], list[int]]:
        """(biological, adoptive) parents. A biological pair is one woman and one man.

        TEMPORARY FIXTURE SHORTCUT, not canon: in a same-sex couple the first partner is
        the biological parent and the other adopts automatically. How such families come
        about is undecided, and no life system may copy this."""
        if len(adults) == 2 and self.sex[adults[0]] == self.sex[adults[1]]:
            return [adults[0]], [adults[1]]
        return list(adults), []

    def birth_date(self, key: int, purpose: str, earliest: int, latest: int, parents,
                   index: int = 0) -> int | None:
        """A date clear of these parents' other births, or None if the draws find none."""
        for attempt in range(20):
            born = earliest + self.roll(key, purpose, (latest - earliest) // 86_400,
                                        index * 100 + attempt) * 86_400
            if all(abs(born - other) >= _SIBLING_GAP
                   for parent in parents for other in self.children.get(parent, [])):
                return born
        return None

    def born_into(self, child: int, born: int, adults) -> None:
        """Family links and records for a child these adults have raised from birth."""
        biological, adoptive = self.lineage(adults)
        couple = tuple(adults)
        self.first_shared[couple] = min(born, self.first_shared.get(couple, born))
        for parent in biological:
            people.add_family_edge(self.store, parent, child, "biological", born)
            self.children.setdefault(parent, []).append(born)
        self.event("birth", born, [(child, "born")] + [(a, "parent") for a in biological])
        if adoptive:
            day_after = born + 86_400
            for parent in adoptive:
                people.add_family_edge(self.store, parent, child, "adoptive", day_after)
            self.event("adoption", day_after,
                       [(child, "adopted")] + [(a, "carer") for a in adoptive],
                       {"fixture_shortcut": "second_parent"})

    def partners(self, one: int, two: int, before: int) -> None:
        """A partnership dated after both were adults and before `before`."""
        start = max(calendar.add_years(self.births[one], 18),
                    calendar.add_years(self.births[two], 18))
        span = max(1, (before - start) // 86_400)
        since = start + self.roll(one, "partnered", span) * 86_400
        people.add_family_edge(self.store, one, two, "partner", since)
        self.event("partnership", since, [(one, "partner"), (two, "partner")])

    def shuffled(self, settlement: int, purpose: str, ages: list[int]) -> list[int]:
        return [age for _, _, age in sorted(
            (draw(self.store.seed, settlement, f"region:{purpose}", number), number, age)
            for number, age in enumerate(ages))]

    def settlement(self, settlement: int, size: int) -> None:
        ages = spread(size)
        number = itertools.count(1)
        homes: list[_Home] = []
        elders = self.shuffled(settlement, "elders", [a for a in ages if a >= _ELDER])
        while elders:
            homes.append(self.home(settlement, settlement * 100_000 + next(number), elders, ()))
        parents = tuple(homes)
        adults = self.shuffled(settlement, "adults",
                               [a for a in ages if _WITH_PARENTS <= a < _ELDER])
        while adults:
            homes.append(self.home(settlement, settlement * 100_000 + next(number), adults,
                                   parents))
        for age in self.shuffled(settlement, "children", [a for a in ages if a < _WITH_PARENTS]):
            self.child(settlement, settlement * 100_000 + next(number), age, homes)
        for home in homes:
            if len(home.adults) == 2:  # dated once their children are known
                self.partners(*home.adults, min(
                    [self.first_shared.get(home.adults, 0), *home.births]))

    def home(self, settlement: int, key: int, ages: list[int], parents) -> _Home:
        """One household of one or two adults, who take their ages from the end of `ages`."""
        household = people.add_household(self.store, settlement)
        first, second, adults, family = ages.pop(), None, [], None
        if self.chance(key, "pair") < _PAIRED[first >= _ELDER]:
            near = [place for place, age in enumerate(ages) if abs(first - age) <= _APART]
            if near:
                second = ages.pop(near[self.roll(key, "partner", len(near))])
        if parents and self.chance(key, "from_elders") < 0.7:
            found = self.family_for(key, first, parents, 20, 4)
            if found:
                home, born = found
                family = home.family
                adults.append(self.person(settlement, household, born, family,
                                          near=(*home.adults, *home.children)))
                home.children.append(adults[0])
                self.born_into(adults[0], born, home.adults)
                home.grown += 1
        if not adults:
            family = self.names.family(calendar.EPOCH.year - first,
                                       functools.partial(self.roll, key))
            adults.append(self.person(settlement, household, self.born(self.count + 1, first),
                                      family))
        if second is not None:
            adults.append(self.person(settlement, household, self.born(self.count + 1, second),
                                      family, self.partner_sex(adults[0]), adults, joining=True))
        return _Home(household, tuple(adults), family)

    def family_for(self, key: int, age: int, homes, youngest: int,
                   most: int) -> tuple[_Home, int] | None:
        """(a home where someone of this age could have been born, a birth date clear of the
        others there). Each parent was `youngest` to 45 then. Couples and small families are
        likelier."""
        earliest = calendar.add_years(0, -(age + 1)) + 86_400
        latest = min(calendar.add_years(0, -age), -86_400)
        fit = [home for home in homes if home.grown + len(home.births) < most and all(
            calendar.add_years(self.births[adult], youngest) <= earliest
            and latest <= calendar.add_years(self.births[adult], 45) for adult in home.adults)]
        fit.sort(key=lambda home: (draw(self.store.seed, key, "region:family", home.household)
                                   * (1 + len(home.births)) * (1 if len(home.adults) == 2 else 2.5),
                                   home.household))
        for home in fit:
            born = self.birth_date(key, "child", earliest, latest, self.lineage(home.adults)[0],
                                   home.household)
            if born is not None:
                return home, born
        return None

    def child(self, settlement: int, key: int, age: int, homes: list[_Home]) -> None:
        found = self.family_for(key, age, homes, 19, _CHILDREN)
        if found is None:
            raise RuntimeError(f"no family could have had a child of {age}")
        home, born = found
        child = self.person(settlement, home.household, born, home.family,
                            near=(*home.adults, *home.children))
        home.children.append(child)
        home.births.append(born)
        if self.chance(child, "adopted") < 0.03:
            adopted = born + (0 - born) // 2
            for parent in home.adults:
                people.add_family_edge(self.store, parent, child, "adoptive", adopted)
            self.event("birth", born, [(child, "born")])
            self.event("adoption", adopted,
                       [(child, "adopted")] + [(adult, "carer") for adult in home.adults])
        else:
            self.born_into(child, born, home.adults)


def close_births(conn) -> list[tuple[int, int, int]]:
    """(mother, child, next child) wherever one woman's births are implausibly close.

    Children of one birth event are a multiple birth. The spacing belongs to whoever was
    pregnant: the recorded gestating parent, or else the biological mother. So it does not
    apply to half-siblings through a father, or to adopted children and wards."""
    born_in, pregnant = {}, {}
    for event, npc_id, role in conn.execute(
            "SELECT p.event_id, p.npc_id, p.role FROM event_participant p"
            " JOIN event e ON e.id = p.event_id"
            " WHERE e.kind = 'birth' AND p.role IN ('born', 'gestating')"):
        if role == "born":
            born_in[npc_id] = event
        else:
            pregnant[event] = npc_id
    births: dict[int, list] = {}
    for parent, sex, child, born in conn.execute(
            "SELECT p.id, p.sex, c.id, c.birth_time FROM family_edge e JOIN npc p"
            " ON p.id = e.from_id JOIN npc c ON c.id = e.to_id WHERE e.kind = 'biological'"):
        carrier = pregnant.get(born_in.get(child))
        if parent == carrier or (carrier is None and sex == "f"):
            births.setdefault(parent, []).append((born, child))
    found = []
    for mother, children in sorted(births.items()):
        children.sort()
        for (earlier, one), (later, two) in zip(children, children[1:]):
            if later - earlier < _SIBLING_GAP and (
                    one not in born_in or born_in[one] != born_in.get(two)):
                found.append((mother, one, two))
    return found


def generate_region(store: Store, config: Config, preset: int = PRESET_VERSION) -> None:
    if store.conn.execute("SELECT 1 FROM npc LIMIT 1").fetchone():
        raise SaveError("a region can only be generated into an empty world")
    with store.transaction():
        builder = _Builder(store, config)
        top = people.add_region(store, REGION)
        settlements = []
        towns = _BEFORE if preset == BEFORE_HOURS else [(name, name, size) for name, size in SETTLEMENTS]
        for name, like, size in towns:
            settlements.append((people.add_region(store, name, top), top, name, size,
                                SECTORS_FOUND[like]))
            builder.settlement(settlements[-1][0], size)
        # Founders and newcomers have unknown parents; record when they were born.
        for npc_id, birth in store.conn.execute(
                "SELECT id, birth_time FROM npc n WHERE NOT EXISTS (SELECT 1 FROM"
                " event_participant p JOIN event e ON e.id = p.event_id WHERE p.npc_id = n.id"
                " AND p.role = 'born' AND e.kind = 'birth') ORDER BY id").fetchall():
            builder.event("birth", birth, [(npc_id, "born")])
        if close_births(store.conn):
            raise RuntimeError("the generator made births that are too close together")
        population.move(store, living=builder.count)
        for npc_id in builder.births:
            processes.start(store, config, npc_id)
        if config.work:
            towns = {name: region for region, _, name, *_ in settlements}
            economy = Economy(store, config, settlements, [
                (towns[town], spot) for town, spots in places.read().towns.items() for spot in spots]
                if "places" in config.work else None)  # none in the recipes from before J2a
            economy.settle(store.conn.execute(
                "SELECT id, birth_time, region_id FROM npc ORDER BY id").fetchall())
            economy.finish()
        store.conn.execute("UPDATE world_policy SET preset = ?, preset_version = ?",
                           (PRESET, preset))


def create_world(path: pathlib.Path, *, seed: int, config: Config | None = None,
                 social: bool = True, preset: int = PRESET_VERSION) -> None:
    """Built beside the destination, so a half-made world never carries its name. Without `social`
    its people never act towards each other, and all else is the same."""
    path, config = pathlib.Path(path), config or default_config()
    if preset not in (BEFORE_HOURS, PRESET_VERSION):
        raise SaveError(f"there is no preset {preset}")
    if preset == BEFORE_HOURS:
        demand = {name: value for name, value in config.work["demand"].items() if name != "never_close"}
        config = dataclasses.replace(config, work={
            name: value for name, value in config.work.items() if name not in ("schedules", "places")} | {"demand": demand},
            social={name: value for name, value in config.social.items() if name not in ("friends", "school_towns")})
    if path.exists():
        raise SaveError(f"{path.name} already exists")
    partial = path.with_name(path.name + ".partial")
    discard(partial)
    try:
        store = create_save(partial, seed=seed, cap=CAP, scheduling="event",
                            config=config)
        try:
            generate_region(store, effective_config(store, config), preset)
            if social:
                encounters.begin(store, lines.read())
                if rules := config.social.get("friends"):
                    friends.begin(store, rules, between.neighbors_of(store), kinds_of.read(store.conn))
        finally:
            store.close()  # the last close folds the log in, leaving one file
        set_aside(path)  # a log left by a deleted world must not reach this one
        partial.rename(path)
    finally:
        discard(partial)
