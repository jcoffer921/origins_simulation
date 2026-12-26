"""The M1 test region: one region, three settlements, 2,000 people.

A PROTOTYPE fixture. It sets no global population, limit or player spawn point. Every
value comes from keyed draws, so a seed and preset version always give the same world.
"""
import json
import pathlib

from origin.config import Config, default_config
from origin.engine import calendar, population, processes
from origin.engine.occupations import SECTORS
from origin.engine.rng import draw, draw_int
from origin.store import people
from origin.store.db import SaveError, Store, create_save, discard, set_aside
from origin.store.events import record_event
from origin.store.policy import effective_config
from origin.world.working import Economy

PRESET, PRESET_VERSION = "three-settlements", 4
REGION = "Test Region"
SETTLEMENTS = (("Millbrook", 1100), ("Harbour", 600), ("Fernhollow", 300))
CAP = 2600
# What work is found where. Entry-level work is found everywhere.
_RURAL = ("Agriculture", "Education", "Business", "Transportation", "Hospitality", "Facilities")
_SUBURBAN = ("Skilled trades", "Education", "Public safety", "Business", "Transportation",
             "Hospitality", "Facilities")
SECTORS_FOUND = {"Millbrook": tuple(s for s in SECTORS if s != "Agriculture"),
                 "Harbour": _SUBURBAN, "Fernhollow": _RURAL}
_NAMES = pathlib.Path(__file__).with_name("names_v1.json")
_PSYCHOLOGY = 10
_NEEDS = 6
_SIBLING_GAP = 300 * 86_400  # between two births by one mother; a fixture value


def _names() -> dict:
    return json.loads(_NAMES.read_text(encoding="utf-8"))


class _Builder:
    def __init__(self, store: Store, config: Config):
        self.store, self.config = store, config
        self.names = _names()
        self.count = 0
        self.births: dict[int, int] = {}
        self.family: dict[int, str] = {}
        self.sex: dict[int, str] = {}
        self.children: dict[int, list[int]] = {}  # biological children's birth times
        self.first_shared: dict[tuple, int] = {}  # a couple's earliest child

    def roll(self, subject: int, purpose: str, upper: int, occurrence: int = 0) -> int:
        return draw_int(self.store.seed, subject, f"region:{purpose}", occurrence, upper)

    def chance(self, subject: int, purpose: str) -> float:
        return draw(self.store.seed, subject, f"region:{purpose}", 0)

    def born(self, subject: int, low: int, high: int) -> int:
        """A birth date giving an age from low to high at the start."""
        newest = calendar.add_years(0, -low)
        oldest = calendar.add_years(0, -(high + 1))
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
               sex: str | None = None) -> int:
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
        given = self.names[sex][self.roll(number, "given", len(self.names[sex]))]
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
        self.births[npc_id], self.family[npc_id], self.sex[npc_id] = birth, family, sex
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

    def surname(self, key: int) -> str:
        return self.names["family"][self.roll(key, "family", len(self.names["family"]))]

    def partners(self, one: int, two: int, before: int) -> None:
        """A partnership dated after both were adults and before `before`."""
        start = max(calendar.add_years(self.births[one], 18),
                    calendar.add_years(self.births[two], 18))
        span = max(1, (before - start) // 86_400)
        since = start + self.roll(one, "partnered", span) * 86_400
        people.add_family_edge(self.store, one, two, "partner", since)
        self.event("partnership", since, [(one, "partner"), (two, "partner")])

    def settlement(self, settlement: int, size: int) -> None:
        end = self.count + size
        grown: list[int] = []  # children of elders, not yet in a household of their own
        couples: list[tuple] = []  # elders, whose partnerships are dated once their children are
        number = 0
        while self.count < end:
            number += 1
            key = settlement * 100_000 + number
            household = people.add_household(self.store, settlement)
            room = end - self.count
            # The first fifth of households are elders, so later adults can be their children.
            if self.count < end - size + size // 5:
                self.elders(settlement, household, key, room, grown, couples)
            else:
                self.younger(settlement, household, key, room, grown)
        for couple in couples:
            self.partners(*couple, self.first_shared.get(couple, 0))

    def elders(self, settlement: int, household: int, key: int, room: int, grown,
               couples) -> None:
        family = self.surname(key)
        adults = [self.person(settlement, household,
                              self.born(self.count + 1, 55, 88), family)]
        if room > 1 and self.chance(key, "pair") < 0.6:
            born = self.born(self.count + 1, 55, 88)
            adults.append(self.person(settlement, household, born, family,
                                      self.partner_sex(adults[0])))
            couples.append(tuple(adults))
        for _ in range(self.roll(key, "grown", 3)):
            grown.append(adults[0] if len(adults) == 1 else tuple(adults))

    def younger(self, settlement: int, household: int, key: int, room: int, grown) -> None:
        family = self.surname(key)
        adults = []
        parents = grown.pop(0) if grown and self.chance(key, "from_elders") < 0.7 else None
        if parents is not None:
            parents = parents if isinstance(parents, tuple) else (parents,)
            latest = min(calendar.add_years(self.births[p], 45) for p in parents)
            earliest = max(calendar.add_years(self.births[p], 20) for p in parents)
            latest = min(latest, calendar.add_years(0, -19))
            born = None
            if earliest < latest:
                born = self.birth_date(key, "child_of", earliest, latest,
                                       self.lineage(parents)[0])
            if born is not None:
                family = self.family[parents[0]]
                child = self.person(settlement, household, born, family)
                self.born_into(child, born, parents)
                adults.append(child)
        if not adults:
            adults.append(self.person(settlement, household,
                                      self.born(self.count + 1, 19, 54), family))
        children = []
        if room > 1 and self.chance(key, "pair") < 0.65:
            born = self.born(self.count + 1, 19, 54)
            adults.append(self.person(settlement, household, born, family,
                                      self.partner_sex(adults[0])))
        wanted = min(room - len(adults), (0, 0, 1, 1, 2, 2, 3, 4)[self.roll(key, "children", 8)])
        # Each parent must have been 18 to 45 at a child's birth, and the child under 18 now.
        first = max(max(calendar.add_years(self.births[a], 19) for a in adults),
                    calendar.add_years(0, -17))
        last = min(min(calendar.add_years(self.births[a], 45) for a in adults), -86_400)
        adopted = None
        if wanted > 0 and first < last:
            for index in range(wanted):
                born = self.birth_date(key, "child", first, last, self.lineage(adults)[0], index)
                if born is None:
                    continue
                child = self.person(settlement, household, born, family)
                children.append((born, child))
                if self.chance(child, "adopted") < 0.03:
                    adopted = born + (0 - born) // 2
                    for parent in adults:
                        people.add_family_edge(self.store, parent, child, "adoptive", adopted)
                    self.event("birth", born, [(child, "born")])
                    self.event("adoption", adopted,
                               [(child, "adopted")] + [(a, "carer") for a in adults])
                else:
                    self.born_into(child, born, adults)
        if len(adults) == 2:
            self.partners(adults[0], adults[1], min([born for born, _ in children] or [0]))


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


def generate_region(store: Store, config: Config) -> None:
    if store.conn.execute("SELECT 1 FROM npc LIMIT 1").fetchone():
        raise SaveError("a region can only be generated into an empty world")
    with store.transaction():
        builder = _Builder(store, config)
        top = people.add_region(store, REGION)
        settlements = []
        for name, size in SETTLEMENTS:
            settlements.append((people.add_region(store, name, top), top, name, size,
                                SECTORS_FOUND[name]))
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
            economy = Economy(store, config, settlements)
            economy.settle(store.conn.execute(
                "SELECT id, birth_time, region_id FROM npc ORDER BY id").fetchall())
            economy.finish()
        store.conn.execute("UPDATE world_policy SET preset = ?, preset_version = ?",
                           (PRESET, PRESET_VERSION))


def create_world(path: pathlib.Path, *, seed: int, config: Config | None = None) -> None:
    """Built beside the destination, so a half-made world never carries its name."""
    path = pathlib.Path(path)
    if path.exists():
        raise SaveError(f"{path.name} already exists")
    partial = path.with_name(path.name + ".partial")
    discard(partial)
    try:
        store = create_save(partial, seed=seed, cap=CAP, scheduling="event",
                            config=config or default_config())
        try:
            generate_region(store, effective_config(store, config or default_config()))
        finally:
            store.close()  # the last close folds the log in, leaving one file
        set_aside(path)  # a log left by a deleted world must not reach this one
        partial.rename(path)
    finally:
        discard(partial)
