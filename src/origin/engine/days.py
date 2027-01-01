"""Where everybody was through a finished day, worked out when asked and never saved.

A day has 96 quarter hours. The answer follows from the seed, the person, the date and what the save
holds for that date, so it is the same whenever and however it is asked. It is settled in layers, and
none reads a later one:

1. work and school, from the save alone;
2. the small moments others could see, all of a day together. Those that share a person, or follow from
   each other, keep the order they were saved in;
3. errands (a shop, a meal, the library), each from the person's own draws, in the time left.

DRAFT: version 1 may change until the owner accepts step 2 of the plan, and its numbers are PROTOTYPE
values. No page of the player may read this. Rules:
docs/superpowers/specs/2026-12-30-daily-places-and-times.md
"""
import bisect
import dataclasses
import functools
import json
import sqlite3
import typing

from origin.config import CONFIG_PATH
from origin.engine import calendar, places, shifts
from origin.engine.clock import DAY
from origin.engine.occupations import OCCUPATIONS
from origin.engine.rng import draw_many
from origin.store import encounters

QUARTER = DAY // 96
HOME, WORK, SCHOOL, STUDY = "home", "work", "school", "study"
SHOP, MEAL, LIBRARY, MOMENT, WAY = "shop", "meal", "library", "moment", "way"
AWAY = ("away",)  # further study, somewhere outside the region
# A small moment takes half an hour, begins from 7:00 on and is over by 22:00. Grown people may meet
# until 23:30 if one of them would otherwise have to leave a shift.
LONG, EARLIEST, LATEST, LATE, LAST = 2, 28, 86, 92, 94


class NotYet(Exception):
    """This day is not over yet."""


class NotRecorded(Exception):
    """Before 2026."""


class Stay(typing.NamedTuple):
    start: int  # quarter hours since midnight
    end: int
    doing: str
    place: int | None = None  # a workplace


@dataclasses.dataclass(frozen=True)
class Settled:
    """A small moment with its time of day."""
    number: int
    start: int
    place: int
    people: tuple[int, ...]
    out: tuple[int, ...]  # who had to step out of work or school
    off: tuple[int, ...]  # who works there, but was off that day
    closed: bool  # inside a place that nobody had opened that day

    @property
    def end(self) -> int:
        return self.start + LONG


class _Job(typing.NamedTuple):
    npc: int
    started: int
    ended: int | None
    place: int
    post: int
    occupation: int


@functools.cache
def _versions() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))["days"]


def values(version: int = 1) -> dict:
    return _versions()[str(version)]


# Hours of work. In the kinds with shifts, the shift and the two days off belong to the post: to its rank
# among those of its kind in that workplace. Posts are never deleted, so a colleague who leaves changes
# nobody else's hours, and the staff are spread over the day and the week.
# All this is for worlds made before J1. Later ones save the hours of each post (shifts.py).

_KINDS = {"Teacher": "school", "School administrator": "school", "Vocational instructor": "school",
          "Librarian": "school", "Retail worker": "shop", "Nurse": "clock", "Paramedic": "clock",
          "Police officer": "clock", "Firefighter": "clock", "Farmer": "farm",
          "Livestock specialist": "farm", "Electrician": "early", "Plumber": "early",
          "Carpenter": "early", "Mechanic": "early", "Construction worker": "early",
          "Truck driver": "early", "Transit operator": "early", "Warehouse worker": "early",
          "Cleaner": "early"}
KIND = {number: "kitchen" if one.sector == "Hospitality" else _KINDS.get(one.name, "office")
        for number, one in OCCUPATIONS.items()}
SHIFTS = ("shop", "kitchen", "clock", "farm")


def is_school_day(day: int) -> bool:
    date = calendar.to_date(day * DAY)
    year = date.year if date.month >= 9 else date.year - 1
    return date.weekday() < 5 and calendar.first_day(year) <= day <= calendar.last_day(year + 1)


def saved_hours(conn: sqlite3.Connection) -> dict[tuple[int, int], tuple[int, int]]:
    """(who, day) -> (workplace, when it began) for all staff on duty in the hour of a theft."""
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'theft_there'").fetchone():
        return {}
    return {(npc_id, day): (place, hour) for npc_id, day, place, hour in conn.execute(
        "SELECT o.npc_id, t.day, t.workplace_id, t.hour FROM theft_there o JOIN theft t ON t.id = o.theft_id WHERE o.role = 0")}  # staff (theft.ROLES)


class Days:
    """Reads one save. Keeps what it has worked out, so use a new one after the world moved on."""

    def __init__(self, conn: sqlite3.Connection, rules: dict | None = None):
        self.conn = conn
        self.seed, self.now = conn.execute("SELECT seed, sim_time FROM world").fetchone()
        self.version = json.loads(conn.execute(
            "SELECT settings FROM world_policy").fetchone()[0]).get("days_version", 1)
        self.rules = rules or values(self.version)
        self.people = {row[0]: row[1:] for row in conn.execute(
            "SELECT id, birth_time, death_time, region_id, household_id FROM npc")}
        self.places = {row[0]: row[1:] for row in conn.execute(
            "SELECT id, region_id, sector, closing_at FROM workplace ORDER BY id")}
        self.opened = dict(conn.execute("SELECT json_extract(payload, '$.workplace'), sim_time FROM event"
                                        " WHERE kind = 'workplace_opened'"))
        self.kinds = places.read(conn)  # None before J2a: then the sector says what a place is
        town = conn.execute("SELECT id FROM region WHERE name = ?", (self.rules["library"]["town"],)).fetchone()
        self.library_town = town and town[0]
        # The library is a workplace of its own since J2a, and open only while a librarian is there.
        self.library_place = next((place for place in (self.kinds.kinds if self.kinds else ())
                                   if self.kinds.kinds[place] == LIBRARY and self.places[place][0] == self.library_town), None)
        self.jobs: dict[int, list[_Job]] = {}
        self.staff: dict[int, list[_Job]] = {}
        for row in conn.execute("SELECT npc_id, started, ended, workplace_id, post_id, occupation FROM job"
                                " WHERE ended IS NULL OR ended > ? ORDER BY npc_id, started", (-14 * DAY,)):
            job = _Job(*row)
            self.jobs.setdefault(job.npc, []).append(job)
            self.staff.setdefault(job.place, []).append(job)
        self.ranks, seen = {}, {}  # post -> how many of its kind that workplace had before it
        for post, *kind in conn.execute("SELECT id, workplace_id, occupation FROM post ORDER BY id"):
            kind = kind[0], KIND[kind[1]]
            self.ranks[post] = seen.get(kind, 0)
            seen[kind] = self.ranks[post] + 1
        self.learning: dict[int, list[tuple]] = {}
        for npc_id, *row in conn.execute("SELECT npc_id, started, ended, occupation FROM education"
                                         " WHERE ended IS NULL OR ended > 0 ORDER BY npc_id, started"):
            self.learning.setdefault(npc_id, []).append(tuple(row))
        self.schedules, self.hours_of = shifts.read_rules(conn), {}
        if self.schedules:
            for post, at, *shift in conn.execute(
                    "SELECT post_id, from_at, pattern, turn, call_week FROM post_shift ORDER BY post_id, from_at"):
                self.hours_of.setdefault(post, []).append((at, shifts.Shift(*shift)))
        self.social = encounters.has_social_life(conn)[0]
        # The hour of a theft is saved (engine/theft.py). It is never worked out again, whatever this rule says later.
        self.thefts = saved_hours(conn)
        self._settled: dict[int, list[Settled]] = {}
        self._theirs: dict[int, dict[int, list[Settled]]] = {}
        self._open: dict[tuple, list] = {}
        self._library: dict[int, list] = {}
        self._habits: dict[int, float] = {}
        self._school_day = functools.cache(is_school_day)

    # What is asked

    def day(self, npc_id: int, day: int) -> list[Stay] | None:
        """From midnight to midnight, or None for nobody alive that day."""
        self._over(day)
        if not self._alive(npc_id, day):
            return None
        busy = self._busy(npc_id, day)
        self._errands(npc_id, day, busy)
        stays = self._whole(npc_id, busy)
        died = self.people[npc_id][1]
        if died is not None and died < (day + 1) * DAY:
            last = (died - day * DAY) // QUARTER
            stays = [one._replace(end=min(one.end, last)) for one in stays if one.start < last]
        return stays

    def everybody(self, day: int) -> dict[int, list[Stay]]:
        self._over(day)
        return {npc_id: stays for npc_id in self.people if (stays := self.day(npc_id, day))}

    def moments(self, day: int) -> list[Settled]:
        """Every small moment of the day that others could see, in the order they were saved."""
        self._over(day)
        if day not in self._settled:
            self._settled[day] = found = self._settle(day)
            theirs = self._theirs[day] = {}
            for one in found:
                for npc_id in dict.fromkeys(one.people):
                    theirs.setdefault(npc_id, []).append(one)
        return self._settled[day]

    def library(self, day: int) -> list[tuple[int, Stay]]:
        """Everybody who was there, by when they came."""
        self._over(day)
        if day not in self._library:
            most = self.rules["library"]["visits_a_year"] / self._weeks_open()
            self._library[day] = sorted(
                ((npc_id, one) for npc_id, person in self.people.items()
                 if person[2] == self.library_town and self._habit(npc_id)
                 and draw_many(self.seed, npc_id, "day", day, 8)[0] < most * self._habit(npc_id)
                 for one in self.day(npc_id, day) or () if one.doing == LIBRARY),
                key=lambda visit: (visit[1].start, visit[1].end, visit[0]))
        return self._library[day]

    def workplaces(self, day: int) -> list[int]:
        """Those with anybody on their staff list that day."""
        self._over(day)
        return [place for place in self.places if self._employed(place, day)]

    def at_work(self, place: int, day: int) -> dict[int, list[Stay]]:
        """Everybody on the staff list, with the hours they were there. Empty: off that day."""
        self._over(day)
        return {npc_id: [one for one in self.day(npc_id, day) or () if one.doing == WORK and one.place == place]
                for npc_id in self._employed(place, day)}

    def hours(self, place: int, day: int) -> list[tuple[int, int]]:
        """When customers could come in: only while somebody was at work there."""
        self._over(day)
        return self._hours(place, day, True)

    def age(self, npc_id: int, day: int) -> int:
        return calendar.age(self.people[npc_id][0], day * DAY)

    def spot(self, npc_id: int, stay: Stay):
        """Where that is, for comparing."""
        if stay.place is not None:
            return stay.place
        if stay.doing == HOME:
            _, _, region, household = self.people[npc_id]
            return "home", region, -npc_id if household is None else household
        return {LIBRARY: LIBRARY, STUDY: AWAY, WAY: None}[stay.doing]

    def way(self, one, two) -> int:
        """How many quarter hours it takes from one spot to another."""
        if one == two:
            return 0
        here = self._region(one)
        return self.rules["way"]["in town" if here is not None and here == self._region(two) else "between towns"]

    # The parts

    def _over(self, day: int) -> None:
        if day < 0:
            raise NotRecorded
        if (day + 1) * DAY > self.now:
            raise NotYet

    def _alive(self, npc_id: int, day: int) -> bool:
        born, died = self.people.get(npc_id, (None, None))[:2]
        return born is not None and born < (day + 1) * DAY and (died is None or died >= day * DAY + QUARTER)

    def _region(self, spot) -> int | None:
        if type(spot) is int:
            return self.places[spot][0]
        return self.library_town if spot == LIBRARY else spot[1] if spot[0] == "home" else None

    # 1. Work and school

    def _employed(self, place: int, day: int) -> list[int]:
        start, end = day * DAY, (day + 1) * DAY
        return list(dict.fromkeys(job.npc for job in self.staff.get(place, ())
                                  if job.started < end and (job.ended is None or job.ended > start)))

    def _pattern(self, job: _Job, day: int) -> tuple[int, int] | None:
        """From when to when they work in a shift that begins that day. May run past midnight."""
        if self.schedules:
            return self._saved_hours(job.post, day)
        kind, weekday = KIND[job.occupation], (day + 3) % 7  # day 0 was a Thursday
        hours = self.rules["work"][kind]
        if kind == "school":
            return tuple(hours) if self._school_day(day) else None
        if kind not in SHIFTS:
            if weekday > 4:
                return None
            if kind == "office":  # some begin a little earlier than others
                early = int(draw_many(self.seed, job.npc, "office hours", job.started, 1)[0] * 3)
                return hours[0] + 2 * early, hours[1] + 2 * early
            return tuple(hours)
        shifts, rank = hours["shifts"], self.ranks.get(job.post, 0)
        if kind == "clock":  # day, evening and night. The next shift comes before the last one leaves
            team, own = divmod(rank, len(hours["weeks"]))
            shift = hours["weeks"][own][(weekday - 3 * (job.place + team)) % 7]
            return tuple(shifts[shift]) if shift in shifts else None
        team, turn = divmod(rank, len(shifts))
        first = (job.place * 3 + turn + 2 * team) % 7  # of two days off
        if weekday in (first, (first + 1) % 7):
            return None
        return tuple(shifts[turn])

    def shift_of(self, post: int, day: int) -> shifts.Shift | None:
        """The hours that post had on that day."""
        return next((shift for at, shift in reversed(self.hours_of.get(post, ())) if at <= day * DAY), None)

    def _saved_hours(self, post: int, day: int) -> tuple[int, int] | None:
        if (shift := self.shift_of(post, day)) is None:
            return None
        pattern, slot = self.schedules["patterns"][shift.pattern], shifts.slot(self.schedules, *shift[:2], day)
        if slot is None or pattern.get("school") and not self._school_day(day):
            return None
        start, end = slot
        if "length" in pattern:  # flexible: which of these hours, for each day anew
            start += int(draw_many(self.seed, post, "flexible hours", day, 1)[0] * (end - start - pattern["length"] + 1))
            return start, start + pattern["length"]
        return start - bool(pattern.get("relief")), end  # they relieve whoever is there

    def _shift(self, job: _Job, day: int) -> tuple[int, int] | None:
        """The same, for someone who had the job when it began, until they left it."""
        found = self._pattern(job, day) if job.started < (day + 1) * DAY else None
        if found is None:
            return None
        start, end = found
        if not job.started <= day * DAY + start * QUARTER or (
                job.ended is not None and job.ended <= day * DAY + start * QUARTER):
            return None
        if job.ended is not None:
            end = min(end, (job.ended - day * DAY) // QUARTER)
        return (start, end) if end > start else None

    def _duties(self, npc_id: int, day: int) -> list[Stay]:
        """Work and school, whatever else happened that day."""
        found = []
        for job in self.jobs.get(npc_id, ()):
            if job.started >= (day + 1) * DAY or job.ended is not None and job.ended <= (day - 1) * DAY:
                continue
            if (self.schedules or KIND[job.occupation] == "clock") and (night := self._shift(job, day - 1)) and night[1] > 96:
                found.append(Stay(0, night[1] - 96, WORK, job.place))
            if today := self._shift(job, day):
                found.append(Stay(today[0], min(today[1], 96), WORK, job.place))
        if npc_id in self.learning and self._school_day(day):
            for started, ended, what in self.learning[npc_id]:
                if started <= day * DAY and (ended is None or ended > day * DAY):
                    if what:
                        found.append(Stay(*self.rules["school"]["study"], STUDY))
                    elif school := self._school(self.people[npc_id][2], started, day):
                        found.append(Stay(*self.rules["school"]["pupils"], SCHOOL, school))
                    else:  # no school in town
                        found.append(Stay(*self.rules["school"]["pupils"], STUDY))
        found.sort()
        kept = found[:1]
        for one in found[1:]:  # changing jobs: no second shift that could not be reached
            if one.start >= kept[-1].end + self.way(self.spot(npc_id, kept[-1]), self.spot(npc_id, one)):
                kept.append(one)
        return kept

    def _school(self, town: int, began: int, day: int) -> int | None:
        """The school for their year, or before J2a the first one open in town, as in engine/social.py. No save
        says who goes to which."""
        if self.kinds:
            return next(iter(self.kinds.schools(town, calendar.to_date(began).year, day)), None)
        at = day * DAY
        return next((place for place, (region, sector, closing) in self.places.items()
                     if region == town and sector == "Education" and self.opened.get(place, at - 1) < at
                     and (closing is None or closing >= at)), None)

    def _public_hours(self, place: int, day: int) -> tuple[int, int]:
        """When the public may come in, if anybody is there."""
        if not self.kinds:
            return self.rules["open"].get(self.places[place][1], (0, 0))
        kind = self.kinds.of(place)
        if kind.get("school") and not self._school_day(day):
            return 0, 0
        return self.kinds.week(place)[(day + 3) % 7] or (0, 0)

    def _hours(self, place: int, day: int, stepped_out: bool) -> list[tuple[int, int]]:
        """`stepped_out`: whether those who left for a small moment count as gone."""
        if (place, day, stepped_out) not in self._open:
            first, last = self._public_hours(place, day)
            opens = self.kinds and self.kinds.of(place).get("opened_by")  # nobody else can open it
            shifts = sorted(
                (max(one.start, first), min(one.end, last)) for npc_id in self._employed(place, day)
                if self._alive(npc_id, day) and (not opens or any(
                    OCCUPATIONS[job.occupation].name == opens for job in self.jobs[npc_id] if job.place == place
                    and job.started < (day + 1) * DAY and (job.ended is None or job.ended > day * DAY)))
                for one in (self._busy if stepped_out else self._duties)(npc_id, day)
                if one.doing == WORK and one.place == place)
            found = []
            for start, end in shifts:
                if start >= end:
                    continue
                if found and start <= found[-1][1]:
                    found[-1] = found[-1][0], max(end, found[-1][1])
                else:
                    found.append((start, end))
            self._open[place, day, stepped_out] = found
        return self._open[place, day, stepped_out]

    # 2. Small moments

    def _saved(self, day: int) -> list[tuple]:
        """(id, at, place, inside, follows, everybody in it). The ids are in the order of time, and
        there is no index on the time, so the first is found by halving."""
        if not self.social:
            return []
        find = self.conn.execute
        last = find("SELECT MAX(id) FROM encounter").fetchone()[0] or 0
        first = bisect.bisect_left(range(last + 1), day * DAY, key=lambda number: find(
            "SELECT at FROM encounter WHERE id >= ? ORDER BY id LIMIT 1", (number,)).fetchone()[0])
        found = []
        for number, at, place, inside, follows in find(
                "SELECT id, at, place, inside, follows FROM encounter WHERE id >= ? ORDER BY id", (first,)):
            if at >= (day + 1) * DAY:
                break
            if place is not None:
                found.append((number, at, place, inside, follows, tuple(npc_id for npc_id, in find(
                    "SELECT npc_id FROM encounter_side WHERE encounter_id = ? ORDER BY role", (number,)))))
        return found

    def _settle(self, day: int) -> list[Settled]:
        rows = self._saved(day)
        if not rows:
            return []
        duties = {npc_id: self._duties(npc_id, day) for row in rows for npc_id in row[5]}
        # What must come before each, and how long after its start.
        before: list[list[tuple[int, int]]] = []
        for j, (_, _, place, _, follows, people) in enumerate(rows):
            before.append([(i, LONG + (self.way(rows[i][2], place) if set(people) & set(rows[i][5]) else 0))
                           for i in range(j) if rows[i][0] == follows or set(people) & set(rows[i][5])])

        def leaving(j: int, start: int) -> tuple[int, ...]:
            """Who would have to step out of work or school for it."""
            place = rows[j][2]
            return tuple(npc_id for npc_id in dict.fromkeys(rows[j][5]) if not all(
                self._beside(npc_id, one, start, place) for one in duties[npc_id]))

        def suits(j: int, start: int) -> bool:
            return not leaving(j, start) and self._is_open(rows[j], day, start)

        first = [EARLIEST] * len(rows)
        for j, needs in enumerate(before):
            first[j] = max([EARLIEST, *(first[i] + after for i, after in needs)])
        if max(first) > LAST:
            raise ValueError(f"the small moments of day {day} do not fit into it")
        last = [max(earliest, LATE if all(self.age(npc_id, day) >= 18 for npc_id in row[5]) else LATEST)
                for earliest, row in zip(first, rows)]
        for j in reversed(range(len(rows))):  # the latest that suits and leaves room for the others
            last[j] = next((start for start in range(last[j], first[j] - 1, -1) if suits(j, start)), last[j])
            for i, after in before[j]:  # never below first[i], which has room for the same
                last[i] = min(last[i], last[j] - after)
        starts, found = [], []
        for j, (number, at, place, inside, _, people) in enumerate(rows):
            aim = EARLIEST + (at - day * DAY) * (LATEST - EARLIEST) // DAY
            low = max([EARLIEST, *(starts[i] + after for i, after in before[j])])
            start = min(range(low, last[j] + 1), key=lambda q: (
                not self._is_open(rows[j], day, q), len(leaving(j, q)), q > LATEST, abs(q - aim), q))
            starts.append(start)
            staff = self._employed(place, day)
            found.append(Settled(
                number, start, place, people, leaving(j, start),
                tuple(npc_id for npc_id in people if npc_id in staff and not any(
                    one.doing == WORK and one.place == place for one in duties[npc_id])),
                not self._is_open(rows[j], day, start)))
        return found

    def _beside(self, npc_id: int, duty: Stay, start: int, place: int) -> bool:
        """Whether a small moment then leaves this shift as it is: during it at the same place, or
        far enough from it."""
        if duty.place == place and duty.start <= start and start + LONG <= duty.end:
            return True
        way = self.way(self.spot(npc_id, duty), place)
        return start + LONG + way <= duty.start or duty.end + way <= start

    def _is_open(self, row: tuple, day: int, start: int) -> bool:
        """Outside it always is, and so it is to whoever works there."""
        _, _, place, inside, _, people = row
        if not inside or any(npc_id in people for npc_id in self._employed(place, day)):
            return True
        return any(begin <= start and start + LONG <= end for begin, end in self._hours(place, day, False))

    def _busy(self, npc_id: int, day: int) -> list[Stay]:
        """Work and school with the small moments among them."""
        stays = self._duties(npc_id, day)
        self.moments(day)
        for moment in self._theirs[day].get(npc_id, ()):
            left, inside = [], False
            for one in stays:
                if one.doing == MOMENT or self._beside(npc_id, one, moment.start, moment.place):
                    left.append(one)
                    inside |= one.place == moment.place and one.start <= moment.start and moment.end <= one.end
                    continue
                way = self.way(self.spot(npc_id, one), moment.place)
                left += [part for part in (one._replace(end=min(one.end, moment.start - way)),
                                           one._replace(start=max(one.start, moment.end + way)))
                         if part.start < part.end]
            stays = left if inside else sorted([*left, Stay(moment.start, moment.end, MOMENT, moment.place)])
        if (npc_id, day) in self.thefts:
            place, hour = self.thefts[npc_id, day]
            if not any(one.doing == WORK and one.place == place and one.start <= hour and hour + 4 <= one.end for one in stays):
                stays = [part for one in stays for part in (one._replace(end=min(one.end, hour)), one._replace(
                    start=max(one.start, hour + 4))) if part.start < part.end]
                stays = sorted([*stays, Stay(hour, hour + 4, WORK, place)])
        return stays

    # 3. Errands

    def _weeks_open(self) -> float:
        return 365.25 / 7

    def _habit(self, npc_id: int) -> float:
        """How many times as often as the average this person goes to the library. For life."""
        if npc_id not in self._habits:
            left = draw_many(self.seed, npc_id, "library habit", 0, 1)[0]
            for share, times in self.rules["library"]["habits"]:
                left -= share
                if left < 0:
                    break
            self._habits[npc_id] = times
        return self._habits[npc_id]

    def _starts(self, npc_id: int, busy: list[Stay], spot, long: int, first: int, last: int) -> list[int]:
        """When they could begin something of this length there, between `first` and `last`."""
        found, home = [], self.spot(npc_id, Stay(0, 96, HOME))
        edges = [(0, home), *((one.end, self.spot(npc_id, one)) for one in busy)]
        nexts = [*((one.start, self.spot(npc_id, one)) for one in busy), (96, home)]
        for (since, here), (until, there) in zip(edges, nexts):
            found += range(max(first, since + self.way(here, spot)),
                           min(last, until - self.way(spot, there)) - long + 1)
        return found

    def _errands(self, npc_id: int, day: int, busy: list[Stay]) -> None:
        """Adds them to `busy`."""
        age, town, rules = self.age(npc_id, day), self.people[npc_id][2], self.rules
        if age < rules["alone_from"]:
            return
        goes, when, long, shops, when_shop, long_shop, which_shop, eats = draw_many(
            self.seed, npc_id, "day", day, 8)
        library = rules["library"]
        if (town == self.library_town and age >= library["from_age"] and day % 7 != 3  # closed on Sundays
                and goes < library["visits_a_year"] / self._weeks_open() * self._habit(npc_id) * self._share(npc_id, day)):
            shortest, longest = library["stay"]
            length = shortest + int(long * (longest - shortest + 1))
            place = self.library_place
            free = [start for hours in ([library["open"]] if place is None else self._hours(place, day, True))
                    for start in self._starts(npc_id, busy, place or LIBRARY, length, *hours)]
            if free:
                start = free[int(when * len(free))]
                bisect.insort(busy, Stay(start, start + length, LIBRARY, place))
        if eats < rules["meal"]["a_day"]:
            self._visit(npc_id, day, busy, MEAL,
                        *draw_many(self.seed, npc_id, "day: meal", day, 3))
        if shops < rules["shop"]["a_day"]:
            self._visit(npc_id, day, busy, SHOP, which_shop, when_shop, long_shop)

    def _share(self, npc_id: int, day: int) -> float:
        """How much of this week's free library time is today. So people go when they have time, not
        everybody after work, and still as often as their habit says."""
        def free(on: int) -> int:
            duties = self._usual(npc_id, day, on)
            return len(self._starts(npc_id, duties, LIBRARY, 4, *self.rules["library"]["open"]))

        monday = day - (day + 3) % 7
        today = free(day)
        return today and today / sum(today if on == day else free(on) for on in range(monday, monday + 6))

    def _usual(self, npc_id: int, day: int, on: int) -> list[Stay]:
        """What this week's work or school, as it is on `day`, asks of them on another day of it."""
        found = []
        for job in self.jobs.get(npc_id, ()):
            if job.started < (day + 1) * DAY and (job.ended is None or job.ended > day * DAY):
                if hours := self._pattern(job, on):
                    found.append(Stay(hours[0], min(hours[1], 96), WORK, job.place))
        if npc_id in self.learning and self._school_day(on):
            for started, ended, _ in self.learning[npc_id]:
                if started <= day * DAY and (ended is None or ended > day * DAY):
                    found.append(Stay(*self.rules["school"]["study"], STUDY))
        return sorted(found)[:1]

    def _serves(self, place: int, doing: str) -> bool:
        """Whether people shop there, or have a meal."""
        if self.kinds:
            return self.kinds.of(place).get("errand") == doing
        return self.places[place][1] == {SHOP: "Business", MEAL: "Hospitality"}[doing]

    def _visit(self, npc_id: int, day: int, busy: list[Stay], doing: str,
               which: float, when: float, long: float) -> None:
        """To one of the open places in their own town, if any and if there is time."""
        town = self.people[npc_id][2]
        if (town, doing, day) not in self._open:
            self._open[town, doing, day] = [place for place, row in self.places.items() if row[0] == town
                                            and self._serves(place, doing) and self._hours(place, day, True)]
        those = self._open[town, doing, day]
        if not those:
            return
        place = those[int(which * len(those))]
        shortest, longest = self.rules[doing]["stay"]
        length = shortest + int(long * (longest - shortest + 1))
        free = [start for begin, end in self._hours(place, day, True)
                for start in self._starts(npc_id, busy, place, length, begin, end)]
        if free:
            start = free[int(when * len(free))]
            bisect.insort(busy, Stay(start, start + length, doing, place))

    # The whole day

    def _whole(self, npc_id: int, busy: list[Stay]) -> list[Stay]:
        """With home and the ways between."""
        home = self.spot(npc_id, Stay(0, 96, HOME))
        stays, since, here = [], 0, home
        if busy and busy[0].start == 0:
            since, here = 0, self.spot(npc_id, busy[0])
        for one in (*busy, Stay(96, 96, HOME)):
            there = self.spot(npc_id, one)
            back, out = self.way(here, home), self.way(home, there)
            if since + back + out < one.start:  # time to be at home between the two
                stays += [Stay(since, since + back, WAY), Stay(since + back, one.start - out, HOME),
                          Stay(one.start - out, one.start, WAY)]
            else:
                stays.append(Stay(since, one.start, WAY))
            stays.append(one)
            since, here = one.end, there
        return [one for one in stays if one.start < one.end]
