"""Benchmark population. PROTOTYPE workload shape, not Stage 1 world generation."""
import bisect
import dataclasses
import hashlib
import math
from collections.abc import Callable

from origin.config import default_config
from origin.engine import processes
from origin.engine.clock import YEAR
from origin.engine.occupations import SECTORS
from origin.engine.population import counts, move
from origin.engine.scheduler import ROUTINE
from origin.store import known
from origin.store.db import Store
from origin.store.policy import effective_config
from origin.world import places
from origin.world.working import Economy

REGIONS = 20
CHUNK = 10_000
PEOPLE_EACH = 2_000  # for how many one set of the three towns' places is there
RELATIONSHIPS = 5
KNOWLEDGE = 10
EVENTS = 10
_TABLES = ("npc", "trait", "psychology", "needs", "family_edge", "relationship", "knowledge",
           "event", "event_participant", "queue", "household")


@dataclasses.dataclass(frozen=True)
class Summary:
    living: int
    dead: int
    rows: dict[str, int]


def _values(seed: int, subject: int, purpose: str, count: int) -> list[float]:
    """Many cheap values in [0, 1] from one keyed hash."""
    digest = hashlib.shake_128(f"{seed}:{subject}:{purpose}".encode()).digest(count)
    return [byte / 255 for byte in digest]


def _whole(seed: int, subject: int, purpose: str, upper: int) -> int:
    digest = hashlib.blake2b(f"{seed}:{subject}:{purpose}".encode(), digest_size=8).digest()
    return int.from_bytes(digest, "big") % upper


def _next_id(store: Store, table: str) -> int:
    return store.conn.execute(f"SELECT COALESCE(MAX(id), 0) + 1 FROM {table}").fetchone()[0]


def generate(store: Store, *, living: int, dead: int = 0,
             review_interval: int | None = None, work: bool = False,
             progress: Callable[[int], None] | None = None) -> Summary:
    """`work` gives the living the same schools, jobs and searches as a real world."""
    if living > counts(store).free:
        raise ValueError("the living population would exceed the cap")
    seed, total = store.seed, living + dead
    timed = store.scheduling == "event"  # then everyone living gets their own timers
    rules = effective_config(store, default_config())
    interval = review_interval or default_config().review_interval_seconds["background"]
    conn = store.conn
    with store.transaction():
        regions = [conn.execute("INSERT INTO region (name) VALUES (?)",
                                (f"Region {number + 1}",)).lastrowid for number in range(REGIONS)]
        economy = Economy(store, rules, [
            (region, region, f"Region {number}", living // REGIONS, SECTORS)
            for number, region in enumerate(regions, 1)], [
            (region, spot) for region in regions for _ in range(math.ceil(living / REGIONS / PEOPLE_EACH))
            for spots in places.read().towns.values() for spot in spots]
            if "places" in rules.work else None) if work else None
    first = _next_id(store, "npc")
    event_id = _next_id(store, "event")
    household_id = _next_id(store, "household")
    known_id = _next_id(store, "known")

    # Everyone oldest first, so parents always exist before their children and the
    # per-region parent pools stay sorted. Birth ranges of the dead and living overlap.
    people = [(-170 * YEAR + _whole(seed, i, "birth", 110 * YEAR), False) for i in range(dead)]
    people += [(-90 * YEAR + _whole(seed, i + dead, "birth", 90 * YEAR - 1), True)
               for i in range(living)]
    people.sort()
    pool_times: list[list[int]] = [[] for _ in regions]
    pool_ids: list[list[int]] = [[] for _ in regions]
    room = [0] * REGIONS
    home = [0] * REGIONS

    for chunk_start in range(0, total, CHUNK):
        rows: dict[str, list] = {table: [] for table in _TABLES}
        chunk_end = min(total, chunk_start + CHUNK)
        for index in range(chunk_start, chunk_end):
            npc_id, (birth, alive) = first + index, people[index]
            v = _values(seed, npc_id, "profile", 160)
            spot = _whole(seed, npc_id, "region", REGIONS)
            if not room[spot]:
                room[spot] = 1 + _whole(seed, npc_id, "household", 5)
                home[spot] = household_id
                rows["household"].append((household_id, regions[spot]))
                household_id += 1
            room[spot] -= 1
            death = None if alive else max(
                birth + 1, min(birth + 60 * YEAR + _whole(seed, npc_id, "death", 35 * YEAR), -1))
            rows["npc"].append((npc_id, birth, death, "f" if v[0] < 0.5 else "m",
                                regions[spot], home[spot]))
            trait = _whole(seed, npc_id, "trait", 72)
            rows["trait"] += [(npc_id, slot, 1 + (trait + slot * 23) % 72) for slot in (1, 2, 3)]
            rows["psychology"].append((npc_id, *v[1:11]))
            rows["needs"].append((npc_id, *v[11:17], 0))

            times, ids = pool_times[spot], pool_ids[spot]
            low = bisect.bisect_left(times, birth - 45 * YEAR)
            high = bisect.bisect_right(times, birth - 18 * YEAR)
            if high - low >= 2 and v[17] < 0.8:
                one = _whole(seed, npc_id, "parent_a", high - low)
                two = (one + 1 + _whole(seed, npc_id, "parent_b", high - low - 1)) % (high - low)
                for parent in (ids[low + one], ids[low + two]):
                    rows["family_edge"].append((parent, npc_id, "biological", birth))
            times.append(birth)
            ids.append(npc_id)

            targets = {first + (index + 1 + k * 7) % total for k in range(RELATIONSHIPS)}
            for number, target in enumerate(sorted(targets - {npc_id})):
                rows["relationship"].append((npc_id, target, *v[20 + number * 5:25 + number * 5]))
            for number in range(KNOWLEDGE):
                subject = first + (index + 1 + number * 3) % total
                rows["knowledge"].append(
                    (known_id, npc_id, subject, "occupation", "unknown", "observed",
                     v[50 + number], 0))
                known_id += 1
            end = 0 if alive else death
            for number in range(EVENTS):
                when = birth + int(v[70 + number] * (end - birth))
                rows["event"].append((event_id, when, "milestone", "{}"))
                rows["event_participant"].append((event_id, npc_id, "subject"))
                event_id += 1
            if alive and not timed:
                due = 1 + _whole(seed, npc_id, "first_review", interval)
                rows["queue"].append((due, ROUTINE, npc_id, "routine"))

        with store.transaction():
            for table, columns in (
                    ("household", "id, region_id"),
                    ("npc", "id, birth_time, death_time, sex, region_id, household_id"),
                    ("trait", "npc_id, slot, trait_id"),
                    ("psychology", None), ("needs", None),
                    ("family_edge", "from_id, to_id, kind, since"),
                    ("relationship", "from_id, to_id, affection, trust, respect, resentment,"
                                     " familiarity"),
                    ("event", "id, sim_time, kind, payload"),
                    ("event_participant", "event_id, npc_id, role"),
                    ("queue", "due_time, priority, subject_id, kind")):
                if not rows[table]:
                    continue
                marks = ", ".join("?" * len(rows[table][0]))
                target = f"{table} ({columns})" if columns else table
                conn.executemany(f"INSERT INTO {target} VALUES ({marks})", rows[table])
            known.record_many(store, rows["knowledge"])
            move(store, living=sum(alive for _, alive in people[chunk_start:chunk_end]))
            if timed:
                for index in range(chunk_start, chunk_end):
                    if people[index][1]:
                        processes.start(store, rules, first + index)
            if economy:
                economy.settle([(row[0], row[1], row[4]) for row in rows["npc"] if row[2] is None])
        if progress:
            progress(chunk_end)

    if economy:
        with store.transaction():
            economy.finish()
    summary = {table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
               for table in _TABLES}
    return Summary(living, dead, summary)
