"""Engine truth, for diagnosis. Read-only: nothing here is knowledge anyone gains."""
import datetime
import json
import sqlite3

from origin.engine import aspirations, calendar, places, theft, theft_proof
from origin.engine import days as whereabouts
from origin.engine.clock import DAY
from origin.engine.job_rules import first_working_time
from origin.engine.occupations import GRADES, OCCUPATIONS
from origin.engine.population import failed_checks
from origin.engine.rng import draw
from origin.knowledge import roster
from origin.store import encounters
from origin.store import work as codes
from origin.world.lines import ACTS, ANSWERS, SUBJECTS


def _rows(conn: sqlite3.Connection, sql: str, *values) -> list[dict]:
    cursor = conn.execute(sql, values)
    names = [column[0] for column in cursor.description]
    return [dict(zip(names, row)) for row in cursor.fetchall()]


def overview(conn: sqlite3.Connection) -> dict:
    scheduling = conn.execute("SELECT scheduling FROM world_policy").fetchone()[0]
    pages, page_size = (conn.execute(f"PRAGMA {name}").fetchone()[0]
                        for name in ("page_count", "page_size"))
    return {
        "save_bytes": pages * page_size,
        "failed_checks": failed_checks(conn, scheduling),
        "world": _rows(conn, "SELECT seed, sim_time, living, pregnancy_reserved,"
                             " restoration_reserved, cap FROM world")[0],
        "policy": _rows(conn, "SELECT * FROM world_policy")[0],
        "queue": _rows(conn, "SELECT kind, COUNT(*) AS items, MIN(due_time) AS next_due"
                             " FROM queue GROUP BY kind ORDER BY kind"),
        "timers": _rows(conn, "SELECT kind, SUM(occurrence - 1) AS fired,"
                              " COUNT(next_due) AS running FROM process"
                              " GROUP BY kind ORDER BY kind"),
        "levels": _rows(conn, "SELECT level, COUNT(*) AS people FROM npc"
                              " WHERE death_time IS NULL GROUP BY level ORDER BY level"),
        "work": {codes.STATES[row["state"]]: row["people"] for row in _rows(
            conn, "SELECT state, COUNT(*) AS people FROM worker GROUP BY state")},
        "vacancies": {codes.VACANCY[row["state"]]: row["number"] for row in _rows(
            conn, "SELECT state, COUNT(*) AS number FROM vacancy GROUP BY state")},
        "events": _rows(conn, "SELECT kind, COUNT(*) AS events FROM event GROUP BY kind"
                              " ORDER BY kind"),
    }


def _date(at: int | None) -> str | None:
    return None if at is None else calendar.to_date(at).isoformat()


def _gaps(conn: sqlite3.Connection, npc_id: int, jobs: list[dict], searches: list[dict],
          retired: list[int], now: int) -> list[dict]:
    """Every period without a job. Whether there was one is always known. Why there was none,
    and whether they were looking, may not be, and then it says so."""
    left_school = conn.execute("SELECT MAX(ended) FROM education WHERE npc_id = ?"
                               " AND NOT EXISTS (SELECT 1 FROM education WHERE npc_id = ?"
                               " AND ended IS NULL)", (npc_id, npc_id)).fetchone()[0]
    ends = [(job["ended"], job["why"]) for job in jobs]
    if left_school is not None:  # below 16 nobody is counted as without work
        left_school = max(left_school, first_working_time(conn.execute(
            "SELECT birth_time FROM npc WHERE id = ?", (npc_id,)).fetchone()[0]))
        ends.insert(0, (left_school, None))
    died = conn.execute("SELECT death_time FROM npc WHERE id = ?", (npc_id,)).fetchone()[0]
    starts = [job["started"] for job in jobs][0 if left_school is not None else 1:] + [
        died if died is not None and died <= now else None]  # nobody is without work after that
    found = []
    for (since, why), until in zip(ends, starts):
        if since is None or since > now or (until is not None and until <= since):
            continue
        dated = [s for s in searches if s["started"] >= since
                 and (until is None or s["started"] < until)]
        whole = (len(dated) == 1 and dated[0]["started"] == since and dated[0]["ended"] == until)
        gap = {"from": _date(since), "to": _date(until),
               "reason": {codes.LOST: "not recorded beyond the lost job",
                          codes.STOPPED: "retired"}.get(why, "not recorded"),
               "searches": [{"from": _date(s["started"]), "to": _date(s["ended"]),
                             "result": codes.RESULTS.get(s["result"])} for s in dated],
               "other_searching": "none" if whole or since >= 0 else "not recorded"}
        dates = [_date(at) for at in retired if at >= since and (until is None or at < until)]
        found.append(gap | ({"retired": dates} if dates else {}))
    return found


def applications_on(conn: sqlite3.Connection, npc_id: int, at: int) -> list[dict]:
    """Someone's applications exactly as they stood at one moment, summarized since or not."""
    found = []
    for vacancy, applied, refused, ended, outcome in conn.execute(
            "SELECT vacancy_id, applied_at, refused_at, NULL, state FROM application"
            " WHERE npc_id = ? UNION ALL SELECT vacancy_id, applied_at, refused_at, ended_at,"
            " outcome FROM refusal WHERE npc_id = ? ORDER BY 2, 1", (npc_id, npc_id)):
        if applied > at:
            continue
        if ended is not None and ended <= at:
            state = codes.APPLICATION[outcome]
        elif refused is not None and refused <= at:
            state = "told they were not chosen"
        else:
            state = "sent"
        found.append({"vacancy": vacancy, "applied": _date(applied), "state": state,
                      "ended": _date(ended) if ended is not None and ended <= at else None})
    return found


def work(conn: sqlite3.Connection, npc_id: int, at: int | None = None) -> dict:
    """School, jobs, searches, applications and what stands behind them."""
    now = conn.execute("SELECT sim_time FROM world").fetchone()[0]
    jobs = _rows(conn, "SELECT j.*, w.name AS workplace FROM job j JOIN workplace w"
                       " ON w.id = j.workplace_id WHERE j.npc_id = ? ORDER BY started", npc_id)
    causes = dict(conn.execute(
        "SELECT e.sim_time, c.kind FROM event_participant p JOIN event e ON e.id = p.event_id"
        " JOIN event c ON c.id = e.cause_event_id WHERE p.npc_id = ? AND e.kind = 'job_loss'",
        (npc_id,)))
    searches = _rows(conn, "SELECT started, ended, result FROM search WHERE npc_id = ?"
                           " ORDER BY started", npc_id)
    retired = [row["retired_at"] for row in _rows(
        conn, "SELECT retired_at FROM retirement WHERE npc_id = ? ORDER BY 1", npc_id)]
    standing = _rows(conn, "SELECT * FROM worker WHERE npc_id = ?", npc_id)
    return {
        "standing": codes.STATES[standing[0]["state"]] if standing else "not in the workforce",
        "accepted_vacancy": standing[0]["accepted"] if standing else None,
        "education": [{"what": OCCUPATIONS[r["occupation"]].name if r["occupation"] else "school",
                       "from": _date(r["started"]), "to": _date(r["ended"]),
                       "completed": None if r["completed"] is None else bool(r["completed"])}
                      for r in _rows(conn, "SELECT * FROM education WHERE npc_id = ?"
                                           " ORDER BY started", npc_id)],
        "jobs": [{"occupation": OCCUPATIONS[j["occupation"]].name, "workplace": j["workplace"],
                  "post": j["post_id"], "hired_as": GRADES[j["grade"]],
                  "experienced": _date(j["experienced_at"]), "senior": _date(j["senior_at"]),
                  "from": _date(j["started"]), "to": _date(j["ended"]),
                  "ended_because": codes.WHY.get(j["why"]),
                  **({"cause": {"post_cut": "post cut", "closure": "workplace closed"}.get(
                      causes.get(j["ended"]), "not recorded")}
                     if j["why"] in (codes.LOST, codes.LEFT) else {})}
                 for j in jobs],
        "gaps": _gaps(conn, npc_id, jobs, searches, retired, now),
        "applications": applications_on(conn, npc_id, now if at is None else at),
        "proficiency": [r | {"occupation": OCCUPATIONS[r["occupation"]].name} for r in _rows(
            conn, "SELECT occupation, taught, worked, qualified FROM proficiency"
                  " WHERE npc_id = ? ORDER BY occupation", npc_id)],
        "beliefs": _rows(conn, "SELECT * FROM belief WHERE npc_id = ?", npc_id),
        "aspirations": [r | {"entry": aspirations.NAMES[r["entry"]], "target": (
            OCCUPATIONS[r["target"]].name if r["target"] else None)} for r in _rows(
            conn, "SELECT number, entry, target, status, importance, commitment, formed_at,"
                  " origin FROM aspiration WHERE npc_id = ? ORDER BY number", npc_id)],
        "significant_refusals": _rows(conn, "SELECT search, concern, event_id FROM refusal_mark"
                                            " WHERE npc_id = ? ORDER BY event_id", npc_id),
        "touched_by": _rows(conn, "SELECT e.id, e.kind, e.sim_time FROM exposure x JOIN event e"
                                  " ON e.id = x.event_id WHERE x.npc_id = ? ORDER BY e.id", npc_id),
    }


def small_moments(conn: sqlite3.Connection, npc_id: int, most: int = 100) -> list[dict]:
    """Newest first, private ones included, with every side of each."""
    if not encounters.has_social_life(conn)[0]:
        return []
    found = []
    for encounter_id, role in encounters.of_person(conn, npc_id):
        row, = _rows(conn, "SELECT e.*, l.code AS line FROM encounter e LEFT JOIN moment_line l"
                           " ON l.number = e.line WHERE e.id = ?", encounter_id)
        sides = _rows(conn, "SELECT * FROM encounter_side WHERE encounter_id = ? ORDER BY role",
                      encounter_id)
        found.append(row | {
            "date": _date(row["at"]), "act": ACTS[row["act"]], "answer": ANSWERS[row["answer"]],
            "tie": encounters.TIES[row["tie"]], "their_role": role,
            "subject": SUBJECTS[row.get("subject") or 0],
            "sides": [side | {"role": encounters.ROLES[side["role"]],
                              "why": ", ".join(filter(None, encounters.why(side["why"])))}
                      for side in sides]})
        if len(found) == most:
            break
    return found


def profile(conn: sqlite3.Connection, npc_id: int, *, events: int = 100,
            at: int | None = None) -> dict | None:
    person = _rows(conn, "SELECT * FROM npc WHERE id = ?", npc_id)
    if not person:
        return None
    history = _rows(
        conn, "SELECT e.id, e.sim_time, e.kind, e.payload, e.cause_event_id"
              " FROM event_participant p JOIN event e ON e.id = p.event_id WHERE p.npc_id = ?"
              " ORDER BY e.sim_time DESC, e.id DESC LIMIT ?", npc_id, events)
    for item in history:
        item["date"] = calendar.to_date(item["sim_time"]).isoformat()
        item["payload"] = json.loads(item["payload"])
    return {
        "person": person[0],
        "traits": [r["trait_id"] for r in _rows(
            conn, "SELECT trait_id FROM trait WHERE npc_id = ? ORDER BY slot", npc_id)],
        "needs": _rows(conn, "SELECT * FROM needs WHERE npc_id = ?", npc_id),
        "psychology": _rows(conn, "SELECT * FROM psychology WHERE npc_id = ?", npc_id),
        "timers": _rows(conn, "SELECT kind, occurrence, mean, next_due, remaining"
                              " FROM process WHERE npc_id = ? ORDER BY kind", npc_id),
        "work": work(conn, npc_id, at),
        "small_moments": small_moments(conn, npc_id),
        "events": history,
    }


def towns(view) -> dict | None:
    """Every place that is open, town by town: what it is, who works there by occupation, and which hours of its
    services nobody covered in the last whole week. Places that closed and whose work nobody took over are there as
    well. None for a world from before J2a. Without a whole week yet, the hours not covered are None."""
    conn, rule = view.conn, whereabouts.Days(view.conn)
    if not rule.kinds:
        return None
    today = rule.now // DAY
    monday = today - (today + 3) % 7 - 7  # day 0 was a Thursday
    names = dict(conn.execute("SELECT id, name FROM workplace"))
    posts: dict[int, dict] = {}
    for place, occupation, number, held in conn.execute(
            "SELECT workplace_id, occupation, COUNT(*), COUNT(holder_id) FROM post WHERE cut_at IS NULL OR"
            " holder_id IS NOT NULL GROUP BY 1, 2"):
        posts.setdefault(place, {})[occupation] = number, held

    def services(place: int) -> list[dict]:
        found = [{"name": kind, "missing": None if monday < 0 else 0.0, "why": {}} for kind, in conn.execute(
            "SELECT kind FROM service WHERE workplace_id = ? ORDER BY rank", (place,))]
        for day in range(monday, monday + 7) if monday >= 0 else ():
            for one in roster.day(rule, place, day):
                row = next(row for row in found if row["name"] == one["service"])
                row["missing"] += one["uncovered"] / 4
                for part in one["intervals"]:
                    if part["missing"]:
                        row["why"][part["reason"]] = row["why"].get(part["reason"], 0) + (part["to"] - part["from"]) / 4
        return found

    found = []
    for town, name in conn.execute("SELECT id, name FROM region WHERE id IN (SELECT region_id FROM workplace)"
                                   " ORDER BY id").fetchall():
        those, waiting = [], []
        for place, (region, _, closing) in rule.places.items():
            if region != town:
                continue
            if closing is not None and closing <= rule.now:
                if conn.execute("SELECT 1 FROM workplace_need WHERE workplace_id = ?", (place,)).fetchone():
                    waiting.append({"name": names[place], "kind": rule.kinds.kinds[place], "closed": _date(closing)})
                continue
            used, owner = conn.execute("SELECT property_id, ownership FROM workplace_kind WHERE workplace_id = ?",
                                       (place,)).fetchone()
            staff = posts.get(place, {})
            employees = sum(held for _, held in staff.values())
            those.append({
                "name": names[place], "kind": rule.kinds.kinds[place], "property": used, "owner": owner,
                "employees": employees, "size": places.size(employees), "posts": sum(n for n, _ in staff.values()),
                "empty": sum(n - held for n, held in staff.values()),
                "occupations": [{"name": OCCUPATIONS[o].name, "posts": n, "held": held} for o, (n, held) in sorted(staff.items())],
                "hours": [one and [_clock(one[0]), _clock(one[1])] for one in rule.kinds.week(place)],
                "services": services(place), "closes": None if closing is None else _date(closing)})
        found.append({"name": name, "places": those, "waiting": waiting})
    return {"week": None if monday < 0 else _date(monday * DAY), "towns": found}


def thefts(view, most: int = 10) -> dict | None:
    """The truth about the newest thefts, and whether each could be proven. None for a world that can have none."""
    conn = view.conn
    if "theft" not in json.loads(conn.execute("SELECT settings FROM world_policy").fetchone()[0])["work"]:
        return None
    find = conn.execute

    def person(npc_id: int | None) -> dict | None:
        return npc_id and {"id": view.numbers.person(npc_id), "name": view._name(npc_id)}

    def reason(which: int, source: int, thief: int) -> dict:
        name = theft.REASONS[which]
        if name == "resentment":
            at, act = find("SELECT at, act FROM encounter WHERE id = ?", (source,)).fetchone()
            other, = find("SELECT npc_id FROM encounter_side WHERE encounter_id = ? AND npc_id <> ? ORDER BY role", (source, thief)).fetchone()
            return {"what": name, "date": _date(at), "who": person(other), "about": ACTS[act]}
        if name == "not promoted":
            at, = find("SELECT refused_at FROM refusal WHERE npc_id = ?1 AND vacancy_id = ?2 UNION ALL SELECT refused_at FROM"
                       " application WHERE npc_id = ?1 AND vacancy_id = ?2", (thief, source)).fetchone()
            occupation, grade = find("SELECT p.occupation, p.grade FROM vacancy v JOIN post p ON p.id = v.post_id WHERE v.id = ?",
                                     (source,)).fetchone()
            return {"what": name, "date": _date(at), "who": None, "about": f"{OCCUPATIONS[occupation].name}, {GRADES[grade]}"}
        at, payload = find("SELECT sim_time, payload FROM event WHERE id = ?", (source,)).fetchone()
        payload = json.loads(payload)
        if name == "post ending":
            return {"what": name, "date": _date(at), "who": None, "about": f"ends on {_date(payload.get('ends', payload.get('closes')))}"}
        lost, = find("SELECT npc_id FROM event_participant WHERE event_id = ? AND npc_id IN (SELECT id FROM npc WHERE household_id ="
                     " (SELECT household_id FROM npc WHERE id = ?))", (source, thief)).fetchone()
        return {"what": name, "date": _date(at), "who": person(lost), "about": "lives with the thief"}

    found = []
    for row in _rows(conn, "SELECT t.*, w.name AS place, k.kind AS sort, r.name AS town FROM theft t JOIN workplace w ON w.id = t.workplace_id"
                           " JOIN workplace_kind k ON k.workplace_id = w.id JOIN region r ON r.id = w.region_id"
                           " ORDER BY t.day DESC, t.id DESC LIMIT ?", most):
        number, thief, start, end = row["id"], row["thief_id"], row["day"] * DAY, (row["day"] + 1) * DAY
        people = []
        for one in _rows(conn, "SELECT * FROM theft_there WHERE theft_id = ? ORDER BY npc_id", number):
            who = one["npc_id"]
            born, = find("SELECT birth_time FROM npc WHERE id = ?", (who,)).fetchone()
            occupation = one["role"] == theft.STAFF and find("SELECT occupation FROM job WHERE npc_id = ? AND workplace_id = ? AND started < ? AND (ended IS NULL OR"
                               " ended > ?) ORDER BY started DESC", (who, row["workplace_id"], end, start)).fetchone()
            people.append(person(who) | {
                "age": calendar.age(born, start), "occupation": OCCUPATIONS[occupation[0]].name if occupation else None, "role": theft.ROLES[one["role"]], "thief": who == thief,
                "path": [theft.PARTS[one[quarter]] for quarter in ("first", "second", "third", "fourth")],
                "talks": theft.TALKS[one["talks"]]})
            if who == thief:
                claimed = theft.PARTS[one["claimed"]]
        verdict = theft_proof.judge(theft_proof.load(conn, number))
        found.append(_more_of_it(conn, number, person) | {
            "day": _date(start), "place": row["place"], "kind": row["sort"], "town": row["town"],
            "from": _clock(row["hour"]), "to": _clock(row["hour"] + 4), "taken": _clock(row["hour"] + row["taken"]), "quarter": row["taken"],
            "thief": person(thief), "reason": reason(row["reason"], row["source"], thief), "thing": theft.THINGS[row["thing"]], "money": row["kind"] == theft.MONEY,
            "mark": row["mark"], "owner": person(row["owner_id"]), "kept": theft.PARTS[row["kept"]], "claimed": claimed,
            "seen": {"at": _clock(row["seen_at"]), "who": person(row["seen_by"])},
            "missed": {"at": _clock(row["missed_at"]), "who": person(row["missed_by"])},
            "noticed": None if row["noticed"] is None else _date(row["noticed"] * DAY), "people": people,
            "fate": [{"date": _date(day * DAY), "what": theft.FATES[what], "part": None if part is None else theft.PARTS[part],
                      "buyer": person(buyer), "witness": person(witness)} for day, what, part, buyer, witness in find(
                "SELECT day, what, part, buyer_id, witness_id FROM theft_fate WHERE theft_id = ? ORDER BY number", (number,))],
            "proven": verdict.proven, "breaks": verdict.breaks, "fits": [person(who) for who in verdict.fits],
            "traced": verdict.traced, "questions": verdict.questions})
    return {"number": find("SELECT COUNT(*) FROM theft").fetchone()[0], "thefts": found}


def _more_of_it(conn, number: int, person) -> dict:
    """What a theft may have since rules 21: a harmless lie, the hour in which it came back, and somebody innocent seen putting something
    away. Worlds from before have none of it."""
    found = {"harmless": None, "gives_in": None, "stored": None, "returned": None}
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'theft_story'").fetchone():
        return found
    hour, = conn.execute("SELECT hour FROM theft WHERE id = ?", (number,)).fetchone()
    for who, quarter, claimed, hides, other, admits, excuse, named in conn.execute(
            "SELECT npc_id, quarter, claimed, hides, with_id, admits, excuse, said_with FROM theft_story WHERE theft_id = ?", (number,)):
        if hides is None:
            found["gives_in"] = {"admits": bool(admits), "excuse": theft.HARMLESS[excuse], "with": person(named)}
        else:
            found["harmless"] = {"who": person(who), "at": _clock(hour + quarter), "claimed": theft.PARTS[claimed], "hides": theft.HARMLESS[hides],
                                 "with": person(other), "admits": bool(admits)}
    for who, witness, quarter, part in conn.execute("SELECT npc_id, witness_id, quarter, part FROM theft_stored WHERE theft_id = ?", (number,)):
        found["stored"] = {"who": person(who), "witness": person(witness), "at": _clock(hour + quarter), "part": theft.PARTS[part]}
    for day, start, quarter in conn.execute("SELECT day, hour, quarter FROM theft_return WHERE theft_id = ?", (number,)):
        found["returned"] = {"day": _date(day * DAY), "from": _clock(start), "to": _clock(start + 4), "at": _clock(start + quarter), "people": [
            person(who) | {"path": [theft.PARTS[part] for part in path], "tells": talks == 0} for who, *path, talks in conn.execute(
                "SELECT npc_id, first, second, third, fourth, talks FROM theft_return_there WHERE theft_id = ? ORDER BY npc_id", (number,))]}
    return found


def _clock(quarter: int) -> str:
    return f"{quarter // 4}:{quarter % 4 * 15:02}"


def days(view, lot: int = 1, week: datetime.date | None = None) -> dict:
    """The weeks of ten people, a week in the library, and who was at work in three workplaces on
    its Wednesday. `lot` picks the people and the workplaces, the same ones each time. Without a
    week, the last whole one. ValueError if that week is not over or not recorded."""
    conn, rule = view.conn, whereabouts.Days(view.conn)
    if week is None:
        last = rule.now // DAY
        monday = last - (last + 3) % 7 - 7  # day 0 was a Thursday
    else:
        monday = calendar.to_time(week) // DAY - week.weekday()
    if monday < 0 or (monday + 7) * DAY > rule.now:
        raise ValueError("no such whole week")
    names = dict(conn.execute("SELECT id, name FROM workplace"))

    def person(npc_id: int) -> dict:
        return {"id": view.numbers.person(npc_id), "name": view._name(npc_id), "age": rule.age(npc_id, monday)}

    def drawn(those, what: str, number: int) -> list[int]:
        return sorted(those, key=lambda each: draw(rule.seed, each, f"developer: {what}", lot))[:number]

    def told(stay) -> dict:
        return {"from": _clock(stay.start), "to": _clock(stay.end), "doing": stay.doing,
                "place": names.get(stay.place)}

    people = []
    for npc_id in drawn((i for i in rule.people if rule.day(i, monday)), "ten people", 10):
        jobs = [f"{OCCUPATIONS[job.occupation].name}, {names[job.place]}" for job in rule.jobs.get(npc_id, ())
                if job.started < (monday + 7) * DAY and (job.ended is None or job.ended > monday * DAY)]
        people.append(person(npc_id) | {"jobs": jobs, "week": [
            {"date": _date(day * DAY), "stays": [told(one) for one in rule.day(npc_id, day) or ()
                                                 if one.doing != whereabouts.WAY]}
            for day in range(monday, monday + 7)]})
    library = []
    for day in range(monday, monday + 7):
        visits = rule.library(day)
        library.append({"date": _date(day * DAY), "most": max(
            (sum(one.start <= quarter < one.end for _, one in visits) for quarter in range(96)), default=0),
            "visits": [person(npc_id) | told(one) for npc_id, one in visits]})
    wednesday = monday + 2
    staff = [{"name": names[place], "open": [(_clock(a), _clock(b)) for a, b in rule.hours(place, wednesday)],
              "staff": [person(npc_id) | {"hours": [(_clock(one.start), _clock(one.end)) for one in stays]}
                        for npc_id, stays in rule.at_work(place, wednesday).items()]}
             for place in drawn(rule.workplaces(wednesday), "three workplaces", 3)]
    return {"monday": _date(monday * DAY), "wednesday": _date(wednesday * DAY), "lot": lot,
            "version": rule.version, "draft": rule.rules["draft"], "people": people,
            "library": library, "workplaces": staff}
