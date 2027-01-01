"""Somebody takes something at work (J2a.2a). Rules: docs/superpowers/specs/2026-12-31-j2a2-theft-in-real-places.md

Whoever works at one of the places thinks of it once in 30 days, on a day of their own. A theft needs that to be a day of
work, a reason that is a real saved event, and a chance: an hour with 4 to 9 people
on duty, and a quarter of it in which nobody else is where the thing is kept. It is worked out once that day is over, when
every small moment of it is known. Then it saves where everybody on duty was in that one hour, and it is never worked
out again.

The step reads what the page saved, and always by date, never as it stands at the end of the page: so page length, stepping
and reopening change nothing. It writes to its own tables only, so all else in the world goes on exactly as without it.
Nothing here reads who somebody is, what the player does, or how long it has been quiet. A player page may read none of it.

A world whose settings have no `work.theft` has no thefts.
"""
import collections
import functools
import json

from origin.config import Config
from origin.engine import calendar, days
from origin.engine.clock import DAY
from origin.engine.days import WORK, Stay
from origin.engine.occupations import OCCUPATIONS
from origin.engine.rng import draw, draw_many
from origin.engine.shifts import Shift
from origin.engine.social_rules import NAMES
from origin.store.db import Store

# Numbers are saved, so new ones only go at the end.
PARTS = ("front", "kitchen", "storeroom", "office", "outside")
REASONS = ("post ending", "job lost at home", "not promoted", "resentment")
THINGS = ("a cash envelope", "a cash box", "a case of bottles", "a set of knives", "a phone", "a ring",
          "a watch", "a jacket", "a notebook of recipes")
KINDS = ("item", "money")  # money is always in something. That can be found and recognized, the cash cannot
ROLES = ("staff", "customer", "former employee")  # why somebody was there. For now all are staff
FATES = ("hidden", "taken home", "sold", "put back")
HIDDEN, HOME, SOLD, BACK = range(4)
TALKS = ("tells", "likes the thief", "has something private to protect", "keeps to themselves")
HARMLESS = ("a call about another job", "a private talk", "a long break")  # what an innocent person may lie about
CALL, TALK, BREAK = range(3)
LEAVES_OUT, SAYS_NOTHING = 1, 2  # of the hour in which a thing came back
_BACK, _SELL, _NOTICE = range(3)  # what may be due, in the order of one day
OUTSIDE = PARTS.index("outside")
STAFF, MONEY = ROLES.index("staff"), KINDS.index("money")
YEAR_BACK = 365
GROWN = 18


def leaning(integrity: float, traits, reason: str) -> float:
    """How many times as likely this person is to do it as others. From a third to three times."""
    factor = 3 ** (1 - 2 * integrity)
    if "Selfish" in traits:
        factor *= 1.4
    if "Vindictive" in traits and reason == "resentment":
        factor *= 1.4
    return min(3.0, max(1 / 3, factor))


def _pick(weights: list[tuple], roll: float):
    left = roll * sum(weight for _, weight in weights)
    for what, weight in weights:
        left -= weight
        if left < 0:
            return what
    return weights[-1][0]


class _Asked(dict):
    """Reads what is asked for from the save, once."""

    def __init__(self, read):
        super().__init__()
        self.read = read

    def __missing__(self, key):
        found = self[key] = self.read(key)
        return found

    def get(self, key, default=None):
        return self[key] or default

    def __contains__(self, key):
        return bool(self[key])


class Near(days.Days):
    """The rule about where people were, for one day at one workplace. It answers `at_work` and `moments` for its staff as
    days.Days does, but reads only what bears on them: a large world is far too much to read for every theft."""

    def __init__(self, conn, seed: int, now: int, kinds, place: int, day: int):
        self.conn, self.seed, self.now, self.kinds, self.place = conn, seed, now, kinds, place
        self.version, self.rules, self.library_place = 1, days.values(1), None
        self.schedules, self.social, self.thefts = _schedules(conn), True, {}
        find, first, end = conn.execute, (day - 1) * DAY, (day + 1) * DAY
        job = "SELECT npc_id, started, ended, workplace_id, post_id, occupation FROM job WHERE"
        during = " AND (ended IS NULL OR ended > ?) AND started < ? ORDER BY npc_id, started"
        self.people = _Asked(lambda who: find(
            "SELECT birth_time, death_time, region_id, household_id FROM npc WHERE id = ?", (who,)).fetchone())
        self.places = _Asked(lambda which: find(
            "SELECT region_id, sector, closing_at FROM workplace WHERE id = ?", (which,)).fetchone())
        self.jobs = _Asked(lambda who: [days._Job(*row) for row in find(f"{job} npc_id = ?{during}", (who, first, end))])
        self.staff = _Asked(lambda which: [days._Job(*row) for row in find(
            f"{job} workplace_id = ? AND post_id IS NOT NULL{during}", (which, first, end))])
        self.learning = _Asked(lambda who: find("SELECT started, ended, occupation FROM education WHERE npc_id = ?"
                                                " AND (ended IS NULL OR ended > ?) ORDER BY started", (who, first)).fetchall())
        self.hours_of = _Asked(lambda post: [(at, Shift(*row)) for at, *row in find(
            "SELECT from_at, pattern, turn, call_week FROM post_shift WHERE post_id = ? ORDER BY from_at", (post,))])
        self._settled, self._theirs, self._open, self._school_day = {}, {}, {}, days.is_school_day

    def at_work(self, place: int, day: int) -> dict[int, list[Stay]]:
        return {who: [one for one in self._busy(who, day) if one.doing == WORK and one.place == place]
                if self._alive(who, day) else [] for who in self._employed(place, day)}

    def _saved(self, day: int) -> list[tuple]:
        """Only the small moments that can bear on this staff: theirs, and those tied to them by who was in them or by what
        they follow."""
        find = self.conn.execute
        row, rows = _first_of(self.conn, day), {}
        for number, at, place, inside, follows, who in find(
                "SELECT e.id, e.at, e.place, e.inside, e.follows, s.npc_id FROM encounter e JOIN encounter_side s"
                " ON s.encounter_id = e.id WHERE e.id >= ? AND e.id < ? AND e.place IS NOT NULL ORDER BY e.id, s.role",
                (row, _first_of(self.conn, day + 1))):
            rows.setdefault(number, (number, at, place, inside, follows, []))[5].append(who)
        people, taken, grew = set(self._employed(self.place, day)), set(), True
        while grew:
            grew = False
            for number, row in rows.items():
                if number not in taken and (people & set(row[5]) or row[4] in taken
                                            or any(rows[other][4] == number for other in taken)):
                    taken.add(number)
                    people.update(row[5])
                    grew = True
        return [(*row[:5], tuple(row[5])) for number, row in rows.items() if number in taken]


def _first_of(conn, day: int) -> int:
    """The number of the first encounter from that day on. Their numbers follow time."""
    low, high = 1, (conn.execute("SELECT MAX(id) FROM encounter").fetchone()[0] or 0) + 1
    while low < high:
        middle = (low + high) // 2
        if conn.execute("SELECT at FROM encounter WHERE id = ?", (middle,)).fetchone()[0] < day * DAY:
            low = middle + 1
        else:
            high = middle
    return low


def _events_from(conn, at: int) -> int:
    """The number of the first event of the simulation from that time on. Those follow time. The generated past comes before
    them, in no order, and has none of the events that matter here."""
    low, high = 1, (conn.execute("SELECT MAX(id) FROM event").fetchone()[0] or 0) + 1
    while low < high:
        middle = (low + high) // 2
        if conn.execute("SELECT 1 FROM event e JOIN event_meta m ON m.event_id = e.id WHERE e.id = ? AND e.sim_time >= ? AND"
                        " m.origin = 'simulation'", (middle, at)).fetchone():
            high = middle
        else:
            low = middle + 1
    return low


_KEPT: dict = {}


def _schedules(conn) -> dict:
    """The world's own schedules. Read once for each text of its settings."""
    text, = conn.execute("SELECT settings FROM world_policy").fetchone()
    if text not in _KEPT:
        _KEPT.clear()
        _KEPT[text] = json.loads(text)["work"]["schedules"]
    return _KEPT[text]


def _most(integrity: float) -> float:
    """What `leaning` gives at most, whatever their traits and their reason."""
    return min(3.0, max(1 / 3, 3 ** (1 - 2 * integrity) * 1.4 * 1.4))


@functools.lru_cache(20_000)
def own_day(seed: int, who: int, every: int) -> int:
    """The day, counted in every stretch of `every` days, on which this person thinks of it if they have a reason."""
    return int(draw(seed, who, "theft: own day", 0) * every)


def step(store: Store, config: Config, since: int, until: int) -> None:
    """Everything about thefts from `since` up to `until`, after the step between people. Its last day may not be over: then
    it waits for the next step."""
    # A world saved in an older format has no table for them, whatever its settings say.
    if (rules := config.work.get("theft")) and store.conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'theft'").fetchone():
        _Step(store, rules, since, until).run()


class _Step:
    def __init__(self, store: Store, rules: dict, since: int, until: int):
        self.store, self.conn, self.seed, self.rules, self.until = store, store.conn, store.seed, rules, until
        self.first, self.over = since // DAY, until // DAY  # the days that ended since: from the first, up to the second
        self.every = rules.get("every")  # None: a world of 735c484, which goes on exactly as it did
        # None: a world of rules 20 or older, or a save without the tables for it. It goes on without harmless lies.
        self.lies = rules.get("lies") if self.conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'theft_story'").fetchone() else None
        self.events = {}  # a time -> the first event from then on
        self.known = {}  # (when, who) -> their job, they themselves, integrity and the number drawn

    def run(self) -> None:
        find, end = self.conn.execute, self.over * DAY
        if self.every:
            waiting = self._own_days()
        else:
            thoughts = self._thoughts()
            self.conn.executemany("INSERT INTO theft_thought VALUES (?, ?, ?)", [row for row in thoughts if row[0] >= end])
            waiting = [row for row in thoughts if row[0] < end] + find("SELECT at, npc_id, which FROM theft_thought WHERE at < ?", (end,)).fetchall()
        self.due = collections.defaultdict(list)
        for day, what, theft in find("SELECT day, what, theft_id FROM theft_due WHERE day < ?", (self.over,)):
            self.due[day].append((what, theft))
        if not waiting and not self.due:
            return
        if not self.every:
            find("DELETE FROM theft_thought WHERE at < ?", (end,))
        find("DELETE FROM theft_due WHERE day < ?", (self.over,))
        self.kinds = self.store.social.kinds
        by_day = collections.defaultdict(list)
        for row in waiting:
            by_day[row[0] // DAY].append(row)
        while by_day or self.due:
            day = min((*by_day, *self.due))
            for at, who, which in sorted(by_day.pop(day, ())):
                self._consider(day, at, who, which)
            for what, theft in sorted(self.due.pop(day, ())):
                self._comes(day, what, theft)

    def _own_days(self) -> list[tuple]:
        """(the last second of the day, who, the day) for whoever works at one of the places and thinks of it on one of these days,
        if it could lead to anything."""
        social, places = self.store.social, self.rules["places"]
        if self.over <= self.first or social is None or not social.kinds:
            return []
        found, chance = [], self.rules["chance"]
        # The workplaces first, and then only their own jobs. What rules out most people is read in the same go.
        for who, started, ended, integrity, *about in self.conn.execute(
                "SELECT j.npc_id, j.started, j.ended, (SELECT integrity FROM psychology WHERE npc_id = j.npc_id), j.workplace_id, j.grade,"
                " j.post_id, n.birth_time, n.death_time, n.household_id FROM workplace_kind k"
                " CROSS JOIN job j ON j.workplace_id = k.workplace_id CROSS JOIN npc n ON n.id = j.npc_id"
                f" WHERE k.kind IN ({', '.join('?' * len(places))}) AND j.post_id IS NOT NULL AND j.started < ? AND (j.ended IS NULL OR j.ended >= ?)",
                (*places, self.over * DAY, self.first * DAY)):
            integrity = 0.5 if integrity is None else integrity
            least = chance * _most(integrity)
            for day in range(self.first + (own_day(self.seed, who, self.every) - self.first) % self.every, self.over, self.every):
                at = (day + 1) * DAY - 1
                if started < at and (ended is None or ended >= at) and (roll := draw(self.seed, who, "theft", day)) < least:
                    found.append((at, who, day))
                    self.known[at, who] = about[:3], about[3:], (integrity, roll)
        return found

    def _thoughts(self) -> list[tuple]:
        """Until 735c484: the free moments of whoever works at one of the places, if they could lead to anything."""
        free, social = self.store.free, self.store.social
        if not free or social is None or not social.kinds:
            return []
        kinds, places = social.kinds.kinds, frozenset(self.rules["places"])

        def job(who: int, at: int) -> int | None:
            try:
                return social.memory.job(who, at)
            except KeyError:  # a child born since. The Rust part does not know them yet, and Python says None
                return None

        return [(at, who, which) for at, who, which in free if kinds.get(job(who, at)) in places
                and draw(self.seed, who, "theft", which) < 3 * self.rules["chance"]]

    # Whether somebody does it

    def _consider(self, day: int, at: int, who: int, which: int) -> None:
        find, end = self.conn.execute, (day + 1) * DAY
        job, person, (integrity, *roll) = self.known.pop((at, who), None) or (
            find("SELECT workplace_id, grade, post_id FROM job WHERE npc_id = ? AND started < ? AND (ended IS NULL OR ended >= ?)",
                 (who, at, at)).fetchone(),
            find("SELECT birth_time, death_time, household_id FROM npc WHERE id = ?", (who,)).fetchone(),
            find("SELECT integrity FROM psychology WHERE npc_id = ?", (who,)).fetchone() or (0.5,))
        born, died, house = person
        if job is None or died is not None or calendar.age(born, day * DAY) < GROWN:
            return
        place, grade, post = job
        # The order below only spares reading: first what rules out most people, and their traits only where they could decide.
        roll, traits = roll[0] if roll else draw(self.seed, who, "theft", which), None
        if roll >= self.rules["chance"] * leaning(integrity, (), ""):
            traits = self._traits(who)
            if roll >= self.rules["chance"] * max(leaning(integrity, traits, reason) for reason in REASONS):
                return
        met = self._met(who, day)
        if not self.every and any(one[1] == at for one in met):
            return  # they spent it on somebody, so it was not free
        reasons = self._reasons(day, who, place, grade, house, met)
        if not reasons or find("SELECT 1 FROM theft WHERE day = ? AND workplace_id = ?", (day, place)).fetchone():
            return
        before = find("SELECT reason, source FROM theft WHERE thief_id = ?", (who,)).fetchall()
        reasons = [one for one in reasons if one[1:3] not in before]
        traits = self._traits(who) if traits is None else traits
        odds = self.rules["chance"] * (self.rules["again"] if before else 1)
        reasons = [one for one in reasons if roll < odds * leaning(integrity, traits, REASONS[one[1]])]
        if not reasons:
            return
        near = Near(self.conn, self.seed, end, self.kinds, place, day)
        if near._saved_hours(post, day) is None:
            return  # a day off
        there = self._hours(near, place, day, who)
        for _, reason, source, against in sorted(reasons, key=lambda one: (-one[0], one[1:3])):
            if hours := [hour for hour, staff in there if against is None or against in staff]:
                hour = hours[int(draw(self.seed, who, "theft hour", which) * len(hours))]
                self._take(near, day, place, hour, dict(there)[hour], who, which, reason, source, against)
                return

    def _traits(self, who: int) -> set:
        return {NAMES.get(trait) for trait, in self.conn.execute("SELECT trait_id FROM trait WHERE npc_id = ?", (who,))}

    def _hours(self, near: Near, place: int, day: int, who: int) -> list[tuple[int, list[int]]]:
        """(when it begins, who is on duty) for every whole hour with the right number of people, the thief among them, and
        nobody who comes or goes during it."""
        least, most = self.rules["on_duty"]
        stays = [(npc_id, one.start, one.end) for npc_id, those in near.at_work(place, day).items() for one in those]
        found = []
        for hour in range(0, 96, 4):
            some = {npc_id for npc_id, start, end in stays if start < hour + 4 and end > hour}
            whole = {npc_id for npc_id, start, end in stays if start <= hour and hour + 4 <= end}
            if who in whole and some == whole and least <= len(whole) <= most:
                found.append((hour, sorted(whole)))
        return found

    def _met(self, who: int, day: int) -> list[tuple]:
        """(encounter, when, whom their feelings are about, how trust, affection and resentment changed, whether others
        could see it) from a year before the end of that day until now, newest first."""
        find, since, found = self.conn.execute, (day + 1 - YEAR_BACK) * DAY, []
        row = find("SELECT encounter_id FROM last_encounter WHERE npc_id = ?", (who,)).fetchone()
        number = row and row[0]
        while number is not None:
            role, trust, affection, resentment, before, at, place = find(
                "SELECT s.role, s.trust, s.affection, s.resentment, s.before, e.at, e.place FROM encounter_side s JOIN encounter e"
                " ON e.id = s.encounter_id WHERE s.encounter_id = ? AND s.npc_id = ?", (number, who)).fetchone()
            if at < since:
                break
            other, = find("SELECT npc_id FROM encounter_side WHERE encounter_id = ? AND role = ?",
                          (number, 0 if role else 1)).fetchone()
            found.append((number, at, other, (trust, affection, resentment), place is not None))
            number = before
        return found

    def _felt(self, who: int, other: int, end: int, met: list[tuple]) -> tuple[int, int, int]:
        """Trust, affection and resentment as they were at `end`: as they are, without what came after."""
        now = self.conn.execute("SELECT trust, affection, resentment FROM feeling WHERE from_id = ? AND to_id = ?",
                                (who, other)).fetchone()
        after = [one[3] for one in met if one[2] == other and one[1] >= end]
        return tuple(value - sum(change[n] for change in after) for n, value in enumerate(now))

    def _reasons(self, day: int, who: int, place: int, grade: int, house: int, met: list[tuple]) -> list[tuple]:
        """(how strong, which, what is behind it, whom it is against) of all they have at the end of that day."""
        find, end, weights, found = self.conn.execute, (day + 1) * DAY, self.rules["reasons"], []
        since = end - YEAR_BACK * DAY
        if since not in self.events:
            self.events[since] = _events_from(self.conn, since)
        first = self.events[since]  # so that nobody's whole past is read for the events of one year
        events = ("SELECT e.id, e.payload FROM event_participant p JOIN event e ON e.id = p.event_id WHERE p.npc_id = ?"
                  " AND p.event_id >= ? AND e.sim_time < ? AND e.kind IN ")
        for event, payload in find(events + "('post_cut', 'closure')", (who, first, end)):
            payload = json.loads(payload)
            if payload.get("ends", payload.get("closes")) >= end:
                found.append((weights["post ending"], 0, event, None))
        at_home = collections.defaultdict(list)
        for other, event in find(
                "SELECT n.id, e.id FROM npc n CROSS JOIN event_participant p ON p.npc_id = n.id CROSS JOIN event e ON e.id = p.event_id"
                " WHERE n.household_id = ? AND n.id <> ? AND p.event_id >= ? AND e.sim_time < ? AND e.kind = 'job_loss'",
                (house, who, first, end)):
            at_home[other].append(event)
        for other, lost in sorted(at_home.items()):
            if lost and self.every:  # over as soon as they start another job
                again = find("SELECT e.sim_time, e.id FROM event_participant p JOIN event e ON e.id = p.event_id WHERE p.npc_id = ? AND"
                             " p.event_id >= ? AND e.sim_time < ? AND e.kind = 'hiring' ORDER BY 1 DESC, 2 DESC", (other, first, end)).fetchone()
                lost = [event for event in lost if again is None or (find(
                    "SELECT sim_time FROM event WHERE id = ?", (event,)).fetchone()[0], event) > again]
            found += [(weights["job lost at home"], 1, event, None) for event in lost]
        found += [(weights["not promoted"], 2, vacancy, None) for vacancy, in find(
            "SELECT a.vacancy_id FROM (SELECT vacancy_id, refused_at FROM application WHERE npc_id = ? UNION ALL SELECT vacancy_id,"
            " refused_at FROM refusal WHERE npc_id = ?) a JOIN vacancy v ON v.id = a.vacancy_id JOIN post p ON p.id = v.post_id"
            " WHERE a.refused_at >= ? AND a.refused_at < ? AND p.workplace_id = ? AND p.grade > ?", (
                who, who, since, end, place, grade))]
        newest = {}
        for number, at, other, change, _ in met:
            if at < end and change[2] > 0:
                newest.setdefault(other, number)
        for other, number in newest.items():
            if not find("SELECT 1 FROM job WHERE npc_id = ? AND workplace_id = ? AND started < ? AND (ended IS NULL OR ended >= ?)",
                        (other, place, end, end)).fetchone():
                continue
            resentment = self._felt(who, other, end, met)[2]
            if resentment >= self.rules["resentful_from"]:
                found.append((weights["resentment"] * resentment, 3, number, other))
        return found

    # That hour

    def _take(self, near: Near, day: int, place: int, hour: int, staff: list[int], who: int, which: int, reason: int,
              source: int, against: int | None) -> None:
        conn, (work, paths, busy) = self.conn, self._where(near, day, place, hour, staff)
        harmless = self._harmless(place, day, staff, paths, busy, who) if self.lies else None
        rolls = draw_many(self.seed, who, "theft: what", which, 8)
        found = self._thing(place, staff, work, paths, busy, who, REASONS[reason], against, rolls)
        if found is None:
            return  # nothing worth taking was left alone
        thing, kind, owner, kept, taken = found
        paths[who][taken] = kept
        claimed = self._claims(work[who], kept, rolls[3])
        others = [npc_id for npc_id in staff if npc_id != who]
        seen = missed = None
        for quarter in range(4):
            those = [npc_id for npc_id in ([owner] if owner else staff) if paths[npc_id][quarter] == kept]
            if quarter < taken and those:
                seen = hour + quarter, those[int(rolls[4] * len(those))]
            those = [npc_id for npc_id in those if npc_id != who]
            if quarter > taken and those and missed is None:
                missed = hour + quarter, those[int(rolls[5] * len(those))]
        seen = seen or (hour - 1, owner or staff[int(rolls[4] * len(staff))])
        missed = missed or (hour + 4, owner or others[int(rolls[5] * len(others))])
        theft = conn.execute(
            "INSERT INTO theft (day, workplace_id, hour, taken, thief_id, reason, source, thing, kind, mark, owner_id, kept, seen_at, seen_by,"
            " missed_at, missed_by) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (
                day, place, hour, taken, who, reason, source, thing, kind, 100 + int(rolls[6] * 900), owner, kept, *seen, *missed)).lastrowid
        conn.executemany("INSERT INTO theft_there VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", [
            (theft, npc_id, *paths[npc_id], claimed if npc_id == who else None,
             0 if npc_id == who or self.rules.get("owner_tells") and npc_id == owner or harmless and npc_id == harmless[0]
             else self._talks(npc_id, who, which, day, staff, harmless and harmless[4] == npc_id and harmless[0]),
             STAFF) for npc_id in staff])
        if self.lies:
            self._stories(theft, who, day, taken, claimed, work, kept, harmless)
            self._stores(theft, who, day, paths, kept, owner)
        self._hides(theft, day, paths, who, which, taken, kept, kind, owner)

    def _where(self, near: Near, day: int, place: int, hour: int, staff: list[int]) -> tuple[dict, dict, set]:
        """What everybody works as, where they were in each quarter of that hour, and who was held by a small moment in which."""
        conn, busy = self.conn, set()
        work = {npc_id: next(OCCUPATIONS[job.occupation].name for job in near.jobs[npc_id] if job.place == place) for npc_id in staff}
        paths = {npc_id: self._path(npc_id, place, day, work[npc_id]) for npc_id in staff}
        for one in near.moments(day):  # two who meet are in one part, and outside if it was there
            if one.place != place:
                continue
            inside, = conn.execute("SELECT inside FROM encounter WHERE id = ?", (one.number,)).fetchone()
            those = [npc_id for npc_id in dict.fromkeys(one.people) if npc_id in paths]
            for quarter in range(max(hour, one.start), min(hour + 4, one.end)):
                part = paths[those[0]][max(0, one.start - hour)] if those else OUTSIDE
                for npc_id in those:
                    paths[npc_id][quarter - hour] = OUTSIDE if not inside else part if part != OUTSIDE else 0
                    busy.add((npc_id, quarter - hour))
        return work, paths, busy

    def _claims(self, work: str, kept: int, roll: float) -> int:
        """Where a liar says they were: somewhere their work takes them. Where innocent people may lie too, nobody claims to have been
        outside, for that is what those hide."""
        return _pick([(PARTS.index(part), weight) for part, weight in self.rules["parts"][work].items()
                      if PARTS.index(part) != kept and not (self.lies and part == "outside")], roll)

    # What an innocent person may lie about (step K1)

    def _harmless(self, place: int, day: int, staff: list[int], paths: dict, busy: set, thief: int) -> tuple | None:
        """(who, the quarter, which of HARMLESS, what is behind it, with whom) for at most one of the others. They were outside in
        that quarter, and this puts them there. It is settled before anybody knows what will be taken."""
        found = []
        for npc_id in staff:
            if npc_id == thief:
                continue
            lies, which, when = draw_many(self.seed, npc_id, "theft: harmless", day, 3)
            if lies < self.lies["harmless"] and (reasons := self._hidden(npc_id, place, day, staff, paths, busy)):
                reason, source, other, quarters = reasons[int(which * len(reasons))]
                found.append((lies, npc_id, quarters[int(when * len(quarters))], reason, source, other))
        if not found:
            return None
        _, npc_id, quarter, reason, source, other = min(found)
        for one in (npc_id, other):
            if one is not None:
                paths[one][quarter] = OUTSIDE
                busy.add((one, quarter))
        return npc_id, quarter, reason, source, other

    def _hidden(self, npc_id: int, place: int, day: int, staff: list[int], paths: dict, busy: set) -> list[tuple]:
        """(which of HARMLESS, what is behind it, with whom, the quarters it could have been in) of all they have that day."""
        end, found = (day + 1) * DAY, []
        free = [quarter for quarter in range(4) if (npc_id, quarter) not in busy]
        # The round is closed and not over yet: that is when somebody calls. Whoever got the job has no row of their own later.
        call = self.conn.execute(
            "SELECT v.id FROM vacancy v JOIN post p ON p.id = v.post_id WHERE v.id IN (SELECT vacancy_id FROM application WHERE npc_id = ?1"
            " AND (refused_at IS NULL OR refused_at >= ?2) UNION SELECT vacancy_id FROM refusal WHERE npc_id = ?1 AND (refused_at IS NULL OR"
            " refused_at >= ?2) UNION SELECT id FROM vacancy WHERE holder_id = ?1) AND v.closes_at < ?2 AND (v.ended_at IS NULL OR v.ended_at >= ?2)"
            " AND p.workplace_id <> ?3 ORDER BY v.id DESC LIMIT 1", (npc_id, end, place)).fetchone()
        if call and free:
            found.append((CALL, call[0], None, free))
        for number, at, other, _, seen in self._met(npc_id, day):
            if other in staff and not seen and end - self.lies["talk within"] * DAY <= at < end:
                alone = [quarter for quarter in free if (other, quarter) not in busy
                         and not any(paths[one][quarter] == OUTSIDE for one in staff if one not in (npc_id, other))]
                if alone:
                    found.append((TALK, number, other, alone))
                    break
        # They tell of the first quarter outside and lie about the one after it.
        if late := [quarter for quarter in free if quarter and quarter - 1 in free and paths[npc_id][quarter] == paths[npc_id][quarter - 1] == OUTSIDE]:
            found.append((BREAK, None, None, late))
        return found

    def _stories(self, theft: int, thief: int, day: int, taken: int, claimed: int, work: dict, kept: int, harmless: tuple | None) -> None:
        """What the thief and the innocent liar say, at first and if somebody holds another statement against them."""
        gives, others = self.lies["gives in"], [npc_id for npc_id in work if npc_id != thief]
        admits, excuse, named = draw_many(self.seed, thief, "theft: story", day, 3)
        excuse = int(excuse * len(HARMLESS))
        rows = [(theft, thief, taken, claimed, None, None, None, int(admits < gives["thief"]), excuse,
                 others[int(named * len(others))] if excuse == TALK else None)]
        if harmless:
            npc_id, quarter, reason, source, other = harmless
            room, admits = draw_many(self.seed, npc_id, "theft: story", day, 2)
            rows.append((theft, npc_id, quarter, self._claims(work[npc_id], kept, room), reason, source, other, int(admits < gives["harmless"]), reason, other))
        self.conn.executemany("INSERT INTO theft_story VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)

    def _stores(self, theft: int, thief: int, day: int, paths: dict, kept: int, owner: int | None) -> None:
        """Somebody innocent may be seen putting something of their own away, as a thief may be after taking something."""
        found = []
        for npc_id, path in paths.items():
            does, when, which = draw_many(self.seed, npc_id, "theft: stores", day, 3)
            if npc_id == thief or does >= self.rules["stores"]:
                continue
            quarter = 1 + int(when * 3)
            there = [other for other, its in paths.items() if other not in (npc_id, owner) and its[quarter] == path[quarter]]
            if there and path[quarter] not in (kept, OUTSIDE):
                found.append((does, npc_id, there[int(which * len(there))], quarter, path[quarter]))
        if found:
            self.conn.execute("INSERT INTO theft_stored VALUES (?, ?, ?, ?, ?)", (theft, *min(found)[1:]))

    def _path(self, npc_id: int, place: int, day: int, work: str) -> list[int]:
        """Where their own work takes them in the four quarters."""
        weights = [(PARTS.index(part), weight) for part, weight in self.rules["parts"][work].items()]
        rolls, path = draw_many(self.seed, npc_id, "theft hour: parts", day, 8), []
        for quarter in range(4):
            stays = path and rolls[2 * quarter] < self.rules["stays"]
            path.append(path[-1] if stays else _pick(weights, rolls[2 * quarter + 1]))
        return path

    def _thing(self, place: int, staff: list[int], work: dict, paths: dict, busy: set, who: int, reason: str,
               against: int | None, rolls: list[float]) -> tuple | None:
        """(what, an item or money, whose, the part it is kept in, the quarter in which it is left alone). It fits the reason: a
        grudge points to what is that person's, a refused promotion to what is the workplace's, need to money or to what can be
        sold, which is every item that does not say otherwise."""
        here, choice = self.kinds.kinds[place], ([], [])
        for name, thing in self.rules["things"].items():
            if here not in thing.get("only", (here,)) or reason in ("post ending", "job lost at home") and not thing.get("sells", True):
                continue
            owners, whose = [None], thing["whose"]
            if whose != "the place":  # "anybody", one occupation or several
                fits = (whose,) if isinstance(whose, str) else whose
                owners = [npc_id for npc_id in staff if npc_id != who and ("anybody" in fits or work[npc_id] in fits)]
            if reason == "resentment":
                owners = [npc_id for npc_id in owners if npc_id == against]
            if reason == "not promoted":
                owners = [npc_id for npc_id in owners if npc_id is None]
            kept = PARTS.index(thing["kept"])
            alone = [quarter for quarter in range(4) if (who, quarter) not in busy
                     and not any(paths[npc_id][quarter] == kept for npc_id in staff if npc_id != who)]
            if owners and alone:
                choice[KINDS.index(thing["kind"])].append(((THINGS.index(name), owners, kept, alone), thing["weight"]))
        if not any(choice):
            return None
        kind = MONEY if not choice[0] or choice[MONEY] and rolls[7] < self.rules["money"] else 0
        thing, owners, kept, alone = _pick(choice[kind], rolls[0])
        return thing, kind, owners[int(rolls[1] * len(owners))], kept, alone[int(rolls[2] * len(alone))]

    def _talks(self, npc_id: int, thief: int, which: int, day: int, staff: list[int], liar: int | None = None) -> int:
        """Whether they will tell what they saw, and if not, why (TALKS). A private talk with the innocent `liar` keeps nobody
        quiet: that one lies instead, and the other says where they were but not what it was about."""
        end, met = (day + 1) * DAY, self._met(npc_id, day)
        keeps, likes = draw_many(self.seed, npc_id, f"theft: talks:{thief}", which, 2)
        if any(other in staff and other != liar and not seen and day * DAY <= at < end for _, at, other, _, seen in met):
            return 2
        if (likes < self.rules["liking_keeps_quiet"] and any(other == thief and at < end for _, at, other, _, _ in met)
                and self._felt(npc_id, thief, end, met)[1] >= self.rules["likes_from"]):
            return 1
        return 0 if keeps < self.rules["tells"] else 3

    # What becomes of the thing

    def _hides(self, theft: int, day: int, paths: dict, who: int, which: int, taken: int, kept: int, kind: int,
               owner: int | None) -> None:
        rolls, rules = draw_many(self.seed, who, "theft: after", which, 8), self.rules
        fates = [(FATES.index(what), weight) for what, weight in rules["fate"].items() if kind != MONEY or what != "sold"]
        fate, part, witness = _pick(fates, rolls[0]), None, None
        if fate == HIDDEN:
            part = paths[who][taken + 1] if taken < 3 else kept
            if part in (kept, OUTSIDE):
                fate, part = HOME, None  # there was no moment for it
            else:
                there = [npc_id for npc_id, path in paths.items() if npc_id != who and path[taken + 1] == part
                         and not (self.every and npc_id == owner)]  # the owner would have said so at once
                if there and rolls[1] < rules["seen_hiding"]:
                    witness = there[int(rolls[2] * len(there))]
        self.conn.execute("INSERT INTO theft_fate VALUES (?, 0, ?, ?, ?, NULL, ?)",
                          (theft, day, min(fate, HOME), part, witness))
        if fate == SOLD:
            self._plan(day + 2 + int(rolls[3] * 13), _SELL, theft)
        if fate == BACK:
            self._plan(day + 1 + int(rolls[3] * 7), _BACK, theft)
        noticed = rules["noticed"]
        if rolls[4] < noticed["next day"]:
            self._plan(day + 1, _NOTICE, theft)
        elif rolls[4] < noticed["next day"] + noticed["within a week"]:
            self._plan(day + 2 + int(rolls[5] * 6), _NOTICE, theft)

    def _onlookers(self, there: list[int], thief: int, owner: int | None) -> list[int]:
        """Whoever may see it later with its buyer. Its owner would not just have looked on."""
        return [npc_id for npc_id in there if npc_id != thief and not (self.rules.get("owner_tells") and npc_id == owner)]

    def _returns(self, theft: int, place: int, thief: int, day: int) -> bool:
        """The thief puts it back in an hour of work in which they are alone for a quarter where it was kept, if the day has one.
        Everybody on duty in that hour is saved with it."""
        find = self.conn.execute
        if find("SELECT 1 FROM theft WHERE day = ? AND workplace_id = ?", (day, place)).fetchone():
            return False  # where people were on that day is settled already, for another hour
        near = Near(self.conn, self.seed, (day + 1) * DAY, self.kinds, place, day)
        hours = self._hours(near, place, day, thief)
        kept, = find("SELECT kept FROM theft WHERE id = ?", (theft,)).fetchone()
        which, when = draw_many(self.seed, thief, "theft: returns", day, 2)
        turn = int(which * len(hours))
        for hour, staff in hours[turn:] + hours[:turn]:
            _, paths, busy = self._where(near, day, place, hour, staff)
            there = [{npc_id for npc_id in staff if npc_id != thief and paths[npc_id][quarter] == kept} for quarter in range(4)]
            alone = [quarter for quarter in range(4) if not there[quarter] and (thief, quarter) not in busy]
            if not alone:
                continue
            quarter = alone[int(when * len(alone))]
            paths[thief][quarter] = kept
            gone = max((hour + at for at in range(quarter) if there[at]), default=hour - 1)
            back = min((hour + at for at in range(quarter + 1, 4) if there[at]), default=hour + 4)
            before = dict(find("SELECT npc_id, talks FROM theft_there WHERE theft_id = ?", (theft,)))
            find("INSERT INTO theft_return VALUES (?, ?, ?, ?, ?, ?)", (theft, day, hour, quarter, gone, back))
            self.conn.executemany("INSERT INTO theft_return_there VALUES (?, ?, ?, ?, ?, ?, ?)", [
                (theft, npc_id, *paths[npc_id], LEAVES_OUT if npc_id == thief else self._remembers(npc_id, theft, before.get(npc_id))) for npc_id in staff])
            return True
        return False

    def _remembers(self, npc_id: int, theft: int, talks: int | None) -> int:
        """What an innocent person tells of the hour in which it came back. `talks`: of the hour of the theft, if they were there."""
        says, leaves = draw_many(self.seed, npc_id, "theft: remembers", theft, 2)
        if talks or talks is None and says >= self.rules["tells"]:
            return SAYS_NOTHING
        return LEAVES_OUT if leaves < self.rules["returns"]["leaves out"] else 0

    def _plan(self, day: int, what: int, theft: int) -> None:
        if day < self.over:
            self.due[day].append((what, theft))
        else:
            self.conn.execute("INSERT INTO theft_due VALUES (?, ?, ?)", (day, what, theft))

    def _comes(self, day: int, what: int, theft: int) -> None:
        find, end = self.conn.execute, (day + 1) * DAY
        place, thief, then, owner = find("SELECT workplace_id, thief_id, day, owner_id FROM theft WHERE id = ?", (theft,)).fetchone()
        gone, = find("SELECT death_time FROM npc WHERE id = ?", (thief,)).fetchone()
        if what == _NOTICE:
            closing, = find("SELECT closing_at FROM workplace WHERE id = ?", (place,)).fetchone()
            back = find("SELECT 1 FROM theft_fate WHERE theft_id = ? AND what = ?", (theft, BACK)).fetchone()
            if not back and (closing is None or closing > day * DAY):
                find("UPDATE theft SET noticed = ? WHERE id = ?", (day, theft))
            return
        if gone is not None and gone < end:
            return
        if what == _BACK:
            if not self.lies or self._returns(theft, place, thief, day):
                find("INSERT INTO theft_fate VALUES (?, 1, ?, ?, NULL, NULL, NULL)", (theft, day, BACK))
            elif day < then + self.rules["returns"]["within"]:
                self._plan(day + 1, _BACK, theft)  # no moment for it that day. In the end they keep it
            return
        there = [npc_id for npc_id, in find("SELECT npc_id FROM theft_there WHERE theft_id = ?", (theft,))]
        known = sorted({other for _, at, other, _, _ in self._met(thief, day) if at < end and other not in there})
        buyers = []
        for other in known:
            born, died, same_home = find(
                "SELECT n.birth_time, n.death_time, n.household_id = t.household_id FROM npc n, npc t WHERE n.id = ? AND t.id = ?",
                (other, thief)).fetchone()
            if (calendar.age(born, day * DAY) >= GROWN and (died is None or died >= end) and not same_home and not find(
                    "SELECT 1 FROM job WHERE npc_id = ? AND workplace_id = ? AND started < ? AND (ended IS NULL OR ended >= ?)",
                    (other, place, end, then * DAY)).fetchone()):
                buyers.append(other)
        if buyers:  # or else they keep it
            who, saw, which = draw_many(self.seed, thief, "theft: sold", theft, 3)
            others = self._onlookers(there, thief, owner)
            find("INSERT INTO theft_fate VALUES (?, 1, ?, ?, NULL, ?, ?)", (
                theft, day, SOLD, buyers[int(who * len(buyers))],
                others[int(which * len(others))] if saw < self.rules["seen_with_buyer"] else None))
