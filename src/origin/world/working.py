"""Workplaces and working lives for a new world, written in bulk.

The test region and the benchmark population use the same code, so a timing is never of
simpler lives than a real world has. Everything is keyed to the person or the place.
"""
import math

from origin.config import Config
from origin.engine import aspirations, beliefs, calendar, education, places, scheduler, shifts, workplaces
from origin.engine.clock import DAY, YEAR
from origin.engine.hiring import CLOSING, LEAVING, SEEKING, STARTING
from origin.engine.job_rules import RETIRES_FROM, held_grade, next_offer
from origin.engine.occupations import OCCUPATIONS, TRAINED, pay
from origin.engine.rng import draw, draw_int
from origin.store.db import Store
from origin.store.work import GAVE_UP, HIRED, LOOKING, OUT, PUT, RETIRED, WHY_CODE, WORKING
from origin.world import lives
from origin.world import places as towns

_STATE = {"working": WORKING, "looking": LOOKING, "out": OUT, "retired": RETIRED}
_RESULT = {"hired": HIRED, "stopped": GAVE_UP}
_KIND = {"Healthcare": "Clinic", "Education": "School", "Government": "Office",
         "Law": "Law office", "Public safety": "Station", "Business": "Trading",
         "Skilled trades": "Workshop", "Agriculture": "Farm", "Transportation": "Depot",
         "Hospitality": "Kitchen", "Facilities": "Services", "Social services": "Care office",
         "Technology": "Software"}
_PEOPLE_EACH = 15       # people working at an average workplace
_ENTRY_SHARE = 0.11     # of all jobs, for each occupation that needs no training
_EMPLOYED = 0.38        # of everyone living


CLERK = next(o.id for o in OCCUPATIONS.values() if o.name == "Office clerk")


_AT_ONCE = 10_000  # people whose records are written in one go


class Economy:
    """Workplaces first, then lives, then the posts the living hold, then empty posts.

    With `spots` (J2a) those first workplaces only say in which town somebody worked, and are not saved. Everybody
    gets a real place once all lives are known: see places.py."""

    def __init__(self, store: Store, config: Config,
                 settlements: list[tuple[int, int, str, int, tuple]],
                 spots: list[tuple[int, towns.Spot]] | None = None):
        """settlements: (region id, reach, name, people, sectors found there). spots: (region id, what is there)."""
        self.store, self.seed, self.rules = store, store.seed, config.work
        self.group_of: dict[int, int] = {}
        self.workplaces: list[tuple] = []
        by_trade: dict[tuple[int, int], list[int]] = {}
        reach: dict[int, list[tuple[int, float]]] = {}
        groups: dict[int, list[tuple[int, float]]] = {}
        trained = sum(o.weight for o in OCCUPATIONS.values())
        for region, group, name, people, sectors in settlements:
            self.group_of[region] = group
            groups.setdefault(group, []).append((region, people))
            reach[region] = groups[group]
            for sector in sectors:
                # somebody sits at a clinic's reception (J1)
                desks = [CLERK] if sector == "Healthcare" and self.rules.get("schedules") else []
                works = [o for o in OCCUPATIONS.values() if o.sector == sector]
                share = sum(_ENTRY_SHARE if not o.training
                            else (1 - 5 * _ENTRY_SHARE) * o.weight / trained for o in works)
                count = max(1, round(people * _EMPLOYED * share / _PEOPLE_EACH))
                for number in range(1, count + 1):
                    self.workplaces.append((len(self.workplaces) + 1, region, sector,
                                            f"{name} {_KIND[sector]} {number}", None))
                    for occupation in [o.id for o in works] + desks:
                        by_trade.setdefault((region, occupation), []).append(self.workplaces[-1][0])
        self.places = lives.Places(reach, by_trade)
        self.posts: list[tuple] = []
        self.placing = None
        if spots is not None:
            self.town_of = {row[0]: row[1] for row in self.workplaces}
            self.known: list[tuple] = []  # (id, birth time, settlement, life) of everybody so far
            self.empty: list[tuple] = []  # (workplace, occupation, grade, since when it is advertised)
            self._open(spots, {region: (group, name) for region, group, name, *_ in settlements})
        store.conn.executemany("INSERT INTO workplace VALUES (?, ?, ?, ?, ?)", self.workplaces)
        if spots is not None:
            for place, (region, spot) in enumerate(spots, 1):
                store.conn.execute("INSERT INTO property VALUES (?, ?)", (place, region))
                places.put(store.conn, place, spot.kind, place,
                           places.owner(self.rules["places"], self.seed, place, spot.kind))

    def _open(self, spots: list[tuple[int, towns.Spot]], reach: dict[int, tuple[int, str]]) -> None:
        """The real places, with their names."""
        rules, public, used = self.rules["places"], {spot.name for _, spot in spots}, {}
        self.workplaces = []
        for place, (region, spot) in enumerate(spots, 1):
            county, town = reach[region]
            taken = used.setdefault(county, set(public))
            name = spot.name or places.name(rules, self.seed, place, spot.kind, town, taken)
            taken.add(name)
            self.workplaces.append((place, region, rules["kinds"][spot.kind]["sector"], name, None))
        self.placing = towns.Placing(self.seed, dict(enumerate(spots, 1)), reach, towns.read())

    def settle(self, people: list[tuple[int, int, int]]) -> None:
        """people: (id, birth time, settlement). Their whole past, in one go."""
        lived = [(npc_id, birth, home, lives.live(self.seed, npc_id, birth // DAY, home, self.places, self.rules))
                 for npc_id, birth, home in people]
        if self.placing:
            self.known += lived
        else:
            self._write(lived)

    def _place(self) -> None:
        """A real place for every post, held or empty, and for every job from before."""
        present, posts, by_town = [], [], {}
        for npc_id, _, home, life in self.known:
            if life.jobs and (job := life.jobs[-1]).end is None:
                town = self.town_of[job.workplace]
                present.append(job)
                posts.append(towns.Post(town, job.occupation, npc_id, home, npc_id))
                by_town.setdefault(town, []).append((job.occupation, self._asks(job)))
        empty = []
        for town in sorted(by_town):
            for (occupation, grade), opened in self._stand_empty(town, by_town[town]):
                empty.append((occupation, grade, opened))
                posts.append(towns.Post(town, occupation, None, None, -len(empty)))
        found = self.placing.posts(posts)
        self.empty = [(place, *row) for place, row in zip(found[len(present):], empty, strict=True)]
        for job, place in zip(present, found):
            job.workplace = place
        for npc_id, _, _, life in self.known:
            following = None
            for number, job in reversed(list(enumerate(life.jobs))):
                if job.end is not None:
                    job.workplace = self.placing.earlier(npc_id, number, self.town_of[job.workplace], job.occupation, following)
                following = job.workplace

    @staticmethod
    def _asks(job: lives.Job) -> int:
        """A post asks for what its holder was hired at, or for the senior grade."""
        return 2 if job.senior is not None else job.grade

    def _stand_empty(self, town: int, here: list) -> list[tuple]:
        """(one of the held posts in this town that an empty one is like, since when it is advertised)"""
        return [(here[draw_int(self.seed, town, "empty post", number, len(here))],
                 -draw_int(self.seed, town, "empty since", number, self.rules["open_days"] * DAY))
                for number in range(round(self.rules["empty_posts"] * len(here)))]

    def _write(self, lived: list[tuple]) -> None:
        rows: dict[str, list] = {name: [] for name in (
            "job", "education", "retirement", "search", "worker", "proficiency", "belief",
            "aspiration", "post", "applicant")}
        queued = []
        for npc_id, birth, home, life in lived:
            self._record(npc_id, life, rows, queued)
            self._next(npc_id, birth, home, life, rows, queued)
            age = -birth / YEAR
            thirteenth = calendar.add_years(birth, beliefs.FROM_AGE)
            if thirteenth <= 0:
                rows["belief"].append((npc_id, *self._beliefs(npc_id, life)))
            else:
                queued.append((thirteenth, scheduler.CIRCUMSTANCE, beliefs.FORM, npc_id))
            if age >= self.rules["aspiration_mix"][0][0]:
                rows["aspiration"] += self._aspirations(npc_id, birth, life)
        many = self.store.conn.executemany
        many(PUT["post"], rows["post"])
        for table in ("job", "retirement", "search", "worker", "proficiency"):
            many(PUT[table], sorted(rows[table]))
        many("INSERT INTO education VALUES (?, ?, ?, ?, ?)", rows["education"])
        many("INSERT INTO applicant VALUES (?, ?, ?, NULL, NULL)", rows["applicant"])
        many(beliefs.PUT, rows["belief"])
        many(f"INSERT INTO aspiration VALUES ({', '.join('?' * 9)})", rows["aspiration"])
        scheduler.schedule_many(self.store, queued)

    def _next(self, npc_id: int, birth: int, home: int, life: lives.Life, rows: dict,
              queued: list) -> None:
        """What is already dated for someone: school, training, or thinking of retiring."""
        def on(day: int, priority: int, kind: str) -> None:
            if day > 0:
                queued.append((day * DAY, priority, kind, npc_id))

        if life.school_start is None:
            on(calendar.first_day(calendar.school_begins(calendar.to_date(birth))), STARTING,
               "school_start")
        elif life.school_end is None:
            began = calendar.to_date(life.school_start * DAY).year
            on(education.high_school_day(began), STARTING, "high_school_start")
            on(next(day for years, _ in self.rules["school_leave"]
                    if (day := calendar.last_day(began + years)) > 0), LEAVING, "school_year")
        elif life.state == "waiting":
            rows["applicant"].append((npc_id, self.group_of[home], calendar.EPOCH.year))
        elif life.state == "training":
            occupation, start, *_ = life.training
            end = calendar.last_day(calendar.to_date(start * DAY).year
                                    + OCCUPATIONS[occupation].training)
            on(education.doubt_day(self.seed, npc_id, start, end), LEAVING, "training_doubt")
            on(end, LEAVING, "training_end")
        age = calendar.age(birth, 0)
        if age >= RETIRES_FROM and life.state != "retired":
            queued.append((calendar.add_years(birth, age + 1), scheduler.CIRCUMSTANCE, "retire",
                           npc_id))

    def _courses(self) -> None:
        """Every kind of training with work for it within reach, with places for 1.2 times what
        the last ten generated years took in on average. Never fewer than one, and never changed."""
        conn, taken = self.store.conn, {}
        for reach, occupation, number in conn.execute(
                "SELECT COALESCE(r.parent_id, r.id), e.occupation, COUNT(*) FROM education e"
                " JOIN npc n ON n.id = e.npc_id JOIN region r ON r.id = n.region_id"
                " WHERE e.occupation > 0 AND e.started >= ? GROUP BY 1, 2", (-10 * YEAR,)):
            taken[reach, occupation] = number
        homes = {group: home for home, group in self.group_of.items()}
        conn.executemany("INSERT INTO course VALUES (?, ?, ?)", [
            (group, occupation, max(1, math.ceil(round(
                self.rules["training_places"] * taken.get((group, occupation), 0) / 10, 6))))
            for group, home in sorted(homes.items()) for occupation in TRAINED
            if self.places.settlements(home, occupation)])
        scheduler.schedule_many(self.store, [
            (education.intake_day(calendar.EPOCH.year) * DAY, LEAVING, "intake", group)
            for group in sorted(homes)])

    def _record(self, npc_id: int, life: lives.Life, rows: dict, queued: list) -> None:
        def at(day):
            return None if day is None else day * DAY

        if life.school_start is None:
            return
        rows["education"].append((npc_id, at(life.school_start), 0, at(life.school_end),
                                  None if life.school_end is None else int(life.graduated)))
        skills: dict[int, list] = {}
        if life.training:
            occupation, start, end, completed = life.training
            rows["education"].append((npc_id, at(start), occupation, at(end),
                                      None if end is None else int(completed)))
            if end is not None:
                skills[occupation] = [lives.taught(life), 0, int(completed)]
        present = None
        for job in life.jobs:
            post = None
            if job.end is None:
                post = len(self.posts) + 1
                present = (post, job.workplace, job.occupation, self._asks(job), npc_id, 0, None,
                           at(job.start), None, None)
                self.posts.append(present)
                rows["post"].append(present)
            rows["job"].append((
                npc_id, at(job.start), job.workplace, post, job.occupation, job.grade,
                at(job.experienced), at(job.senior), at(job.end),
                WHY_CODE[job.why] if job.end is not None else None))
            skill = skills.setdefault(job.occupation, [0, 0, 0])
            if job.end is not None:
                skill[1] += at(job.end - job.start)
        if present and not (job.grade or job.experienced is not None or job.senior is not None):
            worked = skills[job.occupation][1] - at(job.start)
            queued.append((next_offer(worked, 0), scheduler.CIRCUMSTANCE, "promotion", npc_id))
        rows["proficiency"] += [(npc_id, occupation, *skill)
                                for occupation, skill in skills.items()]
        rows["search"] += [(npc_id, at(start), at(end), result and _RESULT[result])
                           for start, end, result in life.searches]
        rows["retirement"] += [(npc_id, at(day)) for day in sorted(set(life.retired))]
        if life.state in _STATE:
            rows["worker"].append((npc_id, _STATE[life.state], at(life.since), None, None))
        if life.state == "looking":
            first = 1 + draw_int(self.seed, npc_id, "first look", 0, self.rules["look_days"] * DAY)
            queued.append((first, SEEKING, "seek", npc_id))

    def _beliefs(self, npc_id: int, life: lives.Life) -> list[int]:
        """Drawn for the individual and moved a little by what they lived through. Never
        inferred from identity or settlement."""
        values = beliefs.drawn(self.seed, npc_id)

        def move(topic: int, by: int) -> None:
            values[2 * topic] = max(0, min(100, values[2 * topic] + by))

        lost = sum(job.why == "lost" for job in life.jobs)
        move(0, -5 * min(3, lost))                      # work: a living, or worth doing
        if life.training and life.training[2] is not None:
            move(1, 10 if life.training[3] else -10)    # learning: whether training pays off
        move(2, -5 * min(3, lost))                      # risk: keep what is safe
        return values

    def _aspirations(self, npc_id: int, birth: int, life: lives.Life) -> list[tuple]:
        """Zero to five still held, with a date of forming and no invented origin."""
        shares, roll = None, draw(self.seed, npc_id, "aspirations", 0)
        age = calendar.age(birth, 0)
        for from_age, row in self.rules["aspiration_mix"]:
            if age >= from_age:
                shares = row
        count = 0
        while count < len(shares) - 1 and roll >= shares[count]:
            roll -= shares[count]
            count += 1
        found, held = [], set()
        attempt = 0
        while len(found) < count and attempt < 40:
            attempt += 1
            pick = [draw(self.seed, npc_id, f"aspiration:{part}", attempt) for part in range(5)]
            entry, target = 1 + int(pick[0] * len(aspirations.NAMES)), 0
            if entry == aspirations.MASTER:
                known = [job.occupation for job in life.jobs]
                if life.training:
                    known.append(life.training[0])
                target = known[int(pick[1] * len(known))] if known and pick[4] < 0.8 else (
                    1 + int(pick[1] * len(OCCUPATIONS)))
            youngest = calendar.add_years(birth, self.rules["aspiration_mix"][0][0])
            formed = -DAY * (1 + int(pick[1] * min(10 * 365, (0 - youngest) // DAY)))
            origin = "not recorded"
            if entry == aspirations.ADVERSITY:
                losses = [job.end for job in life.jobs if job.why == "lost"]
                if not losses:
                    continue  # no recorded hardship to overcome
                formed, origin = losses[-1] * DAY, "job loss"
            formed = self._still_ahead(entry, target, formed, life)
            if formed is None or (entry, target) in held:
                continue
            held.add((entry, target))
            found.append((npc_id, len(found) + 1, entry, target, "active",
                          int(pick[2] * 101), int(pick[3] * 101), formed, origin))
        return found

    def _still_ahead(self, entry: int, target: int, formed: int, life: lives.Life) -> int | None:
        """The date of forming, or None if its result would stand by now (ASP-20)."""
        def spent(test) -> int:
            return sum((0 if j.end is None else j.end * DAY) - max(formed, j.start * DAY)
                       for j in life.jobs if test(j) and (j.end is None or j.end * DAY > formed))

        present = life.jobs[-1] if life.jobs and life.jobs[-1].end is None else None
        if entry == aspirations.MASTER and spent(lambda j: j.occupation == target) >= 3 * YEAR:
            return -DAY * 30 if formed < -DAY * 30 else formed
        if entry in (aspirations.RECOGNITION, aspirations.LEAD) and present and (
                present.senior is not None or present.grade == 2):
            return None
        return formed

    def finish(self) -> None:
        """Household means, and posts that stand empty with their notices already out."""
        if self.placing:
            self._place()
            for first in range(0, len(self.known), _AT_ONCE):
                self._write(self.known[first:first + _AT_ONCE])
            self.known = []
        conn, rules = self.store.conn, self.rules
        wages: dict[int, int] = {}
        for household, *job in conn.execute(
                "SELECT n.household_id, j.* FROM job j JOIN npc n ON n.id = j.npc_id"
                " WHERE j.ended IS NULL"):
            wages[household] = wages.get(household, 0) + 2 * pay(job[4], held_grade(job))
        for household, in conn.execute(
                "SELECT n.household_id FROM worker w JOIN npc n ON n.id = w.npc_id"
                " WHERE w.state = ?", (RETIRED,)):
            wages[household] = wages.get(household, 0) + 2
        conn.executemany(
            "INSERT INTO household_means VALUES (?, ?, 0, 'initialization')",
            [(household, max(1, min(5, 1 + round(1.6 * wages.get(household, 0) / (size + 1)))))
             for household, size in conn.execute(
                "SELECT household_id, COUNT(*) FROM npc WHERE death_time IS NULL"
                " GROUP BY household_id ORDER BY household_id").fetchall()])
        held, vacancies, closing = list(self.posts), [], []

        def advertise(like: tuple, opened: int) -> None:
            """An empty post like this one, with its notice out."""
            self.posts.append((len(self.posts) + 1, *like[1:4], None, 1, None, opened, None, None))
            closes = opened + rules["open_days"] * DAY
            vacancies.append((len(vacancies) + 1, len(self.posts), 1, opened, closes, 0, None, None,
                              None, None))
            closing.append((closes, CLOSING, "vacancy_close", len(vacancies)))

        by_place: dict[int, list] = {}
        place_of = {row[0]: row[1] for row in self.workplaces}
        for post in held:
            by_place.setdefault(place_of[post[1]], []).append(post)
        if self.placing:
            for place, occupation, grade, opened in self.empty:
                advertise((None, place, occupation, grade), opened)
            by_place = {}  # by town, so it says nothing about the starting posts of a place
        for place in sorted(by_place):
            for like, opened in self._stand_empty(place, by_place[place]):
                advertise(like, opened)
        conn.executemany(PUT["post"], self.posts[len(held):])
        if rules.get("schedules"):
            shifts.assign(conn, rules["schedules"])
            before = len(self.posts)
            for place, occupation, lacking in shifts.short_of(conn, rules["schedules"]):
                alike = [post for post in by_place.get(place, ()) if post[2] == occupation]
                for number in range(lacking):
                    like = alike[draw_int(self.seed, place, "starting post", number, len(alike))] if alike else (
                        None, place, occupation, 0)
                    advertise(like, -draw_int(self.seed, place, "starting post since", number,
                                              rules["open_days"] * DAY))
            conn.executemany(PUT["post"], self.posts[before:])
        conn.executemany(PUT["vacancy"], vacancies)
        scheduler.schedule_many(self.store, closing)
        self._courses()
        workplaces.begin(self.store, rules)

