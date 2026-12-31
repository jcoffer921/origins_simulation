"""Workplaces that grow, shrink, close and open (step A, part 2).

Twice a year a workplace compares its posts with its need: the share it served when the world was
made, times how much the needs of the people within reach have changed since, times a level of its
own that drifts slowly around 1. **It reads the ages of those people and its own posts, and nothing
else.** Who works, who looks, for how long and who anyone is are never read here (EMP-32).

The rule exists once: both versions of the engine call `step`, after writing down the posts and
vacancies they hold in memory. It writes what only it uses. What touches a job or a vacancy comes
back in the outcome, for the engine to do.
"""
import bisect
import dataclasses
import json
from operator import mul

from origin.engine import places, scheduler, shifts
from origin.engine.clock import DAY, YEAR
from origin.engine.occupations import OCCUPATIONS
from origin.engine.rng import draw, draw_int
from origin.store.work import GIVEN_UP, PUT, RESERVED, SHRANK, SHUT

REVIEWING = 11  # the order within one second: hiring.py
KINDS = ("workplace_review", "workplace_closed", "workplace_missing")
HALF = YEAR // 2
WHOLE = 1000  # shares are kept in thousandths of a post


@dataclasses.dataclass
class Outcome:
    """What the engine does next, in this order."""
    # (kind, the person it is about or None, payload, everyone working there)
    events: list[tuple[str, int | None, str, list[int]]] = dataclasses.field(default_factory=list)
    cut: list[tuple[int, int, int | None]] = dataclasses.field(default_factory=list)
    # Empty posts that end now: (post, why, which of the events).
    notices: list[tuple[int, int, int, int, int]] = dataclasses.field(default_factory=list)
    # Held posts that end later: (post, holder, when, why, which of the events).
    opened: list[int] = dataclasses.field(default_factory=list)  # new posts to advertise
    later: list[tuple[int, int, str, int]] = dataclasses.field(default_factory=list)

    def tell(self, kind: str, npc_id: int | None, staff=(), **payload) -> int:
        self.events.append((kind, npc_id, json.dumps(payload, sort_keys=True), list(staff)))
        return len(self.events) - 1


class Served:
    """The people within each reach, by age alone, and what they need."""

    def __init__(self, conn, demand: dict):
        self.starts, needs = demand["ages"], demand["needs"]  # the first age of each group
        self.needs = {o.id: needs.get(o.name, needs["other"]) for o in OCCUPATIONS.values()}
        self._births: dict[int, list[int]] = {}
        for reach, born in conn.execute(
                "SELECT COALESCE(r.parent_id, r.id), n.birth_time FROM npc n JOIN region r"
                " ON r.id = n.region_id WHERE n.death_time IS NULL ORDER BY n.birth_time"):
            self._births.setdefault(reach, []).append(born)
        self._start: dict[int, list[int]] = {}
        for reach, number in conn.execute(
                "SELECT reach, number FROM people_served ORDER BY reach, age_group"):
            self._start.setdefault(reach, []).append(number)
        self._needed = {(reach, occupation): sum(map(mul, start, needs))  # when the world was made
                        for reach, start in self._start.items()
                        for occupation, needs in self.needs.items()}

    def after(self, what) -> None:
        """Births and deaths, as a command told them (changed.py)."""
        for _, born, reach in what.died:
            births = self._births[reach]
            del births[bisect.bisect_left(births, born)]
            if not births:
                del self._births[reach]
        for _, born, reach in what.born:
            bisect.insort(self._births.setdefault(reach, []), born)

    def reaches(self) -> list[int]:
        return sorted(self._births)

    def groups(self, reach: int, now: int) -> list[int]:
        births = self._births.get(reach, [])
        reached = [bisect.bisect_right(births, now - age * YEAR) for age in self.starts] + [0]
        return [older - oldest for older, oldest in zip(reached, reached[1:])]

    def changed(self, reach: int, occupations, now: int) -> dict[int, float]:
        """How many times as large each need is as when the world was made."""
        groups, found = self.groups(reach, now), {}
        for occupation in occupations:
            before = self._needed.get((reach, occupation))
            found[occupation] = (sum(map(mul, groups, self.needs[occupation])) / before
                                 if before else 1.0)
        return found


def compare(want: dict[int, float], have: dict[int, int], most: float,
            not_yet=(), taken_over=None) -> list[tuple[int, int]]:
    """Which posts to open, (occupation, 1), or to close, (occupation, -1). Nothing changes for less
    than one full post in all, and at most `most` of the posts change at once, or one. What is
    lacking in an occupation that may not be opened yet is left out. The whole posts in the need
    `taken_over` from closures come on top of `most`, for the occupations it is in."""
    have = {o: have.get(o, 0) for o in sorted({*want, *have})}
    want = {o: min(want.get(o, 0), have[o]) if o in not_yet else want.get(o, 0) for o in have}
    held = sum(have.values())
    gap = round(sum(want.values()) - held, 6)
    towards, found = 1 if gap > 0 else -1, []
    taken = {o: need for o, need in (taken_over or {}).items() if o not in not_yet and gap > 0}
    ordinary, extra = max(1, int(most * held)), int(round(sum(taken.values()), 6))
    for _ in range(int(abs(gap))):
        beyond = {o for o in taken if extra and taken[o] > 0 and want[o] > have[o]}
        choice = [o for o in have if towards > 0 or have[o]] if ordinary else sorted(beyond)
        if not choice:
            break
        occupation = max(choice, key=lambda o: (towards * (want[o] - have[o]), -o))
        if occupation in beyond:
            taken[occupation] -= 1
            extra -= 1
        else:
            ordinary -= 1
        have[occupation] += towards
        found.append((occupation, towards))
    return found


class _Step:
    def __init__(self, conn, seed: int, rules: dict, now: int, served: Served):
        self.conn, self.seed, self.rules, self.now, self.served = (
            conn, seed, rules["demand"], now, served)
        self.schedules = rules.get("schedules")  # none in a world made before J1
        self.places = rules.get("places")  # none in one from before J2a
        self.out = Outcome()

    # The need

    def _wants(self, place: int, reach: int, level: float) -> tuple[dict, dict]:
        """The posts it wants now, and the need taken over from closures since its last review."""
        shares = self._shares(place)
        changed = self.served.changed(reach, [row[0] for row in shares], self.now)
        return ({occupation: share * changed[occupation] * level / WHOLE
                 for occupation, share, _ in shares},
                {occupation: taken * changed[occupation] / WHOLE
                 for occupation, _, taken in shares if taken})

    def _shares(self, place: int) -> list[tuple[int, int, int]]:
        return self.conn.execute("SELECT occupation, share, taken_over FROM workplace_need"
                                 " WHERE workplace_id = ? ORDER BY occupation", (place,)).fetchall()

    def _about(self, place: int) -> tuple:
        """(region, reach, sector, name)"""
        return self.conn.execute(
            "SELECT w.region_id, COALESCE(r.parent_id, r.id), w.sector, w.name FROM workplace w"
            " JOIN region r ON r.id = w.region_id WHERE w.id = ?", (place,)).fetchone()

    def _kind(self, place: int) -> str | None:
        """None in a world without kinds of places, which goes by sector."""
        return places.kind_of(self.conn, place) if self.places else None

    def _never_closes(self, place: int) -> bool:
        never = self.rules.get("never_close", ())
        return bool(never) and (self._kind(place) or self._about(place)[2]) in never

    # Twice a year

    def workplace_review(self, place: int) -> None:
        turn, level = self.conn.execute(
            "SELECT reviews + 1, level FROM workplace_level WHERE workplace_id = ?",
            (place,)).fetchone()
        posts = self.conn.execute(
            "SELECT id, occupation, holder_id, since, holder_id IS NULL AND EXISTS (SELECT 1"
            " FROM vacancy v WHERE v.post_id = post.id AND v.state = ?), cut_at IS NULL FROM post"
            " WHERE workplace_id = ? AND (cut_at IS NULL OR cut_why = ? AND cut_at > ?)"
            " ORDER BY id", (RESERVED, place, GIVEN_UP, self.now - round(
                self.rules["not_again_years"] * YEAR))).fetchall()
        given_up = {post[1] for post in posts if not post[5]}
        posts = [post for post in posts if post[5]]
        if posts and draw(self.seed, place, "closure", turn) < self.rules["closing"] / 2 and (
                not self._never_closes(place)):
            return self._close(place, posts)
        level = (1 + self.rules["keep"] * (level - 1)
                 + self.rules["drift"] * (2 * draw(self.seed, place, "drift", turn) - 1))
        self.conn.execute("UPDATE workplace_level SET reviews = ?, level = ?"
                          " WHERE workplace_id = ?", (turn, level, place))
        self.out.later.append((self.now + HALF, REVIEWING, KINDS[0], place))

        kept: dict[int, list[tuple]] = {}
        for post in posts:
            _, occupation, holder, since, agreed, _ = post
            if (holder is None and not agreed
                    and self.now - since >= self.rules["give_up_years"] * YEAR):
                self.out.cut.append((post[0], GIVEN_UP, None))
                given_up.add(occupation)
            else:
                kept.setdefault(occupation, []).append(post)
        wants, taken_over = self._wants(place, self._about(place)[1], max(0.0, level))
        if taken_over:  # it counts at this review and at no other
            self.conn.execute("UPDATE workplace_need SET taken_over = 0 WHERE workplace_id = ?",
                              (place,))
        for number, (occupation, towards) in enumerate(compare(
                wants, {occupation: len(own) for occupation, own in kept.items()},
                self.rules["most"], given_up, taken_over)):
            if towards > 0:
                self._open(place, place, occupation, 100 * turn + number)
            else:
                self._shrink(place, occupation, kept[occupation])

    def _open(self, place: int, like: int, occupation: int, occurrence: int) -> None:
        """A new post, of the grade of one that `like` has had in this occupation."""
        grades = [row[0] for row in self.conn.execute(
            "SELECT grade FROM post WHERE workplace_id = ? AND occupation = ? ORDER BY id",
            (like, occupation))] or [0]
        grade = grades[draw_int(self.seed, place, f"grade:{occupation}", occurrence, len(grades))]
        post = self.conn.execute("SELECT MAX(id) + 1 FROM post").fetchone()[0]
        self.conn.execute(PUT["post"], (post, place, occupation, grade, None, 0, None, self.now,
                                        None, None))
        if self.schedules:
            shifts.give(self.conn, self.schedules, place, occupation, post, self.now)
        self.out.opened.append(post)

    def _least_missed(self, place: int, occupation: int, posts: list[tuple]) -> tuple[list[tuple], float]:
        """(the posts that take the fewest covered hours of an essential service with them, how many
        hours a week). The first service counts before the next. Who holds a post is not read."""
        crew = shifts.crew_of(self.conn, place, occupation)
        known = [post for post in posts if post[0] in crew]
        if len(known) < len(posts):
            return posts, 0.0
        lost = shifts.losses(self.schedules, occupation, shifts.services_of(self.conn, place),
                             [crew[post[0]] for post in known])  # without those cut a moment ago
        least = min(lost)
        return [post for post, hours in zip(posts, lost) if hours == least], sum(least)

    def _shrink(self, place: int, occupation: int, all_posts: list[tuple]) -> None:
        """One post of one occupation ends: of those whose hours are missed least, the one that has
        been empty for longest, then one whose hire has not begun, and then the post of whoever has
        been there for the shortest time. A draw settles a tie. Nothing else about anyone counts."""
        posts, hours = all_posts, 0.0
        if self.schedules:
            posts, hours = self._least_missed(place, occupation, all_posts)
        empty = [post for post in posts if post[2] is None]
        if empty:
            going = min(empty, key=lambda post: (post[4], post[3], post[0]))
            self.out.cut.append((going[0], SHRANK, None))
        else:
            going = max(posts, key=lambda post: (post[3], draw(self.seed, post[2], "let go",
                                                               post[3])))
            ends = self.now + self.rules["notice_days"] * DAY
            event = self.out.tell("post_cut", going[2], post=going[0], ends=ends)
            self.out.notices.append((going[0], going[2], ends, SHRANK, event))
        if self.schedules:
            self.conn.execute("INSERT INTO staffing_choice VALUES (?, ?, ?, ?)",
                              (going[0], self.now, shifts.CUT, round(hours, 2)))
        all_posts.remove(going)

    # Closing, and who serves its people then

    def _close(self, place: int, posts: list[tuple]) -> None:
        ends = self.now + self.rules["notice_days"] * DAY
        self.conn.execute("UPDATE workplace SET closing_at = ? WHERE id = ?", (ends, place))
        staff = [row[0] for row in self.conn.execute(  # those with notice of a cut are still here
            "SELECT holder_id FROM post WHERE workplace_id = ? AND holder_id IS NOT NULL"
            " ORDER BY holder_id", (place,))]
        event = self.out.tell("closure", None, staff, workplace=place, closes=ends)
        for post, _, holder, *_ in posts:
            if holder is None:
                self.out.cut.append((post, SHUT, event))
            else:
                self.out.notices.append((post, holder, ends, SHUT, event))
        self.out.later.append((ends, REVIEWING, KINDS[1], place))

    def workplace_closed(self, place: int) -> None:
        """The day it closes: its need passes to the others of its kind in town, or before J2a to those of
        its sector within reach."""
        if not self._pass_on(place):
            self._wait(place)

    def _wait(self, place: int) -> None:
        self.out.later.append((self.now + self.rules["unserved_days"] * DAY, REVIEWING, KINDS[2],
                               place))

    def _others(self, place: int) -> list[int]:
        """Who could serve its people instead."""
        town, reach, sector, _ = self._about(place)
        if kind := self._kind(place):
            rows = self.conn.execute(
                "SELECT w.id FROM workplace w JOIN workplace_kind k ON k.workplace_id = w.id"
                " WHERE w.region_id = ? AND k.kind = ? AND w.closing_at IS NULL ORDER BY w.id", (town, kind))
        else:
            rows = self.conn.execute(
                "SELECT w.id FROM workplace w JOIN region r ON r.id = w.region_id"
                " WHERE COALESCE(r.parent_id, r.id) = ? AND w.sector = ? AND w.closing_at IS NULL"
                " ORDER BY w.id", (reach, sector))
        return [row[0] for row in rows]

    def _pass_on(self, place: int) -> bool:
        others = self._others(place)
        for occupation, share, _ in self._shares(place) if others else ():
            part, over = divmod(share, len(others))
            self.conn.executemany(
                "INSERT INTO workplace_need (workplace_id, occupation, share, taken_over)"
                " VALUES (?1, ?2, ?3, ?3) ON CONFLICT (workplace_id, occupation) DO UPDATE"
                " SET share = share + ?3, taken_over = taken_over + ?3",
                [(other, occupation, part + (number < over))
                 for number, other in enumerate(others)])
        if others and self.schedules:
            shifts.pass_on(self.conn, self.schedules, place, others, self.now)
        if others:
            self.conn.execute("DELETE FROM workplace_need WHERE workplace_id = ?", (place,))
        return bool(others)

    def workplace_missing(self, place: int) -> None:
        """Nobody has served its people for a while. If they still need a whole post, a new
        workplace opens where the old one was."""
        if self._pass_on(place):
            return
        region, reach, sector, name = self._about(place)
        wants, _ = self._wants(place, reach, 1.0)
        if sum(wants.values()) < 1:
            return self._wait(place)
        new = self.conn.execute("SELECT MAX(id) + 1 FROM workplace").fetchone()[0]
        self.conn.execute("INSERT INTO workplace VALUES (?, ?, ?, ?, NULL)",
                          (new, region, sector, self._new_name(place, new, region, reach, name)))
        if kind := self._kind(place):  # another business at the same property
            used, = self.conn.execute("SELECT property_id FROM workplace_kind WHERE workplace_id = ?",
                                      (place,)).fetchone()
            places.put(self.conn, new, kind, used, places.owner(self.places, self.seed, new, kind))
        self.conn.execute("INSERT INTO workplace_level VALUES (?, 0, 1.0)", (new,))
        self.conn.execute("UPDATE workplace_need SET workplace_id = ?, taken_over = 0"
                          " WHERE workplace_id = ?", (new, place))
        if self.schedules:
            shifts.replace(self.conn, place, new, self.now)
        self.out.tell("workplace_opened", None, workplace=new)
        # As many whole posts as the need holds, the largest remainders first.
        posts = {occupation: int(want) for occupation, want in wants.items()}
        for occupation in sorted(wants, key=lambda o: (posts[o] - wants[o], o))[
                :int(round(sum(wants.values()), 6)) - sum(posts.values())]:
            posts[occupation] += 1
        for occupation, count in posts.items():
            for turn in range(count):
                self._open(new, place, occupation, turn)
        self.out.later.append((self.now + HALF, REVIEWING, KINDS[0], new))


    def _new_name(self, place: int, new: int, region: int, reach: int, name: str) -> str:
        if kind := self._kind(place):
            used = {row[0] for row in self.conn.execute(
                "SELECT w.name FROM workplace w JOIN region r ON r.id = w.region_id"
                " WHERE COALESCE(r.parent_id, r.id) = ?", (reach,))}
            town, = self.conn.execute("SELECT name FROM region WHERE id = ?", (region,)).fetchone()
            return places.name(self.places, self.seed, new, kind, town, used)
        like = name.rpartition(" ")[0]
        number = 1 + max(int(row[0].rpartition(" ")[2]) for row in self.conn.execute(
            "SELECT name FROM workplace WHERE substr(name, 1, ?) = ?", (len(like) + 1, like + " ")))
        return f"{like} {number}"


def step(conn, seed: int, rules: dict, now: int, served: Served, kind: str, place: int) -> Outcome:
    """One date in the life of one workplace. `kind` is one of KINDS."""
    found = _Step(conn, seed, rules, now, served)
    getattr(found, kind)(place)
    return found.out


def begin(store, rules: dict) -> None:
    """For a new world: the posts there are and the ages of the people are the starting point, and
    every workplace gets a day of its own for its first review."""
    conn, now = store.conn, store.sim_time
    served = Served(conn, rules["demand"])
    conn.executemany("INSERT INTO people_served VALUES (?, ?, ?)", [
        (reach, group, number) for reach in served.reaches()
        for group, number in enumerate(served.groups(reach, now))])
    conn.execute("INSERT INTO workplace_need (workplace_id, occupation, share)"
                 " SELECT workplace_id, occupation, ? * COUNT(*) FROM post WHERE cut_at IS NULL"
                 " GROUP BY 1, 2", (WHOLE,))
    conn.execute("INSERT INTO workplace_level SELECT id, 0, 1.0 FROM workplace")
    if rules.get("schedules"):
        shifts.begin(conn, rules["schedules"])
    scheduler.schedule_many(store, [
        (now + 1 + draw_int(store.seed, place, "first review", 0, HALF), REVIEWING, KINDS[0], place)
        for place, in conn.execute("SELECT id FROM workplace ORDER BY id").fetchall()])
