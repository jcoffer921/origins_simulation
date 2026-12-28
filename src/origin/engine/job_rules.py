"""How one person sees work: pure rules, with no database and no page.

Every random part is keyed to the person and the opening, so looking twice never changes a
mind by chance. Sex, orientation, ancestry and age never enter a score or a ranking. All
weights are PROTOTYPE values.
"""
import functools
import hashlib

from origin.engine import aspirations, calendar
from origin.engine.clock import DAY, YEAR
from origin.engine.occupations import GRADE_YEARS, OCCUPATIONS, allowed, pay
from origin.engine.rng import draw
from origin.store.work import LOOKING, OUT, RETIRED, WORKING

# Reasons 1 to 9; 10 and above are the person's own aspirations, by number.
SKILL, APTITUDE, PAY, TRAVEL, FAMILIAR, BELIEF = 1, 2, 3, 4, 5, 6
MEANS, LENGTH, WORKED = 7, 8, 9
REASONS = {SKILL: "skill", APTITUDE: "aptitude", PAY: "pay", TRAVEL: "travel",
           FAMILIAR: "familiar kind of work", BELIEF: "belief", MEANS: "household means",
           LENGTH: "length of training", WORKED: "years worked"}
OWN_ASPIRATION = 10
ASPIRATIONS_LIMIT = 20  # what all of someone's aspirations together can add or take away
YOUNGEST = 16  # CONFIRMED (N-011): nobody looks for work, applies or starts a job before this
RETIRES_FROM = 60  # CONFIRMED (N-011): stopping work earlier is leaving, never retiring
MOST = 1.6  # no one's own circumstances raise a yearly chance by more than this
HELPING = {o.id for o in OCCUPATIONS.values() if o.sector in (
    "Healthcare", "Education", "Social services", "Public safety")}


_PERCENT = bytes(value * 100 // 256 for value in range(256))


@functools.lru_cache(maxsize=200_000)
def aptitude(seed: int, npc_id: int) -> bytes:
    """What comes easily, 0 to 99 for each occupation. Inborn, so it is never stored."""
    return hashlib.shake_128(f"{seed}:{npc_id}:aptitude".encode()).digest(
        len(OCCUPATIONS) + 1).translate(_PERCENT)


def first_working_time(born: int, years: int = YOUNGEST) -> int:
    """The first second of the sixteenth birthday, or of another."""
    birthday = calendar.add_years(born, years)
    return birthday - birthday % DAY


def old_enough(born: int, now: int, years: int = YOUNGEST) -> bool:
    lived = now - born - years * YEAR
    # Only within a few days of the birthday does the calendar have to be asked.
    return lived > 0 if abs(lived) > 3 * DAY else now >= first_working_time(born, years)


def next_thought_of_retiring(born: int, now: int) -> int:
    """The next birthday, from the sixtieth on."""
    return calendar.add_years(born, max(RETIRES_FROM, calendar.age(born, now) + 1))


class Person:
    """Everything about one grown person that a choice about work may read."""
    __slots__ = ("id", "home", "reach", "born", "state", "since", "last_post", "accepted",
                 "ambition", "adaptability", "means", "beliefs", "aspirations", "skills", "job",
                 "searching", "applied", "aptitude", "scores", "open_to", "scores_until", "bar_score")

    def __init__(self, seed: int, row: tuple):
        (self.id, self.home, self.reach, self.born, self.state, self.since, self.last_post,
         self.accepted, self.ambition, self.adaptability, self.means, *self.beliefs) = row
        self.aptitude = aptitude(seed, self.id)
        self.aspirations: list[tuple] = []  # (number, entry, target, importance, commitment)
        self.skills: dict[int, list] = {}  # occupation -> [taught, worked, qualified]
        self.job: list | None = None  # the present row of `job`, with the place added last
        self.searching: int | None = None
        self.applied: dict[int, object] = {}  # vacancy id -> application
        self.forget()

    def forget(self) -> None:
        """Work or skill changed, so every score must be worked out again."""
        self.scores, self.open_to, self.scores_until, self.bar_score = {}, None, 0, None


def years(person: Person, occupation: int, now: int) -> int:
    """Whole years in an occupation, the present job included."""
    skill = person.skills.get(occupation)
    worked = skill[1] if skill else 0
    if person.job and person.job[4] == occupation:
        worked += now - person.job[1]
    return worked // YEAR


def proficiency(person: Person, occupation: int, now: int) -> int:
    """0 to 100, earned by training and work. Aptitude is kept apart (N-011)."""
    skill = person.skills.get(occupation)
    return min(100, (skill[0] if skill else 0) + min(60, 6 * years(person, occupation, now)))


def meets(person: Person, occupation: int, grade: int, now: int) -> bool:
    if not old_enough(person.born, now):
        return False
    skill = person.skills.get(occupation)
    return allowed(occupation, grade, bool(skill and skill[2]), years(person, occupation, now))


def travel(person: Person) -> int:
    """What working in another settlement costs them. Belief about place: 0 is "stay near
    home", 100 is "go where the opportunity is"."""
    return 12 - round(4 * person.adaptability) - person.beliefs[6] * person.beliefs[7] // 2000


def parts(person: Person, occupation: int, grade: int, away: bool, now: int) -> list[tuple]:
    """(points, reason) for one kind of job, as this person sees it."""
    wage = pay(occupation, grade)
    skill = person.skills.get(occupation)
    found = [(proficiency(person, occupation, now) // 5, SKILL),
             (person.aptitude[occupation] // 10, APTITUDE),
             (wage * (3 + max(0, 4 - person.means)), PAY)]
    if away:
        found.append((-travel(person), TRAVEL))
    if skill and (skill[1] or skill[2]):
        found.append((8, FAMILIAR))
    if occupation in HELPING:
        found.append(((person.beliefs[8] - 50) * person.beliefs[9] // 1000, BELIEF))
    for number, entry, target, importance, commitment in person.aspirations:
        towards = aspirations.step(entry, target, occupation, grade)
        if towards:
            points = towards * importance // 20
            if towards > 0 and (away or wage < 3):
                points += commitment // 20  # commitment makes a cost easier to accept
            found.append((points, OWN_ASPIRATION + number))
    return found


def total(found: list[tuple]) -> int:
    own = sum(points for points, reason in found if reason >= OWN_ASPIRATION)
    return (sum(points for points, reason in found if reason < OWN_ASPIRATION)
            + max(-ASPIRATIONS_LIMIT, min(ASPIRATIONS_LIMIT, own)))


def strongest(found: list[tuple]) -> str:
    """The three parts that counted most, whether for or against, as `reason:points`."""
    ranked = sorted((row for row in found if row[0]), key=lambda row: (-abs(row[0]), row[1]))
    return ",".join(f"{reason}:{points}" for points, reason in ranked[:3])


def score(person: Person, occupation: int, grade: int, away: bool, now: int) -> int | None:
    """None if they do not meet the requirements."""
    if not meets(person, occupation, grade, now):
        return None
    return total(parts(person, occupation, grade, away, now))


def opening_key(post_id: int, opening: int) -> str:
    return f"{post_id}:{opening}"


def feeling(seed: int, npc_id: int, key: str) -> int:
    """-12 to 12: what no fact explains about how one opening strikes one person."""
    return int(draw(seed, npc_id, "want", key) * 25) - 12


def refresh(person: Person, now: int) -> None:
    """Forget scores that the passing of time has changed: another whole year of work."""
    if now >= person.scores_until:
        person.scores, person.open_to, person.bar_score = {}, None, None
        person.scores_until = next_change(person, now)


def bar(seed: int, person: Person, rules: dict, now: int) -> int:
    """What a job must be worth to this person before they act on it."""
    if person.job is None:
        return rules["seeker_bar"] + 3 * (person.means - 3)
    refresh(person, now)
    if person.bar_score is None:
        job = person.job
        settled = int(draw(seed, person.id, "settled", job[1]) * 25) - 12
        # Belief about risk: 0 is "keep what is safe", 100 is "take the chance".
        safe = (50 - person.beliefs[4]) * person.beliefs[5] // 1000
        person.bar_score = settled + safe + total(parts(
            person, job[4], held_grade(job), job[-1] != person.home, now))
    return person.bar_score + rules["stay_bonus"]


def held_grade(job) -> int:
    """The grade someone holds in a present job."""
    return 2 if job[7] is not None else max(1, job[5]) if job[6] is not None else job[5]


def next_change(person: Person, now: int) -> int:
    """When time alone will next change what someone can do: their next whole year of work."""
    if person.job is None:
        return 2**62
    skill = person.skills.get(person.job[4])
    worked = (skill[1] if skill else 0) + now - person.job[1]
    return now + YEAR - worked % YEAR


def next_offer(worked: int, now: int) -> int:
    """When an employer may next offer the experienced grade, to someone who has worked this long
    in the occupation: on a whole year of it, and never before the second (CONFIRMED)."""
    return now + max(GRADE_YEARS[1], worked // YEAR + 1) * YEAR - worked


def declining(means: int, beliefs, aims, occupation: int) -> list[tuple]:
    """(points, reason) for staying at the initial grade when offered the next. Belief about work:
    0 is "a living", 100 is "worth doing for itself"."""
    found = [(10 * (means - 3), MEANS), ((50 - beliefs[0]) * beliefs[1] // 125, BELIEF)]
    for number, entry, target, importance, _ in aims:
        gain = (aspirations.step(entry, target, occupation, 1)
                - aspirations.step(entry, target, occupation, 0))
        if gain:
            found.append((-gain * importance // 10, OWN_ASPIRATION + number))
    return found


def promotion(seed: int, rules: dict, npc_id: int, occupation: int, worked: int, means: int,
              beliefs, aims) -> tuple[bool, str] | None:
    """What comes of this whole year of work, the `worked`th: None without an offer, or whether
    they accept it, and why. Both versions of the engine ask here: the rule exists once."""
    key = f"{occupation} {worked}"
    if draw(seed, npc_id, "promotion", key) >= by_age(worked, rules["promotion"]):
        return None
    why = declining(means, beliefs, aims, occupation)
    declines = draw(seed, npc_id, "decline promotion", key) < (
        rules["promotion_declined"] * tilt(why))
    return not declines, strongest(why)


def ranking(person: Person, occupation: int, now: int) -> int:
    """An employer's view, in whole points from 0 to 100."""
    return (60 * proficiency(person, occupation, now)
            + 200 * min(10, years(person, occupation, now))
            + 20 * person.aptitude[occupation]) // 100


def by_age(age: float, table) -> float:
    """The value for the last starting age, or year, reached."""
    found = table[0][1]
    for since, value in table:
        if age < since:
            break
        found = value
    return found


def rate(rules: dict, state: int, accepted: bool, born: int, since: int, now: int) -> float:
    """How often a year someone's own initiative turns to work, before who they are counts.
    The generated past uses the same numbers for coming back."""
    if accepted:
        return rules["reconsider"]
    age = (now - born) / YEAR
    if state == WORKING:
        return by_age(age, rules["look"])
    if state == LOOKING:
        return rules["stop_looking"]
    if state == RETIRED:
        return rules["return_retired"]
    assert state == OUT
    return by_age((now - since) / YEAR, rules["return"]) * by_age(age, rules["older"])


def likely(rules: dict, stands: tuple, average: int, now: int) -> float:
    """The same chance for one firing of a timer that comes about every `average` seconds."""
    state, since, born, accepted = stands
    return rate(rules, state, accepted is not None, born, since, now) * average / YEAR


def tilt(found: list[tuple], usual: int = 0) -> float:
    """How much more or less likely than average these points make a choice: one per cent for
    each point above `usual`, what the average person has."""
    return min(MOST, max(0.4, 1 + (sum(points for points, _ in found) - usual) / 100))


def leaves(rules: dict, stands: tuple, average: int, now: int) -> float:
    """The chance of leaving work with no other job, for one firing, as `likely` is for looking.
    Whoever has accepted a job stays until it starts."""
    state, _, born, accepted = stands
    if state != WORKING or accepted is not None:
        return 0.0
    return by_age((now - born) / YEAR, rules["leave"]) * average / YEAR


def may_act(rules: dict, stands: tuple, average: int, now: int, roll: float) -> str | None:
    """What a firing could lead to for the most driven person: "look", "leave" or nothing. One
    roll serves both, from opposite ends, so nobody does both at once."""
    if roll < likely(rules, stands, average, now) * MOST:
        return "look"
    if roll >= 1 - leaves(rules, stands, average, now) * MOST:
        return "leave"
    return None


def _aims(person: Person, now: int) -> list[tuple]:
    """What the present job does for someone's own aspirations, counted against giving it up."""
    job, found, room = person.job, [], ASPIRATIONS_LIMIT
    for number, entry, target, importance, _ in person.aspirations:
        points = aspirations.step(entry, target, job[4], held_grade(job)) * importance // 20
        points = max(-room, min(room, points))
        if points:
            found.append((-points, OWN_ASPIRATION + number))
            room -= abs(points)
    return found


def leaving(person: Person, now: int) -> list[tuple]:
    """(points, reason) for giving up a job with no other. Belief about work: 0 is "a living",
    100 is "worth doing for itself". Belief about risk: 100 is "take the chance"."""
    work, sure, _, _, risk, bold = person.beliefs[:6]
    return [(5 * person.means, MEANS),
            (((50 - work) * sure + (risk - 50) * bold) // 250, BELIEF), *_aims(person, now)]


def retiring(person: Person, now: int) -> list[tuple]:
    """(points, reason) for retiring, for someone of 60 or more, in work or out of it."""
    worked = sum(skill[1] for skill in person.skills.values())
    if person.job:
        worked += now - person.job[1]
    return [(8 * person.means, MEANS), (min(50, worked // YEAR), WORKED),
            ((50 - person.beliefs[0]) * person.beliefs[1] // 125, BELIEF),
            *((-(importance // 20), OWN_ASPIRATION + number)
              for number, _, _, importance, _ in person.aspirations)]


def circumstances(person: Person) -> float:
    """Who they are: about 1 on average, never above MOST."""
    drive = (person.ambition - 0.5) * 0.5 + (person.beliefs[0] - 50) * person.beliefs[1] / 20_000
    need = (3 - person.means) * 0.1
    push = drive + need + (0.05 if person.aspirations else -0.05)
    if person.state == LOOKING and person.accepted is None:
        push = -push  # the same things keep someone looking
    return min(MOST, max(0.4, 1 + push))
