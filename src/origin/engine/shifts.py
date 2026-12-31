"""Hours of work, saved with each post, and the essential services they must cover (J1).

A post has a pattern and a turn in it, chosen once, when the post is made. Both name an entry of the
world's own saved settings (`work.schedules`), which never change, so a finished day cannot either.
A service belongs to a workplace: at which hours how many people of which occupation must be there.

The hours of posts are compared as whole numbers with one bit for each half hour of 84 days, in
which every cycle fits a whole number of times. Nothing here reads who holds a post.

Worlds made before J1 have no such settings and go on without. Rules:
docs/superpowers/specs/2026-12-31-finish-jobs.md
"""
import collections
import functools
import json
import typing

from origin.engine import places
from origin.engine.occupations import OCCUPATIONS

SPAN = 84  # days
_A_DAY = 48  # half hours
_ALL = (1 << SPAN * _A_DAY) - 1
CONTINUOUS, DAILY, ON_CALL = 1, 2, 3
OPENED, CUT = 1, 2  # staffing_choice.what
_WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


class Shift(typing.NamedTuple):
    pattern: str
    turn: int
    call: int | None = None  # which week of the cycle they are on call


def options(rules: dict, occupation: int, like: str) -> list[str]:
    """The patterns a post of this occupation may get. A name twice in the list is twice as common. `like`: the
    kind of place, or in a world made before J2a its size."""
    name = OCCUPATIONS[occupation].name
    if own := rules.get("by_kind", {}).get(like, {}).get(name):
        return own
    found = rules["occupations"].get(name, rules["occupations"]["other"])
    return found.get(like, found["main"]) if isinstance(found, dict) else found


def slot(rules: dict, name: str, turn: int, day: int):
    """[from, to] in quarter hours for a shift that begins that day, or None. Day 0 is a Thursday, so
    turn 0 of a week begins on a Monday."""
    cycle = rules["patterns"][name]["cycle"]
    return cycle[(day + 3 - turn) % len(cycle)]


def _turns(rules: dict, name: str) -> list[int]:
    return rules["patterns"][name].get("turns", [0])


@functools.lru_cache(maxsize=1024)
def _mask(cycle: tuple, turn: int) -> int:
    found = 0
    for day in range(SPAN):
        if one := cycle[(day - turn) % len(cycle)]:
            found |= ((1 << (one[1] - one[0]) // 2) - 1) << day * _A_DAY + one[0] // 2
    return found & _ALL | found >> SPAN * _A_DAY  # a night that ends after the last day


def _key(cycle) -> tuple:
    return tuple(one and tuple(one) for one in cycle)


def mask(rules: dict, name: str, turn: int) -> int:
    """Flexible hours are known only once the day is over, so they never count as cover."""
    one = rules["patterns"][name]
    return 0 if one["schedule"] == "Flexible" else _mask(_key(one["cycle"]), turn)


def window(service: dict) -> tuple:
    """The week of a service, Monday first."""
    if service["level"] == CONTINUOUS:
        return ((0, 96),) * 7
    first = service.get("from", 0)
    return tuple(tuple(service["hours"]) if first <= day < first + service.get("days", 7) else None for day in range(7))


def seats(service: dict, occupation: int) -> int:
    return service["crew"].get(OCCUPATIONS[occupation].name, [0])[0]


def _add(layers: list[int], bits: int) -> None:
    """layers[k]: where more than k people are."""
    for number, layer in enumerate(layers):
        layers[number], bits = layer | bits, layer & bits
        if not bits:
            return
    layers.append(bits)


def _layers(masks) -> list[int]:
    found: list[int] = []
    for one in masks:
        _add(found, one)
    return found


def call_weeks(rules: dict, service: dict) -> int:
    """On call one week in so many. A service may have its own number."""
    return service.get("call_weeks", rules["call_weeks"])


def _called(rules: dict, occupation: int, kinds) -> tuple[int, int]:
    """(quarter hours in a week for which somebody of this occupation is on call here, one week in how
    many)"""
    found = [service for service in (rules["services"][kind] for kind in kinds)
             if service["level"] == ON_CALL and seats(service, occupation)]
    return (sum(one[1] - one[0] for service in found for one in window(service) if one),
            call_weeks(rules, found[0]) if found else 0)


def _covered(rules: dict, occupation: int, kinds, masks) -> list[int]:
    """Half hours covered of each service, in their order. The first gets whoever is there first."""
    there, found = _layers(masks), []
    for kind in kinds:
        service, covered = rules["services"][kind], 0
        for _ in range(seats(service, occupation) if service["level"] != ON_CALL else 0):
            if not there:
                break
            got = _mask(window(service), 0) & there[0]
            covered += got.bit_count()
            there = [layer & ~got | above & got for layer, above in zip(there, [*there[1:], 0])]
        found.append(covered)
    return found


def _masks(rules: dict, crew) -> list[int]:
    return [mask(rules, one.pattern, one.turn) for one in crew]


def _weekly(half_hours: int) -> float:
    return half_hours * 7 / (2 * SPAN)


def _worth(rules: dict, half_hours: list[int]) -> tuple:
    """To compare: the hours of the first service count before any of the next. A world made before
    that was decided weighs all services alike, and its settings do not say `in_rank`."""
    return tuple(half_hours) if rules.get("in_rank") else (sum(half_hours),)


def missing_each(rules: dict, occupation: int, kinds, crew: list[Shift]) -> list[float]:
    """Hours a week that these posts leave open in each service, were all of them held."""
    needed = [_mask(window(service), 0).bit_count() * seats(service, occupation)
              if service["level"] != ON_CALL else 0 for service in (rules["services"][kind] for kind in kinds)]
    return [_weekly(need - have) for need, have in zip(
        needed, _covered(rules, occupation, kinds, _masks(rules, crew)))]


def missing(rules: dict, occupation: int, kinds, crew: list[Shift]) -> float:
    return sum(missing_each(rules, occupation, kinds, crew))


def losses(rules: dict, occupation: int, kinds, crew: list[Shift]) -> list[tuple[float, ...]]:
    """For each post, the covered hours a week that would go with it: of each service in their order,
    then of being on call. Tuples compare as they should: the first service counts first."""
    masks, called, cycle = _masks(rules, crew), *_called(rules, occupation, kinds)
    whole = _covered(rules, occupation, kinds, masks)
    weeks = collections.Counter(one.call for one in crew)
    found = []
    for number, one in enumerate(crew):
        left = _covered(rules, occupation, kinds, masks[:number] + masks[number + 1:]) if any(whole) else whole
        lost = [_weekly(hours) for hours in _worth(rules, [a - b for a, b in zip(whole, left)])]
        if called:
            alone = one.call is not None and weeks[one.call] == 1
            lost.append(called / 4 / cycle if alone else 0.0)
        found.append(tuple(lost) if rules.get("in_rank") else (sum(lost),))
    return found


def choose(rules: dict, occupation: int, like: str, kinds, crew: list[Shift]) -> tuple[Shift, float]:
    """(the hours of a new post, the hours a week it covers that nobody did). What is not covered
    comes first, in the order of the services. Then the pattern and the turn that the fewest posts
    have, in the order of the settings."""
    names, masks = options(rules, occupation, like), _masks(rules, crew)
    needed = any(seats(rules["services"][kind], occupation) and rules["services"][kind]["level"] != ON_CALL
                 for kind in kinds)
    before = _covered(rules, occupation, kinds, masks)
    patterns = collections.Counter(one.pattern for one in crew)
    turns = collections.Counter((one.pattern, one.turn) for one in crew)
    best = None
    for order, name in enumerate(dict.fromkeys(names)):
        for turn in _turns(rules, name):
            gain = [after - had for after, had in zip(_covered(
                rules, occupation, kinds, [*masks, mask(rules, name, turn)]), before)] if needed else []
            key = (tuple(-one for one in _worth(rules, gain)), patterns[name] / names.count(name),
                   turns[name, turn], order, turn)
            if best is None or key < best[0]:
                best = key, name, turn, sum(gain)
    _, name, turn, gain = best
    call, (called, cycle) = None, _called(rules, occupation, kinds)
    if called:
        weeks = collections.Counter(one.call for one in crew)
        call = min(range(cycle), key=lambda week: (weeks[week], week))
    return Shift(name, turn, call), _weekly(gain)


# What is saved

def read_rules(conn) -> dict | None:
    """The world's own, or None for a world without saved hours."""
    row = conn.execute("SELECT settings FROM world_policy").fetchone()
    return row and json.loads(row[0]).get("work", {}).get("schedules")


def crew_of(conn, place: int, occupation: int) -> dict[int, Shift]:
    """The posts that are to stay: post -> its hours."""
    return {row[0]: Shift(*row[1:]) for row in conn.execute(
        "SELECT p.id, s.pattern, s.turn, s.call_week FROM post p JOIN post_shift s ON s.post_id = p.id"
        " WHERE p.workplace_id = ? AND p.occupation = ? AND p.cut_at IS NULL ORDER BY p.id",
        (place, occupation))}


def services_of(conn, place: int) -> list[str]:
    """In the order in which they get the people who are there."""
    return [row[0] for row in conn.execute(
        "SELECT kind FROM service WHERE workplace_id = ? ORDER BY rank", (place,))]


def size_of(conn, place: int) -> str:
    """"main" in the largest town within reach, else "small"."""
    return conn.execute("SELECT size FROM workplace_size WHERE workplace_id = ?", (place,)).fetchone()[0]


def like_of(conn, rules: dict, place: int) -> str:
    """What decides the patterns of its posts: the kind of place, or before J2a its size."""
    return "by_kind" in rules and places.kind_of(conn, place) or size_of(conn, place)


def give(conn, rules: dict, place: int, occupation: int, post: int, now: int) -> None:
    """Hours for a post that has just been made."""
    found, gain = choose(rules, occupation, like_of(conn, rules, place), services_of(conn, place),
                         list(crew_of(conn, place, occupation).values()))
    conn.execute("INSERT INTO post_shift VALUES (?, ?, ?, ?, ?)", (post, now, *found))
    conn.execute("INSERT INTO staffing_choice VALUES (?, ?, ?, ?)", (post, now, OPENED, round(gain, 2)))


def _best_staffed(conn, service: dict, places: list[int]) -> int:
    """The workplace with the most posts for this service. The lowest number settles a tie."""
    wanted = [o.id for o in OCCUPATIONS.values() if o.name in service["crew"]]
    marks = ", ".join("?" * len(wanted))
    return min(places, key=lambda place: (-conn.execute(
        f"SELECT COUNT(*) FROM post WHERE workplace_id = ? AND cut_at IS NULL AND occupation IN ({marks})",
        (place, *wanted)).fetchone()[0], place))


def assign(conn, rules: dict) -> None:
    """For a new world whose posts are made: which services each workplace has."""
    people = dict(conn.execute("SELECT region_id, COUNT(*) FROM npc WHERE death_time IS NULL GROUP BY 1"))
    workplaces = conn.execute("SELECT w.id, w.sector, w.region_id, COALESCE(r.parent_id, r.id) FROM workplace w"
                          " JOIN region r ON r.id = w.region_id ORDER BY w.id").fetchall()
    largest: dict[int, int] = {}
    for _, _, town, reach in workplaces:
        if reach not in largest or people.get(town, 0) > people.get(largest[reach], 0):
            largest[reach] = town
    sizes = {place: "main" if largest[reach] == town else "small" for place, _, town, reach in workplaces}
    found, what = {}, places.read_kinds(conn) if "by_kind" in rules else {}
    for kind, service in sorted(rules["services"].items(), key=lambda one: one[1]["rank"]):
        fit: dict[int, list[int]] = {}
        for place, sector, _, reach in workplaces:
            if "kinds" in service:
                if what.get(place) in service["kinds"]:
                    fit.setdefault(place, []).append(place)
            elif service["sector"] == sector and service.get("where", sizes[place]) == sizes[place]:
                fit.setdefault(reach, []).append(place)
        for those in fit.values():
            for place in [_best_staffed(conn, service, those)] if service.get("once") else those:
                found.setdefault(place, []).append(kind)
    conn.executemany("INSERT INTO workplace_size VALUES (?, ?)", sizes.items())
    conn.executemany("INSERT INTO service VALUES (?, ?, ?, 0)", [
        (place, rules["services"][kind]["rank"], kind) for place, kinds in found.items() for kind in kinds])


def short_of(conn, rules: dict) -> list[tuple[int, int, int]]:
    """For a new world: (workplace, occupation, how many posts it lacks of those it is to start with)."""
    found = []
    for place, kind in conn.execute("SELECT workplace_id, kind FROM service ORDER BY 1, rank").fetchall():
        service = rules["services"][kind]
        for occupation in [o.id for o in OCCUPATIONS.values() if seats(service, o.id)]:
            have, = conn.execute("SELECT COUNT(*) FROM post WHERE workplace_id = ? AND occupation = ?",
                                 (place, occupation)).fetchone()
            if (lacking := service.get("starting_posts", 0) - have) > 0:
                found.append((place, occupation, lacking))
    return found


def begin(conn, rules: dict) -> None:
    """For a new world: hours for every post."""
    if not conn.execute("SELECT 1 FROM workplace_size LIMIT 1").fetchone():
        assign(conn, rules)
    likes = dict(conn.execute("SELECT workplace_id, size FROM workplace_size"))
    likes |= places.read_kinds(conn) if "by_kind" in rules else {}
    found: dict[int, list[str]] = {}
    for place, kind in conn.execute("SELECT workplace_id, kind FROM service ORDER BY workplace_id, rank"):
        found.setdefault(place, []).append(kind)
    crews: dict[tuple, list[Shift]] = {}
    rows = []
    for post, place, occupation in conn.execute(
            "SELECT id, workplace_id, occupation FROM post ORDER BY id").fetchall():
        crew = crews.setdefault((place, occupation), [])
        crew.append(choose(rules, occupation, likes[place], found.get(place, ()), crew)[0])
        rows.append((post, 0, *crew[-1]))
    conn.executemany("INSERT INTO post_shift VALUES (?, ?, ?, ?, ?)", rows)


def pass_on(conn, rules: dict, place: int, others: list[int], now: int) -> None:
    """A workplace is gone. What it alone did for the county goes to whichever of the others
    has the most people for it."""
    for rank, kind in conn.execute("SELECT rank, kind FROM service WHERE workplace_id = ?"
                                   " ORDER BY rank", (place,)).fetchall():
        if rules["services"][kind].get("once"):
            to = _best_staffed(conn, rules["services"][kind], others)
            conn.execute("INSERT OR IGNORE INTO service VALUES (?, ?, ?, ?)", (to, rank, kind, now))
            conn.execute("UPDATE workplace_size SET size = 'main' WHERE workplace_id = ?"
                         " AND 'main' = (SELECT size FROM workplace_size WHERE workplace_id = ?)",
                         (to, place))


def replace(conn, place: int, new: int, now: int) -> None:
    """A new workplace opens where the old one was, and does what it did."""
    conn.execute("INSERT INTO workplace_size SELECT ?, size FROM workplace_size WHERE workplace_id = ?",
                 (new, place))
    conn.execute("INSERT INTO service SELECT ?, rank, kind, ? FROM service WHERE workplace_id = ?",
                 (new, now, place))


# In words, for a public notice

def _clock(quarter: int) -> str:
    hour, minute = divmod(quarter % 96 * 15, 60)
    return f"{(hour - 1) % 12 + 1}{f':{minute:02}' if minute else ''} {'AM' if hour < 12 else 'PM'}"


def _span(one) -> str:
    return f"{_clock(one[0])} to {_clock(one[1])}{' the next day' if one[1] > 96 else ''}"


def _on_call(rules: dict, occupation: int) -> str:
    cycle = next(call_weeks(rules, one) for one in sorted(rules["services"].values(), key=lambda s: s["rank"])
                 if one["level"] == ON_CALL and seats(one, occupation))
    return {1: "every week", 2: "every other week"}.get(
        cycle, f"one week in {({3: 'three', 4: 'four', 5: 'five', 6: 'six'}).get(cycle, cycle)}")


def words(rules: dict, occupation: int, name: str, turn: int, call: int | None) -> str:
    pattern = rules["patterns"][name]
    cycle = pattern["cycle"]
    times = [one for one in cycle if one]
    if pattern.get("school"):
        text = f"{_span(times[0])}, school days"
    elif "words" in pattern:
        text = pattern["words"].format(*map(_span, times))
    else:
        first, last = _WEEKDAYS[turn % 7], _WEEKDAYS[(turn + len(times) - 1) % 7]
        text = f"{_span(times[0])}, {first} to {last}"
    return text + (f", and on call {_on_call(rules, occupation)}" if call is not None else "")
