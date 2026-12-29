"""A small prepared town, so each hiring case can say exactly who is who."""
import collections
import dataclasses

from origin.config import default_config
from origin.engine import calendar, education, scheduler, workplaces
from origin.engine.clock import DAY, YEAR
from origin.engine.hiring import CLOSING, LEAVING, SEEKING
from origin.store.db import create_save
from origin.store.people import add_household, add_region
from origin.store.work import LOOKING, PUT, WORKING
from tests.helpers import same_numbers

QUIET = 10**12  # an average wait so long that nobody's own initiative interferes
BASE = default_config()
CLERK, COOK, NURSE, ELECTRICIAN, PHYSICIAN, SOFTWARE, TEACHER = 34, 35, 2, 15, 1, 30, 5


def rules(*, reference=False, **work):
    """Quiet timers, and only the work rules a case changes."""
    return dataclasses.replace(
        BASE, hiring_reference=reference, age_rates=(), initiative_mean_seconds=QUIET,
        initiative_longest_mean_seconds=QUIET, chance_mean_seconds=QUIET,
        work=BASE.work | work)


class Town:
    def __init__(self, path, config, seed=1):
        self.config = config
        self.store = create_save(path, seed=seed, cap=500, scheduling="event", config=config)
        same_numbers(self.store)
        self.store.tally = collections.Counter()
        self.near, self.far = add_region(self.store, "Near"), add_region(self.store, "Far")
        self.posts = 0
        with self.store.transaction():
            for place, region in ((1, self.near), (2, self.near), (3, self.far)):
                self.store.conn.execute("INSERT INTO workplace VALUES (?, ?, 'Business', ?, NULL)",
                                        (place, region, f"Employer {place}"))

    def put(self, table, *row):
        with self.store.transaction():
            self.store.conn.execute(PUT[table], row)

    def person(self, *, sex="f", skills=(), region=None, household=None, state=None, ambition=0.5,
               beliefs=(50, 0) * 5, aspirations=(), age=30, means=3, born=None):
        """skills: (occupation, taught, seconds worked, qualified)."""
        from origin.engine import lifecycle
        region = region or self.near
        number = self.store.conn.execute("SELECT COUNT(*) FROM npc").fetchone()[0]
        household = household or add_household(self.store, region)
        npc_id, = lifecycle.create_person(
            self.store, command_key=f"town:{number}",
            birth_time=self.store.sim_time - age * YEAR if born is None else born,
            sex=sex, region_id=region, household_id=household, traits=(1, 2, 3),
            config=self.config).entity_ids
        with self.store.transaction():
            execute = self.store.conn.execute
            columns = [row[1] for row in execute("PRAGMA table_info(psychology)")]
            execute(f"INSERT INTO psychology VALUES ({', '.join('?' * len(columns))})",
                    [{"npc_id": npc_id, "ambition": ambition}.get(name, 0.5) for name in columns])
            execute(f"INSERT INTO belief VALUES ({', '.join('?' * 11)})", (npc_id, *beliefs))
            execute("INSERT OR IGNORE INTO household_means VALUES (?, ?, 0, 'test')",
                    (household, means))
            for skill in skills:
                execute(PUT["proficiency"], (npc_id, *skill))
            for at, (entry, target, importance) in enumerate(aspirations, 1):
                execute("INSERT INTO aspiration VALUES (?, ?, ?, ?, 'active', ?, 50, 0, 'test')",
                        (npc_id, at, entry, target, importance))
        if state == LOOKING:
            self.look(npc_id)
        elif state:
            self.put("worker", npc_id, state, self.store.sim_time, None, None)
        return npc_id

    def look(self, npc_id, after=DAY):
        """Looking for work, with the next look `after` seconds from now."""
        now = self.store.sim_time
        self.put("worker", npc_id, LOOKING, now, None, None)
        self.put("search", npc_id, now, None, None)
        self.queue(after, SEEKING, "seek", npc_id)

    def queue(self, after, priority, kind, subject, payload=None):
        with self.store.transaction():
            scheduler.schedule(self.store, due_time=self.store.sim_time + after,
                               priority=priority, kind=kind, subject_id=subject, payload=payload)

    def post(self, occupation=CLERK, *, grade=0, workplace=1, holder=None, closes=None,
             since=None):
        """Held, or advertised until `closes` seconds from now, or empty with no notice."""
        self.posts += 1
        now = self.store.sim_time
        started = now - YEAR // 2 if since is None else since
        self.put("post", self.posts, workplace, occupation, grade, holder, int(bool(closes)), None,
                 started if holder or since is not None else now, None, None)
        if holder:
            self.put("job", holder, started, workplace, self.posts, occupation, grade,
                     None, None, None, None)
            self.put("worker", holder, WORKING, started, None, None)
        if closes:
            self.put("vacancy", self.posts, self.posts, 1, now - DAY, now + closes, 0, None, None,
                     None, None)
            self.queue(closes, CLOSING, "vacancy_close", self.posts)
        return self.posts

    def advance(self, days):
        scheduler.advance(self.store, self.config, self.store.sim_time + int(days * DAY))

    def rows(self, sql, *values):
        return self.store.conn.execute(sql, values).fetchall()

    def one(self, sql, *values):
        return self.store.conn.execute(sql, values).fetchone()

    def course(self, occupation, places):
        """A course people here can take, with the yearly choice of who gets a place."""
        with self.store.transaction():
            self.store.conn.execute("INSERT INTO course VALUES (?, ?, ?)",
                                    (self.near, occupation, places))
            if not self.one("SELECT 1 FROM queue WHERE kind = 'intake'"):
                scheduler.schedule(self.store, due_time=education.intake_day(2026) * DAY,
                                   priority=LEAVING, kind="intake", subject_id=self.near)

    def pupil(self, who, since):
        """At school since September of `since`, with the next summer it may end waiting."""
        self.put("education", who, calendar.first_day(since) * DAY, 0, None, None)
        self.queue(calendar.last_day(max(2026, since + 10)) * DAY, LEAVING, "school_year", who)

    def announce_closure(self, workplace):
        """This workplace's next review, tomorrow, is the one at which it closes."""
        from origin.bench.jobs import change_rules
        self.trade()
        change_rules(self.store, demand=BASE.work["demand"] | {"closing": 2.0})
        self.store.conn.execute("UPDATE queue SET due_time = ? WHERE subject_id != ?"
                                " AND kind = 'workplace_review'", (QUIET, workplace))
        self.advance(1)

    def trade(self, first=DAY):
        """From here on, workplaces follow the ages of the people here. The first review of each
        is `first` seconds away."""
        with self.store.transaction():
            workplaces.begin(self.store, self.config.work)
            self.store.conn.execute("UPDATE queue SET due_time = ? WHERE kind = 'workplace_review'",
                                    (self.store.sim_time + first,))
