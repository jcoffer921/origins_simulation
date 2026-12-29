"""Python's side of the Rust part (rust/): every read and write of the save, and the calendar.

world.rs works through a page and calls `Helper` for what it needs. A birth, death or other
command comes back here and runs as before. Everything happens inside the page's transaction, so
an error on either side leaves the save as it was before the page.
"""
import functools
import json

from origin.engine import (
    aspirations, beliefs, calendar, changed, education, hiring, job_rules, processes, versions,
    workplaces)
from origin.engine.changed import Changed
from origin.engine.desk import _PERSON, _VACANCY
from origin.engine.occupations import GRADE_YEARS, OCCUPATIONS
from origin.engine.page import last_id, set_last_id
from origin.store import work
from origin.store.db import RULES_VERSION

_BATCH = 500
_READS = (
    "SELECT * FROM proficiency WHERE npc_id IN ({0})",
    "SELECT npc_id, number, entry, target, importance, commitment FROM aspiration"
    " WHERE status = 'active' AND npc_id IN ({0}) ORDER BY npc_id, number",
    "SELECT j.npc_id, j.started, j.workplace_id, j.post_id, j.occupation, j.grade,"
    " j.experienced_at, j.senior_at, w.region_id FROM job j JOIN workplace w"
    " ON w.id = j.workplace_id WHERE j.ended IS NULL AND j.npc_id IN ({0})",
    "SELECT npc_id, started FROM search WHERE ended IS NULL AND npc_id IN ({0})", _PERSON)
_ALL = (None, *OCCUPATIONS.values())
_KINDS = ("chance", "initiative")


@functools.cache
def _reads(count: int) -> list[str]:
    """What it takes to load `count` people. Most are loaded one at a time, so the text is kept."""
    return [text.format(", ".join("?" * count)) for text in _READS]


class Settings:
    """What Rules in world.rs asks for."""

    def __init__(self, config):
        w = config.work
        pairs = lambda rows: [tuple(row) for row in rows]  # noqa: E731
        self.look, self.back, self.older = pairs(w["look"]), pairs(w["return"]), pairs(w["older"])
        self.leave, self.retire = pairs(w["leave"]), pairs(w["retire"])
        self.leave_usual, self.retire_usual = w["leave_usual"], w["retire_usual"]
        self.stop_looking, self.return_retired = w["stop_looking"], w["return_retired"]
        self.reconsider = w["reconsider"]
        self.lost_at_once, self.left_at_once, self.education_at_once = (
            w["seek_at_once"][why] for why in ("lost", "left", "education"))
        self.youngest = job_rules.YOUNGEST
        self.weighed, self.long_training = w["vacancies_weighed"], w["significant_training_years"]
        self.important = w["significant_importance"]
        for name in ("look_days", "open_days", "reply_days", "start_days", "seeker_bar",
                     "stay_bonus", "offer_ease"):
            setattr(self, name, w[name])
        self.drop_lower = w.get("drop_lower_applications", False)
        self.p_escalate = config.p_chance_escalate
        self.active_review = config.review_interval_seconds["active"]
        self.high_review = config.review_interval_seconds["high_impact"]
        self.quiet_decay = config.quiet_decay_seconds
        self.grade_years = list(GRADE_YEARS)
        self.training = [o.training if o else 0 for o in _ALL]
        self.wage = [o.wage if o else 0 for o in _ALL]
        self.helping = [bool(o) and o.id in job_rules.HELPING for o in _ALL]
        self.steps = [[[aspirations.step(entry, 0, o.id, grade) if o and entry > aspirations.MASTER
                        else 0 for grade in range(3)] for o in _ALL] for entry in range(13)]


class Helper:
    def __init__(self, store, config):
        self.store, self.conn, self.config = store, store.conn, config
        self._served = None

    # Reading

    def load(self, wanted):
        found = []
        for start in range(0, len(wanted), _BATCH):
            ids = wanted[start:start + _BATCH]
            find, (skill_of, aim_of, job_of, search_of, person_of) = (
                self.conn.execute, _reads(len(ids)))
            skills, held, jobs, searching = {}, {}, {}, {}
            for npc_id, *skill in find(skill_of, ids):
                skills.setdefault(npc_id, []).append(tuple(skill))
            for npc_id, *row in find(aim_of, ids):
                held.setdefault(npc_id, []).append(tuple(row))
            for npc_id, *row in find(job_of, ids):
                jobs[npc_id] = tuple(row)
            searching.update(find(search_of, ids))
            for row in find(person_of, ids):
                npc_id = row[0]
                found.append((row[:8], row[8:11], row[11:], list(
                    job_rules.aptitude(self.store.seed, npc_id)), skills.get(npc_id, []),
                    held.get(npc_id, []), jobs.get(npc_id), searching.get(npc_id)))
        return found

    def post(self, post_id):
        row = self.conn.execute(
            "SELECT p.workplace_id, p.occupation, p.grade, p.holder_id, p.openings, p.cut_at,"
            " p.since, p.cut_why, p.cut_event, w.region_id, COALESCE(r.parent_id, r.id)"
            " FROM post p JOIN workplace w ON w.id = p.workplace_id JOIN region r"
            " ON r.id = w.region_id WHERE p.id = ?", (post_id,)).fetchone()
        return row[:5], row[5:9], row[9:]

    def level(self, npc_id):
        return self.conn.execute("SELECT level, level_since FROM npc WHERE id = ?",
                                 (npc_id,)).fetchone()

    def marked(self, npc_id, search):
        return [row[0] for row in self.conn.execute(
            "SELECT concern FROM refusal_mark WHERE npc_id = ? AND search = ?", (npc_id, search))]

    def retired_since(self, npc_id, since):
        return self.conn.execute("SELECT 1 FROM retirement WHERE npc_id = ? AND retired_at >= ?",
                                 (npc_id, since)).fetchone() is not None

    def household_of(self, npc_id):
        return work.household_of(self.conn, npc_id)

    @staticmethod
    def old_enough(born, now, years):
        return job_rules.old_enough(born, now, years)

    @staticmethod
    def age(born, now):
        return calendar.age(born, now)

    @staticmethod
    def following_birthday(born, now):
        return job_rules.next_thought_of_retiring(born, now)

    @staticmethod
    def told(payload):
        return hiring.told(payload)

    def age_rate(self, npc_id, now):
        born = processes._born(self.store, npc_id)
        saved = dict((row[0], row[1:]) for row in self.conn.execute(
            "SELECT kind, occurrence, mean, place, next_due FROM process WHERE npc_id = ?",
            (npc_id,)))
        return ([processes.mean(self.config, kind, born, now) for kind in _KINDS],
                [saved.get(kind) for kind in _KINDS],
                processes.next_birthday(self.config, born, now),
                processes.turns_sixty(self.config, born, now))

    def promotion(self, *asked):
        return job_rules.promotion(self.store.seed, self.config.work, *asked)

    # Writing

    def cancel(self, kind, npc_id):
        return [row[0] for row in self.conn.execute(
            "DELETE FROM queue WHERE kind = ? AND subject_id = ? RETURNING id", (kind, npc_id))]

    def form(self, npc_id):
        beliefs.form(self.store, npc_id)

    def study(self, kind, subject, now):
        found = education.step(self.conn, self.store.seed, self.config.work, now, kind, subject)
        return found.events, found.later, found.entering

    def served(self):
        if self._served is None:
            self._served = workplaces.Served(self.conn, self.config.work["demand"])
        return self._served

    def workplace(self, kind, place, now):
        found = workplaces.step(self.conn, self.store.seed, self.config.work, now, self.served(),
                                kind, place)
        return found.events, found.cut, found.notices, found.opened, found.later

    def enter(self, npc_id, now):
        """(whether they join those who could work today, when to come back instead)."""
        execute = self.conn.execute
        found = execute("SELECT birth_time FROM npc WHERE id = ? AND death_time IS NULL",
                        (npc_id,)).fetchone()
        if not found or execute("SELECT 1 FROM worker WHERE npc_id = ?", (npc_id,)).fetchone():
            return False, None
        if not job_rules.old_enough(found[0], now):
            return False, job_rules.first_working_time(found[0])
        beliefs.form(self.store, npc_id)
        execute(work.PUT["worker"], (npc_id, work.OUT, now, None, None))
        return True, None

    def write_events(self, events, subjects, staff):
        many = self.conn.executemany
        many("INSERT INTO event (id, sim_time, kind, payload, cause_event_id)"
             " VALUES (?, ?, ?, ?, ?)", events)
        many("INSERT INTO event_participant (event_id, npc_id, role) VALUES (?, ?, 'subject')",
             subjects)
        if staff:
            many("INSERT INTO event_participant (event_id, npc_id, role) VALUES (?, ?, 'staff')",
                 staff)
        many(f"INSERT INTO event_meta VALUES (?, {RULES_VERSION}, 'simulation')",
             [row[:1] for row in events])

    def write_table(self, table, puts, drops):
        name = _TABLES[table]
        self.conn.executemany(work.PUT[name], puts)
        self.conn.executemany(work.DROP[name], drops)

    def number(self, last_place):
        set_last_id(self.store, "queue", last_place)

    def write_page(self, timers, levels, finished, queue, last_place):
        many = self.conn.executemany
        many("UPDATE process SET occurrence = ?, mean = ?, place = ?, next_due = ?"
             " WHERE npc_id = ? AND kind = ?", timers)
        many("UPDATE npc SET level = ?, level_since = ? WHERE id = ?", levels)
        many("DELETE FROM queue WHERE id = ?", finished)
        many("INSERT INTO queue (due_time, priority, subject_id, id, kind, payload)"
             " VALUES (?, ?, ?, ?, ?, ?)", queue)
        set_last_id(self.store, "queue", last_place)


_TABLES = tuple(work.TABLES)


def _world(store, config):
    conn = store.conn
    world = versions.part()[0].World(
        Helper(store, config), store.seed, Settings(config), changed.READS_NOTHING,
        changed.READS_ONE_PERSON,
        conn.execute("SELECT COALESCE(MAX(id), 0) FROM vacancy").fetchone()[0],
        conn.execute("SELECT w.npc_id, w.state, w.since, n.birth_time, w.accepted FROM worker w"
                     " JOIN npc n ON n.id = w.npc_id").fetchall())
    for row in conn.execute(_VACANCY + "v.state < 3 ORDER BY v.id").fetchall():
        world.keep_vacancy(*row[:6], row[6:10], row[10:])
    for row in conn.execute("SELECT a.* FROM application a JOIN vacancy v ON v.id = a.vacancy_id"
                            " WHERE v.state < 3 ORDER BY a.vacancy_id, a.npc_id").fetchall():
        world.keep_application(*row[:6], row[6:])
    return world


def _after(world, what: Changed) -> None:
    """Read again only what a command changed, as Desk.after does."""
    helper, one = world.helper, lambda sql, key: helper.conn.execute(sql, (key,)).fetchall()
    stands = []  # nothing for a child
    for npc_id, _, _ in what.died:
        found = one("SELECT w.state, w.since, n.birth_time, w.accepted FROM worker w"
                    " JOIN npc n ON n.id = w.npc_id WHERE w.npc_id = ?", npc_id)
        stands.append((npc_id, found[0] if found else None))
    world.after(
        stands, what.vacancies, what.posts,
        helper.conn.execute("SELECT COALESCE(MAX(id), 0) FROM vacancy").fetchone()[0]
        if what.vacancies else None,
        last_id(helper.store, "queue"), last_id(helper.store, "event"))
    for vacancy_id in what.vacancies:
        for row in one(_VACANCY + "v.id = ? AND v.state < 3", vacancy_id):
            world.keep_vacancy(*row[:6], row[6:10], row[10:])
            for sent in one("SELECT * FROM application WHERE vacancy_id = ? ORDER BY npc_id",
                            vacancy_id):
                world.keep_application(*sent[:6], sent[6:])
    if helper._served is not None:
        helper._served.after(what)


def possible(config) -> bool:
    """The simple version of hiring and the diagnostic timer log exist only in Python."""
    return bool(config.work) and not config.hiring_reference and not config.timer_event_log


def run(store, config, rows, limit) -> int:
    try:
        return _run(store, config, rows, limit)
    except versions.part()[0].PanicException as error:
        raise versions.EngineError(
            f"The Rust part failed, and nothing of that page was saved: {error}") from error


def _run(store, config, rows, limit) -> int:
    from origin.engine.scheduler import _handle
    last = lambda: (last_id(store, "queue"), last_id(store, "event"))  # noqa: E731
    if store.desk is None:
        store.desk = _world(store, config)
    world = store.desk
    world.open_page(rows, limit, config.page_size, *last())

    def join(row):
        if row[4] == "timer":
            world.join_timer(row[0], row[2], row[3], *row[5:8])
        else:
            world.join_row(row)
    try:
        while item := world.run():
            store.changed = None
            store.free += world.take_free()
            store.set_item_time(item[0])
            store.on_scheduled, store.on_cancelled = join, world.drop_ids
            _handle(store, config, item)
            store.on_scheduled = store.on_cancelled = None
            store.desk = world = changed.of_world(store, config, world, store.changed)
            changed.of_social(store, store.changed)
    finally:
        store.on_scheduled = store.on_cancelled = None
    store.set_item_time(world.now)
    store.free += world.take_free()
    tally = world.take_tally()
    if store.tally is not None:
        most = max(store.tally["most_open"], tally.pop("most_open", 0))
        store.tally.update(tally)
        if most:
            store.tally["most_open"] = most
    return config.page_size - world.left
