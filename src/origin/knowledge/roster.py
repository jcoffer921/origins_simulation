"""Who covered the essential services of a workplace on a finished day, and what was missing (J1).

For developers and reports only. It reads the whereabouts rule, so no page of the player may use it.

Everybody qualified who is on duty is given to one service at a time, in the order in which the
workplace lists them, and never to two. Whoever comes early to relieve somebody counts from the
beginning of their own shift, so a handover never looks like one person more. Whoever is on call is named, but nothing says that they came.
All times are quarter hours since midnight, from the first up to but not including the last.
"""
from origin.engine import shifts
from origin.engine.clock import DAY
from origin.engine.days import WORK, Days
from origin.engine.occupations import OCCUPATIONS

_NUMBER = {o.name: o.id for o in OCCUPATIONS.values()}


def _qualified(rule: Days, npc_id: int, occupation: int) -> bool:
    if not OCCUPATIONS[occupation].training:
        return True
    return rule.conn.execute("SELECT 1 FROM proficiency WHERE npc_id = ? AND occupation = ? AND qualified",
                             (npc_id, occupation)).fetchone() is not None


def _jobs(rule: Days, place: int, day: int) -> list:
    return [job for job in rule.staff.get(place, ()) if job.started < (day + 1) * DAY
            and (job.ended is None or job.ended > day * DAY)]


def _there(rule: Days, place: int, day: int, jobs: list) -> dict[int, list[tuple]]:
    """occupation -> [(from, to, who, as planned)] of the qualified. `planned` also has the hours in
    which somebody was called away by a small moment."""
    found: dict[int, list[tuple]] = {}
    for job in jobs:
        if not _qualified(rule, job.npc, job.occupation):
            continue
        shift = rule.shift_of(job.post, day)
        early = rule._saved_hours(job.post, day) if shift and rule.schedules["patterns"][shift.pattern].get("relief") else None
        for planned, stays in ((True, rule._duties(job.npc, day)), (False, rule.day(job.npc, day) or ())):
            found.setdefault(job.occupation, []).extend(
                (one.start + bool(early and one.start == early[0]), one.end, job.npc, planned)
                for one in stays if one.doing == WORK and one.place == place)
    return found


def _posts(rule: Days, place: int, day: int) -> list[tuple]:
    return rule.conn.execute(
        "SELECT p.id, p.occupation FROM post p JOIN post_shift s ON s.post_id = p.id WHERE p.workplace_id = ?"
        " AND s.from_at < ? AND (p.cut_at IS NULL OR p.cut_at > ?) ORDER BY p.id",
        (place, (day + 1) * DAY, day * DAY)).fetchall()


def _planned(rule: Days, post: int, day: int, quarter: int) -> bool:
    for begins, at in ((day, quarter), (day - 1, quarter + 96)):
        if begins >= 0 and (hours := rule._saved_hours(post, begins)):
            relief = rule.schedules["patterns"][rule.shift_of(post, begins).pattern].get("relief", False)
            if hours[0] + relief <= at < hours[1]:
                return True
    return False


def _waiting(rule: Days, place: int, number: int) -> bool:
    """Whether nobody has done its work yet since it closed: no place of its kind has been open in its town."""
    if not rule.kinds:
        return False
    town, _, closed = rule.places[place]
    return not any(
        other != place and row[0] == town and rule.kinds.kinds[other] == rule.kinds.kinds[place]
        and rule.opened.get(other, -1) < (number + 1) * DAY and (row[2] is None or row[2] > closed)
        for other, row in rule.places.items())


def day(rule: Days, place: int, number: int) -> list[dict]:
    """One entry for each service: what it needed, and in intervals who was there."""
    schedules = rule.schedules
    services = [(kind, schedules["services"][kind]) for kind, in rule.conn.execute(
        "SELECT kind FROM service WHERE workplace_id = ? AND from_at < ? ORDER BY rank",
        (place, (number + 1) * DAY))]
    opened, closing = rule.opened.get(place, -1), rule.places[place][2]
    gone = closing is not None and closing <= number * DAY
    if not services or opened >= (number + 1) * DAY or gone and not _waiting(rule, place, number):
        return []
    jobs = _jobs(rule, place, number)
    there, posts = _there(rule, place, number, jobs), _posts(rule, place, number)
    edges = {0, 96}
    for rows in there.values():
        edges |= {edge for row in rows for edge in row[:2]}
    for _, service in services:
        edges |= {edge for one in shifts.window(service) if one for edge in one}
    for post, _ in posts:
        for begins, off in ((number, 0), (number - 1, 96)):
            if begins >= 0 and (hours := rule._saved_hours(post, begins)):
                edges |= {min(96, max(0, hour - off)) for hour in (*hours, hours[0] + 1)}
    edges = sorted(edges)
    found = [{"service": kind, "level": service["level"], "need": {
        name: seats for name, (seats, _) in service["crew"].items()}, "intervals": [], "required": 0,
        "open": shifts.window(service)[(number + 3) % 7], "uncovered": 0} for kind, service in services]
    for start, end in zip(edges, edges[1:]):
        used: set[int] = set()
        for (kind, service), entry in zip(services, found):
            week = (number + 3) // 7 % shifts.call_weeks(schedules, service)
            if not entry["open"] or not entry["open"][0] <= start < entry["open"][1]:
                continue  # closed as planned, which is no shortage
            crew, missing, reasons = {}, {}, []
            for name, (seats, preferred) in service["crew"].items():
                occupation = _NUMBER[name]
                if service["level"] == shifts.ON_CALL:
                    free = [job.npc for job in jobs if job.occupation == occupation
                            and (shift := rule.shift_of(job.post, number)) and shift.call == week
                            and _qualified(rule, job.npc, occupation)
                            and job.started <= number * DAY + start * DAY // 96
                            and (job.ended is None or job.ended >= number * DAY + end * DAY // 96)]
                else:
                    free = list(dict.fromkeys(who for a, b, who, planned in there.get(occupation, ())
                                              if not planned and a <= start < b and who not in used))
                crew[name] = free[:max(seats, preferred)]
                used.update(crew[name] if service["level"] != shifts.ON_CALL else ())
                if len(crew[name]) < seats:
                    missing[name] = seats - len(crew[name])
                    reasons.append("its workplace has closed" if gone else _why(rule, service, occupation, jobs, posts, there, crew[name], used, number, start, week))
            entry["required"] += end - start
            entry["uncovered"] += (end - start) * bool(missing)
            last = entry["intervals"][-1] if entry["intervals"] else None
            now = {"crew": crew, "missing": missing, "reason": "; ".join(dict.fromkeys(reasons)) or None}
            if last and last["to"] == start and {key: last[key] for key in now} == now:
                last["to"] = end
            else:
                entry["intervals"].append({"from": start, "to": end, **now})
    return found


def _why(rule, service, occupation, jobs, posts, there, crew, used, number, start, week) -> str:
    if service["level"] == shifts.ON_CALL:
        planned = [post for post, kind in posts if kind == occupation and rule.shift_of(post, number).call == week]
        return "nobody holds the post on call this week" if planned else "no post is on call this week"
    if any(planned and a <= start < b and who not in used for a, b, who, planned in there.get(occupation, ())):
        return "called away for a moment"
    at = number * DAY + start * DAY // 96
    held = {job.post for job in jobs if job.started <= at and (job.ended is None or job.ended > at)}
    covering = [post for post, kind in posts if kind == occupation and _planned(rule, post, number, start)]
    if any(post not in held for post in covering):
        return "the post is empty"
    if any(job.post in covering and not _qualified(rule, job.npc, occupation) for job in jobs):
        return "whoever has the shift is not qualified"
    if len(covering) > len(crew):
        return "whoever is there is needed for something more urgent"
    return "no post has these hours"


def backup(rule: Days, place: int, number: int, occupation: str, quarter: int) -> list[int]:
    """Who of this occupation, at the other workplaces within reach, is on duty then and not needed by
    a service of their own. Potential help only: nothing says that they come or how long it takes."""
    kind, reach = _NUMBER[occupation], rule.conn.execute(
        "SELECT COALESCE(r.parent_id, r.id) FROM workplace w JOIN region r ON r.id = w.region_id"
        " WHERE w.id = ?", (place,)).fetchone()[0]
    found = []
    for other, in rule.conn.execute(
            "SELECT w.id FROM workplace w JOIN region r ON r.id = w.region_id"
            " WHERE COALESCE(r.parent_id, r.id) = ? AND w.id != ? ORDER BY w.id", (reach, place)):
        busy = {who for service in day(rule, other, number) if service["level"] != shifts.ON_CALL
                for one in service["intervals"] if one["from"] <= quarter < one["to"]
                for name, those in one["crew"].items() for who in those[:service["need"][name]]}
        there = _there(rule, other, number, _jobs(rule, other, number)).get(kind, ())
        found += dict.fromkeys(who for a, b, who, planned in there
                               if not planned and a <= quarter < b and who not in busy)
    return found
