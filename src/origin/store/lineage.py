"""Biological ancestry queries. Each relative appears once, at the shortest depth."""
from origin.store.db import Store

_QUERY = """
WITH RECURSIVE tree(id, depth) AS (
    VALUES (?, 0)
    UNION
    SELECT e.{found}, tree.depth + 1 FROM family_edge e JOIN tree ON e.{known} = tree.id
    WHERE e.kind = 'biological' AND tree.depth < ?)
SELECT id, MIN(depth) AS shortest FROM tree WHERE depth > 0
GROUP BY id ORDER BY shortest, id
"""


def ancestors(store: Store, npc_id: int, *, max_depth: int = 10) -> list[tuple[int, int]]:
    query = _QUERY.format(found="from_id", known="to_id")
    return store.conn.execute(query, (npc_id, max_depth)).fetchall()


def descendants(store: Store, npc_id: int, *, max_depth: int = 10) -> list[tuple[int, int]]:
    query = _QUERY.format(found="to_id", known="from_id")
    return store.conn.execute(query, (npc_id, max_depth)).fetchall()
