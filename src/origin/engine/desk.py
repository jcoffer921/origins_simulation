"""Where hiring keeps its papers.

`Desk` holds the job market in memory for one advance and writes what changed at the end of
each page. `PlainDesk` is the reference: it lives for a single item, reads everything it needs
from the save, writes every change at once and searches every open notice from scratch. The
rules in hiring.py run on either and must give the same world.
"""
import bisect
import collections
import operator

from origin.engine import aspirations, job_rules, workplaces
from origin.engine.changed import Changed
from origin.engine.job_rules import Person
from origin.engine.occupations import ENTRY, GRADE_YEARS, OCCUPATIONS, pay
from origin.engine.rng import draw
from origin.store.db import Store
from origin.store.work import DROP, FILLED, OPEN, PUT, TABLES

_PERSON = """
    SELECT n.id, n.region_id, COALESCE(r.parent_id, r.id), n.birth_time, w.state, w.since,
        w.last_post, w.accepted, p.ambition, p.adaptability, COALESCE(m.level, 3),
        b.work, b.work_conviction, b.learning, b.learning_conviction, b.risk, b.risk_conviction,
        b.place, b.place_conviction, b.helping, b.helping_conviction
    FROM npc n JOIN worker w ON w.npc_id = n.id JOIN region r ON r.id = n.region_id
        JOIN psychology p ON p.npc_id = n.id JOIN belief b ON b.npc_id = n.id
        LEFT JOIN household_means m ON m.household_id = n.household_id
    WHERE n.death_time IS NULL AND n.id IN ({})"""
_VACANCY = """
    SELECT v.*, p.occupation, p.grade, w.region_id, COALESCE(r.parent_id, r.id), w.id
    FROM vacancy v JOIN post p ON p.id = v.post_id JOIN workplace w ON w.id = p.workplace_id
        JOIN region r ON r.id = w.region_id WHERE """
_BATCH = 500
_NOTHING: dict = {}
# Look-up tables for the fast desk. The plain one works everything out from the rules.
_WAGE = {(o, grade): pay(o, grade) for o in OCCUPATIONS for grade in range(3)}
_STEP = {entry: {(o, grade): aspirations.step(entry, 0, o, grade)
                 for o in OCCUPATIONS for grade in range(3)}
         for entry in aspirations.NAMES if entry != aspirations.MASTER}
_POINTS, _BY_PERSON = operator.itemgetter(0), operator.attrgetter("npc_id")
_ENTRY_KINDS = dict.fromkeys(ENTRY, 0)


def _open_to(person: Person, now: int) -> dict[int, int]:
    """occupation -> the highest grade this person meets the requirements for."""
    found = dict(_ENTRY_KINDS)
    for occupation, skill in person.skills.items():
        if skill[2]:
            found[occupation] = 0
    worked = set(person.skills)
    if person.job:
        worked.add(person.job[4])
    for occupation in worked & found.keys():
        spent = job_rules.years(person, occupation, now)
        found[occupation] = 2 if spent >= GRADE_YEARS[2] else 1 if spent >= GRADE_YEARS[1] else 0
    return found


def _worth(person: Person, occupation: int, grade: int, away: bool, now: int) -> int:
    """The total of job_rules.parts without its list of reasons."""
    skill, wage = person.skills.get(occupation), _WAGE[occupation, grade]
    points = person.aptitude[occupation] // 10 + wage * (3 + max(0, 4 - person.means))
    if skill or (person.job and person.job[4] == occupation):
        points += job_rules.proficiency(person, occupation, now) // 5
        if skill and (skill[1] or skill[2]):
            points += 8
    if away:
        points -= job_rules.travel(person)
    if occupation in job_rules.HELPING:
        points += (person.beliefs[8] - 50) * person.beliefs[9] // 1000
    own = 0
    for _, entry, target, importance, commitment in person.aspirations:
        if entry == aspirations.MASTER:
            towards = 1 + grade if occupation == target else -1
        else:
            towards = _STEP[entry][occupation, grade]
        if towards:
            own += towards * importance // 20
            if towards > 0 and (away or wage < 3):
                own += commitment // 20
    limit = job_rules.ASPIRATIONS_LIMIT
    return points + (limit if own > limit else -limit if own < -limit else own)


class Vacancy:
    __slots__ = ("id", "post", "opening", "opened", "closes", "state", "ended", "holder",
                 "starts", "cause", "occupation", "grade", "place", "reach", "workplace", "kind",
                 "key", "applications")

    def __init__(self, row: tuple):
        (self.id, self.post, self.opening, self.opened, self.closes, self.state, self.ended,
         self.holder, self.starts, self.cause, self.occupation, self.grade, self.place,
         self.reach, self.workplace) = row
        self.kind = self.occupation, self.grade, self.place
        self.key = job_rules.opening_key(self.post, self.opening)
        self.applications: list[Application] = []

    def row(self) -> tuple:
        return (self.id, self.post, self.opening, self.opened, self.closes, self.state,
                self.ended, self.holder, self.starts, self.cause)


class Application:
    __slots__ = ("vacancy", "npc_id", "applied", "source", "reasons", "state", "place",
                 "offered", "reply_by", "refused")

    def __init__(self, row: tuple):
        (self.vacancy, self.npc_id, self.applied, self.source, self.reasons, self.state,
         self.place, self.offered, self.reply_by, self.refused) = row

    def row(self) -> tuple:
        return (self.vacancy, self.npc_id, self.applied, self.source, self.reasons, self.state,
                self.place, self.offered, self.reply_by, self.refused)


class Desk:
    plain = False

    def __init__(self, store: Store, rules: dict):
        self.store, self.conn, self.seed, self.rules = store, store.conn, store.seed, rules
        self.people: dict[int, Person | None] = {}
        self.posts: dict[int, list] = {}
        self.vacancies: dict[int, Vacancy] = {}
        # reach -> occupation -> kind of job -> open notices, and how many there are in all
        self.notices: dict[int, dict[int, dict[tuple, dict[int, Vacancy]]]] = (
            collections.defaultdict(dict))
        self.known: collections.Counter = collections.Counter()
        self.idle: set[tuple[int, int, int, int]] = set()  # firings this page that lead nowhere
        self.sent: dict[int, dict[int, Application]] = collections.defaultdict(dict)
        self.by_post: dict[int, Vacancy] = {}
        self.marks: dict[tuple[int, int], set[int]] = {}
        self.pending: dict[str, dict[tuple, tuple | None]] = {table: {} for table in TABLES}
        # workplace -> its (posts, vacancies) that changed and are not written yet
        self.unwritten: dict[int, tuple[set, set]] = collections.defaultdict(
            lambda: (set(), set()))
        self._served: workplaces.Served | None = None
        self._open()

    # Reading

    def _open(self) -> None:
        self._last_vacancy = self._count()
        for row in self.conn.execute(_VACANCY + "v.state < 3 ORDER BY v.id").fetchall():
            self._keep(Vacancy(row))
        for row in self.conn.execute("SELECT a.* FROM application a JOIN vacancy v"
                                     " ON v.id = a.vacancy_id WHERE v.state < 3"
                                     " ORDER BY a.vacancy_id, a.npc_id").fetchall():
            self._keep_application(Application(row))
        # The little that decides whether someone's own initiative turns to work at all.
        self.standing = {row[0]: row[1:] for row in self.conn.execute(
            "SELECT w.npc_id, w.state, w.since, n.birth_time, w.accepted FROM worker w"
            " JOIN npc n ON n.id = w.npc_id")}

    def after(self, what: Changed) -> None:
        """A command changed these in the save, where everything else had been written before it.
        They are read again, at once or when somebody asks."""
        for npc_id, _, _ in what.died:
            self.people.pop(npc_id, None)
            if stands := PlainDesk.stands(self, npc_id):  # None for a child
                self.standing[npc_id] = stands
        for post_id in what.posts:
            self.posts.pop(post_id, None)
        for vacancy_id in what.vacancies:
            if old := self.vacancies.pop(vacancy_id, None):
                self._take_down(old)
                del self.by_post[old.post]
                for application in old.applications:
                    del self.sent[application.npc_id][vacancy_id]
            for row in self.conn.execute(_VACANCY + "v.id = ? AND v.state < 3",
                                         (vacancy_id,)).fetchall():
                self._keep(Vacancy(row))
            for row in self.conn.execute(
                    "SELECT a.* FROM application a JOIN vacancy v ON v.id = a.vacancy_id"
                    " WHERE v.id = ? AND v.state < 3 ORDER BY a.npc_id", (vacancy_id,)).fetchall():
                self._keep_application(Application(row))
        if what.vacancies:
            self._last_vacancy = self._count()
        if self._served is not None:
            self._served.after(what)

    def _count(self) -> int:
        return self.conn.execute("SELECT COALESCE(MAX(id), 0) FROM vacancy").fetchone()[0]

    def _keep(self, vacancy: Vacancy) -> None:
        self.vacancies[vacancy.id] = self.by_post[vacancy.post] = vacancy
        if vacancy.state == OPEN:
            self.notices[vacancy.reach].setdefault(vacancy.occupation, {}).setdefault(
                vacancy.kind, {})[vacancy.id] = vacancy
            self.known[vacancy.reach] += 1

    def _keep_application(self, application: Application) -> None:
        self.vacancies[application.vacancy].applications.append(application)
        self.sent[application.npc_id][application.vacancy] = application

    def _take_down(self, vacancy: Vacancy) -> None:
        """It is no longer among the open notices, if it was."""
        kinds = self.notices[vacancy.reach].get(vacancy.occupation, {})
        if vacancy.id in kinds.get(vacancy.kind, ()):
            del kinds[vacancy.kind][vacancy.id]
            self.known[vacancy.reach] -= 1
            if not kinds[vacancy.kind]:
                del kinds[vacancy.kind]

    def stands(self, npc_id: int) -> tuple | None:
        """(state, since, born, accepted) of someone who could work, or None."""
        person = self.people.get(npc_id)
        if person:
            return person.state, person.since, person.born, person.accepted
        return self.standing.get(npc_id)

    def person(self, npc_id: int) -> Person | None:
        if npc_id not in self.people:
            self.load([npc_id])
        return self.people[npc_id]

    def load(self, wanted) -> None:
        missing = sorted({npc_id for npc_id in wanted if npc_id not in self.people})
        for start in range(0, len(missing), _BATCH):
            self._load(missing[start:start + _BATCH])

    def _load(self, ids: list[int]) -> None:
        marks, people, find = ", ".join("?" * len(ids)), self.people, self.conn.execute
        people.update(dict.fromkeys(ids))
        for row in find(_PERSON.format(marks), ids).fetchall():
            people[row[0]] = Person(self.seed, row)
        for npc_id, occupation, *skill in find(
                f"SELECT * FROM proficiency WHERE npc_id IN ({marks})", ids).fetchall():
            if people[npc_id]:
                people[npc_id].skills[occupation] = skill
        for npc_id, *held in find(
                "SELECT npc_id, number, entry, target, importance, commitment FROM aspiration"
                f" WHERE status = 'active' AND npc_id IN ({marks}) ORDER BY npc_id, number",
                ids).fetchall():
            if people[npc_id]:
                people[npc_id].aspirations.append(tuple(held))
        for row in find("SELECT j.*, w.region_id FROM job j JOIN workplace w"
                        f" ON w.id = j.workplace_id WHERE j.ended IS NULL AND j.npc_id IN ({marks})",
                        ids).fetchall():
            if people[row[0]]:
                people[row[0]].job = list(row)
        for npc_id, started in find("SELECT npc_id, started FROM search WHERE ended IS NULL"
                                    f" AND npc_id IN ({marks})", ids).fetchall():
            if people[npc_id]:
                people[npc_id].searching = started
        for npc_id in ids:
            if people[npc_id]:
                people[npc_id].applied = self._applications(npc_id)

    def _applications(self, npc_id: int) -> dict[int, Application]:
        return self.sent[npc_id]

    def vacancy(self, vacancy_id: int) -> Vacancy | None:
        """One that is still going on."""
        return self.vacancies.get(vacancy_id)

    def post(self, post_id: int) -> list:
        """[id, workplace, occupation, grade, holder, openings, cut_at, since, cut_why, cut_event,
        place, reach]"""
        if post_id not in self.posts:
            self.posts[post_id] = list(self.conn.execute(
                "SELECT p.*, w.region_id, COALESCE(r.parent_id, r.id) FROM post p"
                " JOIN workplace w ON w.id = p.workplace_id JOIN region r ON r.id = w.region_id"
                " WHERE p.id = ?", (post_id,)).fetchone())
        return self.posts[post_id]

    def going_on(self, post_id: int) -> Vacancy | None:
        """The vacancy a post has now, if it has one."""
        return self.by_post.get(post_id)

    def marked(self, npc_id: int, search: int) -> set[int]:
        """Concerns this job search already has a significant refusal for."""
        if (npc_id, search) not in self.marks:
            self.marks[npc_id, search] = {row[0] for row in self.conn.execute(
                "SELECT concern FROM refusal_mark WHERE npc_id = ? AND search = ?",
                (npc_id, search))}
        return self.marks[npc_id, search]

    def worth(self, person: Person, vacancy: Vacancy, now: int) -> int:
        """What this kind of job is worth to someone, before how the opening strikes them."""
        job_rules.refresh(person, now)
        points = person.scores.get(vacancy.kind)
        return _worth(person, vacancy.occupation, vacancy.grade, vacancy.place != person.home,
                      now) if points is None else points

    def best(self, person: Person, limit: int, now: int) -> tuple[list[Vacancy], int]:
        """(the best few notices for this person, how many they know of). Each kind of job is
        scored once for each person. Tied notices are settled by a keyed draw. The order they come
        back in means nothing: each is judged alone."""
        job_rules.refresh(person, now)
        if person.open_to is None:
            person.open_to = _open_to(person, now)
        scores, applied, last, found = person.scores, person.applied, person.last_post, []
        here = self.notices[person.reach]
        for occupation, highest in person.open_to.items():
            for kind, notices in here.get(occupation, _NOTHING).items():
                if kind[1] > highest:
                    continue
                points = scores.get(kind)
                if points is None:
                    points = scores[kind] = _worth(person, occupation, kind[1],
                                                   kind[2] != person.home, now)
                for vacancy in notices.values():
                    if vacancy.id not in applied and vacancy.post != last:
                        found.append((-points, vacancy))
        if len(found) > limit:
            found.sort(key=_POINTS)
            edge = found[limit - 1][0]
            if found[limit][0] == edge:  # only a tie for the last place needs settling
                sure = [row for row in found if row[0] < edge]
                tied = [row[1] for row in found if row[0] == edge]
                tied.sort(key=lambda vacancy: (draw(self.seed, person.id, "alike", vacancy.key),
                                               vacancy.id))
                found = sure + [(edge, vacancy) for vacancy in tied[:limit - len(sure)]]
        return [row[1] for row in found[:limit]], self.known[person.reach]

    # Writing

    def put(self, table: str, row: tuple) -> None:
        self.pending[table][row[:TABLES[table][1]]] = row

    def drop(self, table: str, *key) -> None:
        self.pending[table][key] = None

    def new_vacancy(self, post: list, now: int, cause: int | None) -> Vacancy:
        self._last_vacancy += 1
        vacancy = Vacancy((
            self._last_vacancy, post[0], post[5], now, now + self.rules["open_days"] * 86_400,
            OPEN, None, None, None, cause, post[2], post[3], post[10], post[11], post[1]))
        self._keep(vacancy)
        self.save(vacancy)
        return vacancy

    def save(self, vacancy: Vacancy) -> None:
        self.put("vacancy", vacancy.row())
        self.unwritten[vacancy.workplace][1].add((vacancy.id,))
        if vacancy.state != OPEN:
            self._take_down(vacancy)
        if vacancy.state >= FILLED:
            self.vacancies.pop(vacancy.id, None)
            self.by_post.pop(vacancy.post, None)

    def save_post(self, post: list) -> None:
        self.put("post", tuple(post[:10]))
        self.unwritten[post[1]][0].add((post[0],))

    def save_person(self, person: Person) -> None:
        self.put("worker", (person.id, person.state, person.since, person.last_post,
                            person.accepted))

    def admit(self, npc_id: int, state: int) -> None:
        """Someone new among the people who could work. Written at once: nothing about them
        was in memory before."""
        self.conn.execute(PUT["worker"], (npc_id, state, self.store.sim_time, None, None))
        self.people.pop(npc_id, None)
        self.person(npc_id)

    def send(self, person: Person, vacancy: Vacancy, application: Application) -> None:
        person.applied[vacancy.id] = application
        # Kept by person, as the save gives them back, so what is done to several applicants
        # in one second never depends on when they applied or on what was read again.
        bisect.insort(vacancy.applications, application, key=_BY_PERSON)
        self.put("application", application.row())

    def forget(self, application: Application) -> None:
        self.drop("application", application.vacancy, application.npc_id)
        self.sent[application.npc_id].pop(application.vacancy, None)

    def served(self) -> workplaces.Served:
        """Whom workplaces serve, by age alone."""
        if self._served is None:
            self._served = workplaces.Served(self.conn, self.rules["demand"])
        return self._served

    def settle(self, workplace: int) -> None:
        """Write down what this workplace may read of its own: its posts and their vacancies."""
        if changed := self.unwritten.pop(workplace, None):
            self.store.page.write_events()  # which posts and vacancies name
            for table, keys in zip(("post", "vacancy"), changed):
                rows = self.pending[table]
                self.conn.executemany(PUT[table], [rows.pop(key) for key in sorted(keys)])

    def write(self) -> None:
        """Everything that changed, in key order. Events are already written."""
        self.unwritten.clear()
        many = self.conn.executemany
        for table, rows in self.pending.items():
            if rows:
                keys = sorted(rows)
                many(PUT[table], [rows[key] for key in keys if rows[key] is not None])
                many(DROP[table], [key for key in keys if rows[key] is None])
                rows.clear()

    def prepare(self, rows: list[tuple]) -> None:
        """Load together the people a page is about to ask for. Changes no outcome."""
        self.idle.clear()
        wanted = []
        for item in rows:
            if item[4] in ("seek", "reply", "job_end", "retire", "promotion"):
                wanted.append(item[2])
            elif item[4] == "timer" and item[5] == "initiative":
                stands = self.stands(item[2])
                if stands is None:
                    self.idle.add((item[2], item[6], item[7], item[0]))
                elif job_rules.may_act(self.rules, stands, item[7], item[0],
                                       draw(self.seed, item[2], "work", item[6])):
                    wanted.append(item[2])
                elif item[2] not in self.people:
                    self.idle.add((item[2], item[6], item[7], item[0]))
        self.load(wanted)

    def leads_nowhere(self, npc_id: int, occurrence: int, average: int, now: int) -> bool:
        """Nobody changes without being loaded first, so for someone who still has not been,
        what the page found at its start still holds: for this moment and this average. A
        birthday on the way may have moved both, and then it says nothing."""
        return (npc_id, occurrence, average, now) in self.idle and npc_id not in self.people


class PlainDesk(Desk):
    """The reference. Make one for each item."""
    plain = True

    def _open(self) -> None:
        pass

    def stands(self, npc_id: int) -> tuple | None:
        return self.conn.execute(
            "SELECT w.state, w.since, n.birth_time, w.accepted FROM worker w"
            " JOIN npc n ON n.id = w.npc_id WHERE w.npc_id = ?", (npc_id,)).fetchone()

    def settle(self, workplace: int) -> None:
        pass  # everything is written already

    def _applications(self, npc_id: int) -> dict[int, Application]:
        """The same object for the person and the vacancy, whichever was read first."""
        for vacancy_id, in self.conn.execute(
                "SELECT vacancy_id FROM application WHERE npc_id = ?", (npc_id,)).fetchall():
            self.vacancy(vacancy_id)
        return self.sent[npc_id]

    def vacancy(self, vacancy_id: int) -> Vacancy | None:
        if vacancy_id not in self.vacancies:
            row = self.conn.execute(_VACANCY + "v.id = ? AND v.state < 3",
                                    (vacancy_id,)).fetchone()
            if row is None:
                return None
            vacancy = self.vacancies[vacancy_id] = Vacancy(row)
            for row in self.conn.execute("SELECT * FROM application WHERE vacancy_id = ?"
                                         " ORDER BY npc_id", (vacancy_id,)).fetchall():
                application = Application(row)
                vacancy.applications.append(application)
                self.sent[application.npc_id][vacancy_id] = application
        return self.vacancies[vacancy_id]

    def worth(self, person: Person, vacancy: Vacancy, now: int) -> int:
        return job_rules.total(job_rules.parts(
            person, vacancy.occupation, vacancy.grade, vacancy.place != person.home, now))

    def going_on(self, post_id: int) -> Vacancy | None:
        row = self.conn.execute("SELECT id FROM vacancy WHERE post_id = ? AND state < 3",
                                (post_id,)).fetchone()
        return row and self.vacancy(row[0])

    def best(self, person: Person, limit: int, now: int) -> tuple[list[Vacancy], int]:
        found, known = [], 0
        for vacancy_id, in self.conn.execute(
                "SELECT id FROM vacancy WHERE state = 0 ORDER BY id DESC").fetchall():
            vacancy = self.vacancy(vacancy_id)
            if vacancy.reach != person.reach:
                continue
            known += 1
            points = job_rules.score(person, vacancy.occupation, vacancy.grade,
                                     vacancy.place != person.home, now)
            if (points is not None and vacancy.id not in person.applied
                    and vacancy.post != person.last_post):
                found.append((-points, draw(self.seed, person.id, "alike", vacancy.key),
                              vacancy.id, vacancy))
        return [row[3] for row in sorted(found)[:limit]], known

    def new_vacancy(self, post: list, now: int, cause: int | None) -> Vacancy:
        self._last_vacancy = self._count()
        return super().new_vacancy(post, now, cause)

    def put(self, table: str, row: tuple) -> None:
        self.conn.execute(PUT[table], row)

    def drop(self, table: str, *key) -> None:
        self.conn.execute(DROP[table], key)
