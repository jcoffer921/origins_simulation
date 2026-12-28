"""School and training: dates, choices and places (step A, part 1).

School is a date: it starts in the year someone turns 6, and the ninth school year begins high
school. After 10 and 11 years the pupil decides whether to stay. Leaving before 12 years is
dropping out. On leaving they choose to train this September, to train a year later, or to
turn to work. Whoever dropped out may choose a trade school or a training program, not college.
Each course has places, given out once a year on the first of August. Halfway
through a course, on a day of its own, whoever is on it decides whether to go on.

Nobody here has a place in the job market yet, so nothing here touches its memory. `step` reads
and writes the save directly, and both versions of the engine call it: this rule exists once.
"""
import collections
import dataclasses
import json
import math

from origin.engine import aspirations, calendar, job_rules
from origin.engine.clock import DAY, YEAR
from origin.engine.job_rules import APTITUDE, BELIEF, LENGTH, MEANS, OWN_ASPIRATION, PAY, Person
from origin.engine.occupations import OCCUPATIONS, open_to
from origin.engine.rng import draw
from origin.store.work import PUT

ENDING, STARTING = 12, 13  # the order within one second: hiring.py
HIGH_SCHOOL_AFTER = 8  # years of school: the ninth year begins high school (CONFIRMED)
KINDS = ("school_start", "high_school_start", "school_year", "intake", "training_start", "training_doubt",
         "training_end")
_COMMON = {o.id: math.log(o.weight) for o in OCCUPATIONS.values() if o.training}
PULL = 0.15  # how much one point changes the odds of a course
_PERSON = """
    SELECT n.id, n.region_id, COALESCE(r.parent_id, r.id), n.birth_time, 3, 0, NULL, NULL,
        COALESCE(p.ambition, 0.5), COALESCE(p.adaptability, 0.5), COALESCE(m.level, 3),
        COALESCE(b.work, 50), COALESCE(b.work_conviction, 0), COALESCE(b.learning, 50),
        COALESCE(b.learning_conviction, 0), COALESCE(b.risk, 50), COALESCE(b.risk_conviction, 0),
        COALESCE(b.place, 50), COALESCE(b.place_conviction, 0), COALESCE(b.helping, 50),
        COALESCE(b.helping_conviction, 0)
    FROM npc n JOIN region r ON r.id = n.region_id LEFT JOIN psychology p ON p.npc_id = n.id
        LEFT JOIN belief b ON b.npc_id = n.id
        LEFT JOIN household_means m ON m.household_id = n.household_id
    WHERE n.id = ? AND n.death_time IS NULL"""


@dataclasses.dataclass
class Outcome:
    """What the engine does next, in this order."""
    events: list[tuple[str, int, str]] = dataclasses.field(default_factory=list)
    later: list[tuple[int, int, str, int]] = dataclasses.field(default_factory=list)
    entering: list[int] = dataclasses.field(default_factory=list)  # they turn to work now

    def tell(self, kind: str, npc_id: int, **payload) -> None:
        self.events.append((kind, npc_id, json.dumps(payload, sort_keys=True)))


def intake_day(year: int) -> int:
    return (calendar.EPOCH.replace(year=year, month=8, day=1) - calendar.EPOCH).days


def high_school_day(began: int) -> int:
    """The day the ninth school year begins, for someone whose first began in this year."""
    return calendar.first_day(began + HIGH_SCHOOL_AFTER)


def doubt_day(seed: int, npc_id: int, start: int, end: int) -> int:
    """The day in a course, by day numbers, on which someone weighs whether to go on."""
    return start + int((0.2 + 0.7 * draw(seed, npc_id, "training doubt", start)) * (end - start))


def taught(occupation: int, years: float, completed: bool) -> int:
    """Skill from training that has ended, whether or not it was completed."""
    length = OCCUPATIONS[occupation].training
    return 20 + 4 * length if completed else round(20 * min(1, years / length))


def standing(seed: int, npc_id: int, years: int, occupation: int) -> int:
    """How a course sees an applicant, in whole points from 0 to 100: talent and schooling."""
    return (70 * job_rules.aptitude(seed, npc_id)[occupation] + 1500 * (years - 10)) // 100


def _year(time: int) -> int:
    return calendar.to_date(time).year


def _learning(person: Person) -> list[tuple[int, int]]:
    """(points, reason) for going on learning. The average person has about none."""
    talent = sum(person.aptitude[1:]) // len(OCCUPATIONS)
    found = [((person.beliefs[2] - 50) * person.beliefs[3] // 125, BELIEF),
             (5 * (person.means - 3), MEANS), (2 * (talent - 49), APTITUDE)]
    for number, entry, target, importance, _ in person.aspirations:
        if (OCCUPATIONS[target].training if entry == aspirations.MASTER else entry in (
                aspirations.EDUCATION, aspirations.HEALTHCARE, aspirations.PROTECT)):
            found.append((importance // 10, OWN_ASPIRATION + number))
    return found


def _drawn_to(person: Person, occupation: int) -> list[tuple[int, int]]:
    """(points, reason) for one course, beside how common it is."""
    work = OCCUPATIONS[occupation]
    found = [(person.aptitude[occupation] // 10 - 5, APTITUDE),
             (work.wage * (max(0, 4 - person.means) - 1), PAY),
             ((work.training - 2) * (person.means - 3) // 2, LENGTH)]
    if occupation in job_rules.HELPING:
        found.append(((person.beliefs[8] - 50) * person.beliefs[9] // 1000, BELIEF))
    for number, entry, target, importance, _ in person.aspirations:
        towards = aspirations.step(entry, target, occupation, 0)
        if towards:
            found.append((towards * importance // 20, OWN_ASPIRATION + number))
    return found


class _Step:
    def __init__(self, conn, seed: int, rules: dict, now: int):
        self.conn, self.seed, self.rules, self.now = conn, seed, rules, now
        self.out = Outcome()

    def _person(self, npc_id: int) -> Person | None:
        """Someone living who is not in the job market."""
        row = self.conn.execute(_PERSON, (npc_id,)).fetchone()
        if row is None:
            return None
        person = Person(self.seed, row)
        person.aspirations = self.conn.execute(
            "SELECT number, entry, target, importance, commitment FROM aspiration"
            " WHERE status = 'active' AND npc_id = ? ORDER BY number", (npc_id,)).fetchall()
        return person

    def _lives(self, npc_id: int) -> bool:
        return self.conn.execute("SELECT 1 FROM npc WHERE id = ? AND death_time IS NULL",
                                 (npc_id,)).fetchone() is not None

    def _open(self, npc_id: int, school: bool) -> tuple | None:
        """(started, occupation) of the school or training they are in now."""
        row = self.conn.execute("SELECT started, occupation FROM education WHERE npc_id = ?"
                                " AND ended IS NULL", (npc_id,)).fetchone()
        return row if row and (row[1] == 0) == school else None

    def _later(self, day: int, priority: int, kind: str, npc_id: int) -> None:
        self.out.later.append((day * DAY, priority, kind, npc_id))

    # School

    def school_start(self, npc_id: int) -> None:
        if not self._lives(npc_id):
            return
        self.conn.execute(PUT["education"], (npc_id, self.now, 0, None, None))
        self.out.tell("school_start", npc_id)
        self._later(high_school_day(_year(self.now)), STARTING, "high_school_start", npc_id)
        self._later(calendar.last_day(_year(self.now) + self.rules["school_leave"][0][0]), ENDING,
                    "school_year", npc_id)

    def high_school_start(self, npc_id: int) -> None:
        if self._lives(npc_id) and self._open(npc_id, True):
            self.out.tell("high_school_start", npc_id)

    def school_year(self, npc_id: int) -> None:
        """Ten years or more of school are behind them."""
        person, school = self._person(npc_id), self._open(npc_id, True)
        if person is None or school is None:
            return
        years, learning = _year(self.now) - _year(school[0]), _learning(person)
        share = job_rules.by_age(years, self.rules["school_leave"])
        last = years >= self.rules["school_leave"][-1][0]
        if not last and draw(self.seed, npc_id, "leave school", years) >= share * job_rules.tilt(
                [(-points, reason) for points, reason in learning]):
            return self._later(calendar.last_day(_year(self.now) + 1), ENDING, "school_year",
                               npc_id)
        self.conn.execute(PUT["education"], (npc_id, school[0], 0, self.now, int(last)))
        ends = "school_finish" if last else "school_leave"
        payload = {"years": years} | (
            {} if last else {"reasons": job_rules.strongest(learning)})
        trains = (draw(self.seed, npc_id, "train", 0)
                  < self.rules["trained"] * job_rules.tilt(learning)
                  and any(open_to(occupation, last) for occupation, in self.conn.execute(
                      "SELECT occupation FROM course WHERE reach = ?", (person.reach,))))
        if not trains:
            self.out.tell(ends, npc_id, next="work", next_reasons=job_rules.strongest(learning), **payload)
            return self.out.entering.append(npc_id)
        at_once = draw(self.seed, npc_id, "train", 1) < self.rules["train_at_once"]
        self.conn.execute("INSERT INTO applicant VALUES (?, ?, ?, NULL, NULL)",
                          (npc_id, person.reach, _year(self.now) + (not at_once)))
        self.out.tell(ends, npc_id, next="training" if at_once else "training later",
                      next_reasons=job_rules.strongest(learning), **payload)

    # Places in training

    def _choices(self, person: Person, courses, year: int) -> list[tuple[int, list]]:
        """Courses from the one they want most, each with the points for it. How common each kind of
        work is sets the usual shares; who they are, and a draw, move them."""
        ranked = []
        for occupation in courses:
            points = _drawn_to(person, occupation)
            roll = max(1e-18, draw(self.seed, person.id, f"course {occupation}", year))
            ranked.append((-(_COMMON[occupation]
                             + PULL * sum(found for found, _ in points)
                             - math.log(-math.log(roll))), occupation, points))
        ranked.sort(key=lambda row: row[:2])
        return [row[1:] for row in ranked]

    def intake(self, reach: int) -> None:
        """Everyone applies for the course they want most. The best get its places; the others
        are refused and go on to the next they want that still has room, three times at most."""
        year = _year(self.now)
        self._later(intake_day(year + 1), ENDING, "intake", reach)
        left = dict(self.conn.execute(
            "SELECT occupation, places FROM course WHERE reach = ? ORDER BY occupation", (reach,)))
        waiting = {}
        for npc_id, in self.conn.execute(
                "SELECT npc_id FROM applicant WHERE reach = ? AND intake <= ? AND occupation IS"
                " NULL ORDER BY npc_id", (reach, year)).fetchall():
            if person := self._person(npc_id):
                school = self.conn.execute(
                    "SELECT started, ended, completed FROM education WHERE npc_id = ?"
                    " AND occupation = 0", (npc_id,)).fetchone()
                courses = [course for course in left if open_to(course, bool(school[2]))]
                waiting[npc_id] = (self._choices(person, courses, year),
                                   _year(school[1]) - _year(school[0]))
        for _ in range(self.rules["courses_tried"]):
            wanting = collections.defaultdict(list)
            for npc_id, (choices, years) in waiting.items():
                choice = next((row for row in choices if left[row[0]]), None)
                if choice:
                    choices.remove(choice)
                    # Ties: a draw for this place and year, a second one, then the lower number.
                    key = f"place {choice[0]}", f"place again {choice[0]}"
                    wanting[choice[0]].append((
                        -standing(self.seed, npc_id, years, choice[0]),
                        *(draw(self.seed, npc_id, purpose, year) for purpose in key),
                        npc_id, choice[1]))
            for occupation in sorted(wanting):
                for place, (*_, npc_id, points) in enumerate(sorted(
                        wanting[occupation], key=lambda row: row[:4])):
                    if place < left[occupation]:
                        self.conn.execute("UPDATE applicant SET occupation = ?, reasons = ?"
                                          " WHERE npc_id = ?", (occupation, job_rules.strongest(points), npc_id))
                        self._later(calendar.first_day(year), STARTING, "training_start", npc_id)
                        del waiting[npc_id]
                    else:
                        self.conn.execute("INSERT INTO training_refusal VALUES (?, ?, ?)",
                                          (npc_id, self.now, occupation))
                left[occupation] = max(0, left[occupation] - len(wanting[occupation]))
        for npc_id in waiting:
            self.conn.execute("DELETE FROM applicant WHERE npc_id = ?", (npc_id,))
            self.out.entering.append(npc_id)

    # Training

    def training_start(self, npc_id: int) -> None:
        place = self.conn.execute("DELETE FROM applicant WHERE npc_id = ?"
                                  " RETURNING occupation, reasons", (npc_id,)).fetchone()
        if place is None or not self._lives(npc_id):
            return
        occupation, reasons = place
        self.conn.execute(PUT["education"], (npc_id, self.now, occupation, None, None))
        self.out.tell("training_start", npc_id, reasons=reasons)
        start = self.now // DAY
        end = calendar.last_day(_year(self.now) + OCCUPATIONS[occupation].training)
        self._later(doubt_day(self.seed, npc_id, start, end), ENDING, "training_doubt", npc_id)
        self._later(end, ENDING, "training_end", npc_id)

    def training_doubt(self, npc_id: int) -> None:
        person, course = self._person(npc_id), self._open(npc_id, False)
        if person is None or course is None:
            return
        learning = _learning(person)
        if draw(self.seed, npc_id, "leave training", course[0] // DAY) < (
                1 - self.rules["training_finished"]) * job_rules.tilt(
                    [(-points, reason) for points, reason in learning]):
            self._end(npc_id, *course, False)
            self.out.tell("training_leave", npc_id, reasons=job_rules.strongest(learning))

    def training_end(self, npc_id: int) -> None:
        course = self._open(npc_id, False)
        if course and self._lives(npc_id):
            self._end(npc_id, *course, True)
            self.out.tell("training_finish", npc_id)

    def _end(self, npc_id: int, started: int, occupation: int, completed: bool) -> None:
        self.conn.execute(PUT["education"],
                          (npc_id, started, occupation, self.now, int(completed)))
        self.conn.execute(PUT["proficiency"], (npc_id, occupation, taught(
            occupation, (self.now - started) / YEAR, completed), 0, int(completed)))
        self.out.entering.append(npc_id)


def step(conn, seed: int, rules: dict, now: int, kind: str, subject: int) -> Outcome:
    """Do one dated thing, and say what follows from it."""
    working = _Step(conn, seed, rules, now)
    assert kind in KINDS
    getattr(working, kind)(subject)
    return working.out
