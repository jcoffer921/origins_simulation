"""How activity is spread over people, so speed is never bought with idle lives."""
import dataclasses
import statistics

from origin.config import Config
from origin.engine import calendar
from origin.engine.clock import DAY, YEAR
from origin.engine.processes import KINDS, PLACEHOLDER
from origin.store.db import Store

# Invented rates that make circumstances matter, for measuring and testing only.
VARIED_RATES = [[0, 0.5, 1.0], [16, 1.0, 1.0], [30, 1.5, 1.0], [60, 0.6, 1.5], [80, 0.25, 3.0]]
_LONG_YEARS = (1, 2, 5)


def varied(config: Config) -> Config:
    return dataclasses.replace(config, age_rates=VARIED_RATES)


def fixed(config: Config) -> Config:
    """Average rates for everyone and no work, as in worlds before M2B, so timings stay
    comparable."""
    return dataclasses.replace(config, age_rates=(), work={})


def per_person(store: Store, before: dict[tuple[int, str], int]) -> dict:
    """Firings a person since `before`, from the counters alone."""
    found = {}
    for kind in KINDS:
        numbers = sorted(occurrence - before.get((npc_id, kind), 1) for npc_id, occurrence in
                         store.conn.execute("SELECT npc_id, occurrence FROM process"
                                            " WHERE kind = ?", (kind,)))
        found |= {f"{kind}_per_person_min": numbers[0],
                  f"{kind}_per_person_median": statistics.median(numbers),
                  f"{kind}_per_person_max": numbers[-1],
                  f"{kind}_nobody_yet": sum(number == 0 for number in numbers)}
    return found


def counters(store: Store) -> dict[tuple[int, str], int]:
    return {(npc_id, kind): occurrence for npc_id, kind, occurrence in store.conn.execute(
        "SELECT npc_id, kind, occurrence FROM process")}


def waits(firings: list[tuple[int, int]], people: dict[int, int],
          end: int) -> list[tuple[int, int]]:
    """(person, seconds) between firings given in date order, from `people`'s start dates.
    A wait still running at the end counts for as long as it has lasted, after all others."""
    last, found = dict(people), []
    for npc_id, when in firings:
        found.append((npc_id, when - last[npc_id]))
        last[npc_id] = when
    return found + [(npc_id, end - since) for npc_id, since in last.items()]


def _band(birth_time: int, when: int) -> int:
    age = calendar.age(birth_time, when)
    return max(row[0] for row in VARIED_RATES if row[0] <= age)


def by_age(store: Store, start: int) -> dict:
    """From the diagnostic log: firings and waits by the age at which each wait ended."""
    born = dict(store.conn.execute("SELECT id, birth_time FROM npc WHERE death_time IS NULL"))
    end, report = store.sim_time, {}
    for kind in KINDS:
        firings = store.conn.execute(
            "SELECT p.npc_id, e.sim_time FROM event e JOIN event_participant p"
            " ON p.event_id = e.id WHERE e.kind = ? AND e.sim_time > ? ORDER BY e.sim_time, e.id",
            (PLACEHOLDER + kind, start)).fetchall()
        fired: dict[int, int] = {}
        lasting: dict[int, list[int]] = {}
        for number, (npc_id, lasted) in enumerate(waits(firings, dict.fromkeys(born, start), end)):
            finished = number < len(firings)
            band = _band(born[npc_id], firings[number][1] if finished else end)
            fired[band] = fired.get(band, 0) + finished
            lasting.setdefault(band, []).append(lasted)
        report[kind] = {
            f"from age {band}": {
                "firings": fired[band],
                "median_wait_days": round(statistics.median(found) / DAY),
                "longest_wait_years": round(max(found) / YEAR, 1),
                **{f"waits_over_{years}y": sum(wait > years * YEAR for wait in found)
                   for years in _LONG_YEARS}}
            for band, found in sorted(lasting.items())}
    return report
