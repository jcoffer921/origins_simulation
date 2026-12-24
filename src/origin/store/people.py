"""Rows for people, places and family links. No population accounting here."""
from origin.store.db import Store

PARENT_KINDS = ("biological", "adoptive")


class LineageError(Exception):
    pass


def add_region(store: Store, name: str, parent_id: int | None = None) -> int:
    return store.conn.execute("INSERT INTO region (parent_id, name) VALUES (?, ?)",
                              (parent_id, name)).lastrowid


def add_household(store: Store, region_id: int) -> int:
    return store.conn.execute("INSERT INTO household (region_id) VALUES (?)",
                              (region_id,)).lastrowid


def insert_person(store: Store, *, birth_time: int, sex: str, region_id: int,
                  household_id: int, traits: tuple[int, int, int]) -> int:
    if len(traits) != 3 or len(set(traits)) != 3:
        raise ValueError("a person has exactly three different traits (N-009)")
    with store.transaction():
        npc_id = store.conn.execute(
            "INSERT INTO npc (birth_time, sex, region_id, household_id) VALUES (?, ?, ?, ?)",
            (birth_time, sex, region_id, household_id)).lastrowid
        store.conn.executemany("INSERT INTO trait (npc_id, slot, trait_id) VALUES (?, ?, ?)",
                               [(npc_id, slot, trait) for slot, trait in enumerate(traits, 1)])
    return npc_id


def add_family_edge(store: Store, from_id: int, to_id: int, kind: str, since: int) -> None:
    if from_id == to_id:
        raise LineageError("a person cannot be linked to themselves")
    if kind in PARENT_KINDS:
        if kind == "biological":
            births = dict(store.conn.execute(
                "SELECT id, birth_time FROM npc WHERE id IN (?, ?)", (from_id, to_id)))
            if births[from_id] >= births[to_id]:
                raise LineageError("a biological parent must be born before the child")
        cycle = store.conn.execute(
            """WITH RECURSIVE up(id) AS (
                   VALUES (?)
                   UNION
                   SELECT e.from_id FROM family_edge e JOIN up ON e.to_id = up.id
                   WHERE e.kind IN ('biological', 'adoptive'))
               SELECT 1 FROM up WHERE id = ?""", (from_id, to_id)).fetchone()
        if cycle:
            raise LineageError("this link would make someone their own ancestor")
    store.conn.execute("INSERT INTO family_edge (from_id, to_id, kind, since) VALUES (?, ?, ?, ?)",
                       (from_id, to_id, kind, since))
