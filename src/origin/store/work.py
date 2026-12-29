"""Codes and rows for school, work and hiring (schemas 6 to 8)."""
# worker.state
WORKING, LOOKING, OUT, RETIRED = 1, 2, 3, 4
STATES = {WORKING: "working", LOOKING: "looking for work", OUT: "not working or looking",
          RETIRED: "retired"}
# job.why
MOVED, LOST, LEFT, STOPPED = 1, 2, 3, 4
DIED = 5  # the job was theirs until they died. No page says "left" for it
WHY = {MOVED: "moved", LOST: "lost", LEFT: "left", STOPPED: "retired", DIED: "died"}
WHY_CODE = {name: code for code, name in WHY.items()}
# post.cut_why: its workplace needed fewer, closed, or gave it up after years without anyone
SHRANK, SHUT, GIVEN_UP = 1, 2, 3
# search.result
HIRED, GAVE_UP, DIED_LOOKING = 1, 2, 3
RESULTS = {HIRED: "hired", GAVE_UP: "stopped looking", DIED_LOOKING: "died"}
# vacancy.state. Everything below FILLED is still going on.
OPEN, CHOOSING, RESERVED, FILLED, UNFILLED, CUT = 0, 1, 2, 3, 4, 5
VACANCY = {OPEN: "open", CHOOSING: "choosing", RESERVED: "reserved", FILLED: "filled",
           UNFILLED: "unfilled", CUT: "cut"}
# application.state, and how a summary says it ended
SENT, OFFERED, DECLINED, ACCEPTED, WITHDREW, LAPSED, CHANGED = 0, 1, 2, 3, 4, 5, 6
APPLICATION = {SENT: "refused", OFFERED: "offered", DECLINED: "declined", ACCEPTED: "accepted",
               WITHDREW: "withdrew after accepting", LAPSED: "lapsed",
               CHANGED: "withdrew after starting another job"}

# table -> (columns, how many of them are the key)
TABLES = {
    "post": (("id", "workplace_id", "occupation", "grade", "holder_id", "openings", "cut_at",
              "since", "cut_why", "cut_event"), 1),
    "vacancy": (("id", "post_id", "opening", "opened_at", "closes_at", "state", "ended_at",
                 "holder_id", "starts_at", "cause_event_id"), 1),
    "education": (("npc_id", "started", "occupation", "ended", "completed"), 2),
    "job": (("npc_id", "started", "workplace_id", "post_id", "occupation", "grade",
             "experienced_at", "senior_at", "ended", "why"), 2),
    "worker": (("npc_id", "state", "since", "last_post", "accepted"), 1),
    "proficiency": (("npc_id", "occupation", "taught", "worked", "qualified"), 2),
    "search": (("npc_id", "started", "ended", "result"), 2),
    "retirement": (("npc_id", "retired_at"), 2),
    "application": (("vacancy_id", "npc_id", "applied_at", "source", "reasons", "state", "place",
                     "offered_at", "reply_by", "refused_at"), 2),
    "refusal": (("npc_id", "vacancy_id", "applied_at", "refused_at", "ended_at", "outcome"), 2),
    "refusal_mark": (("npc_id", "search", "concern", "event_id"), 3),
    "exposure": (("event_id", "npc_id"), 2),
}


def _put(table: str) -> str:
    columns, keys = TABLES[table]
    sql = (f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join('?' * len(columns))})")
    if len(columns) == keys or table == "refusal":  # history: a second row is a mistake
        return sql
    return (sql + f" ON CONFLICT ({', '.join(columns[:keys])}) DO UPDATE SET "
            + ", ".join(f"{name} = excluded.{name}" for name in columns[keys:]))


PUT = {table: _put(table) for table in TABLES}
DROP = {table: f"DELETE FROM {table} WHERE " + " AND ".join(
    f"{name} = ?" for name in columns[:keys]) for table, (columns, keys) in TABLES.items()}


def household_of(conn, npc_id: int) -> list[int]:
    """The other living people someone shares a household with today."""
    return [row[0] for row in conn.execute(
        "SELECT o.id FROM npc n JOIN npc o ON o.household_id = n.household_id"
        " WHERE n.id = ? AND o.id != n.id AND o.death_time IS NULL ORDER BY o.id", (npc_id,))]
