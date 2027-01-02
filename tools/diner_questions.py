"""Three new theft cases in the painted diner, with questions that follow from what people tell (step K2). Marked EXAMPLE.

Usage: py -3.14 tools/diner_questions.py [PORT]

The simulation made the cases itself, with today's rules: worlds from seed 301 on, ten years each. Of the noticed thefts in a
diner that can be proven, one case needs more than everybody's first answer and has an innocent liar whom somebody contradicts,
one needs more and has a thing that came back, and one is any. Each comes from a world of its own. Nobody chose or improved them,
and a draw settled their order. Nothing is saved in any world, and it is not part of the game yet.
Close it with Ctrl+C. Starting it again begins with the first case, and the cases are the same. The first three cases are in
tools/diner_cases.py, as they were.
"""
import concurrent.futures
import contextlib
import itertools
import os
import pathlib
import sys
import tempfile

import diner_cases as first
import diner_follow as follow
import library_room
from diner_told import playable
from origin.config import before_friends
from origin.engine import theft_proof
from origin.engine.clock import YEAR
from origin.engine.rng import draw
from origin.engine.scheduler import advance
from origin.knowledge.player import open_read
from origin.store.db import open_save
from origin.world.region import create_world

FIRST, YEARS = 301, 10
KINDS = ("liar", "returned", "any")


def fits(case: theft_proof.Case) -> set[str]:
    """Which of the three it could be."""
    harder = not follow.solved_by_first_answers(case)
    liar = any(who != case.thief for who in theft_proof.judge(case).broken)
    return {"any"} | ({"liar"} if harder and liar else set()) | ({"returned"} if harder and case.back else set())


def newest(conn) -> dict[str, int]:
    """For each kind the newest case of this world that fits."""
    found = {}
    for number in playable(conn):
        for kind in fits(theft_proof.load(conn, number)):
            found.setdefault(kind, number)
    return found


def lived(job: tuple[str, int]) -> tuple[str, dict[str, int]]:
    """A world of ten years in a file of its own, and its cases."""
    folder, seed = job
    path, config = pathlib.Path(folder) / f"{seed}.save", before_friends()
    create_world(path, seed=seed, config=config)
    with contextlib.closing(open_save(path)) as store:
        advance(store, config, YEARS * YEAR)
        return str(path), newest(store.conn)


def taken(worlds: list[tuple]) -> list[tuple] | None:
    """(world, theft) for each kind in turn, each from the first world that has one and is not used yet."""
    found = []
    for kind in KINDS:
        one = next(((path, those[kind]) for path, those in worlds if kind in those and path not in [used for used, _ in found]), None)
        if one is None:
            return None
        found.append(one)
    return found


def shuffled(those: list, first: int = FIRST) -> list:
    """In an order that is drawn once from the first seed, so it is always the same."""
    return [one for _, one in sorted((draw(first, n, "case: order", 0), one) for n, one in enumerate(those))]


def chosen(folder: pathlib.Path, first: int = FIRST) -> list[tuple]:
    worlds, at_once = [], max(2, min(12, (os.cpu_count() or 2) * 3 // 4))
    with concurrent.futures.ProcessPoolExecutor(at_once) as pool:
        for start in itertools.count(first, at_once):
            worlds += pool.map(lived, [(str(folder), seed) for seed in range(start, start + at_once)])
            if found := taken(worlds):
                return shuffled(found, first)


def opened(path: str, number: int) -> follow.Followed:
    with contextlib.closing(open_read(pathlib.Path(path))) as conn:
        return follow.Followed(conn, number).ready()


class Game(first.Game):
    session = follow.Questions

    def _with(self, answer: dict) -> dict:
        return {"answer": {key: answer[key] for key in ("id", "name", "asked", "said")}, "state": self._state()}

    def ask(self, number: int, key: str) -> dict:
        with self._lock:
            return self._with(self._session.ask(number, key))

    def hold(self, mine: str, theirs: str, quarter: int) -> dict:
        with self._lock:
            return self._with(self._session.hold(mine, theirs, quarter))


class Handler(first.Handler):
    acts = {"/ask": (), "/hold": (), "/name": ("who",)}

    def _act(self, path: str, given: dict) -> dict:
        if path == "/ask":
            return self.game.ask(int(given["who"]), given["question"])
        if path == "/hold":
            return self.game.hold(given["mine"], given["theirs"], int(given["time"]))
        return super()._act(path, given)


def server(port: int, cases: list[follow.Followed]):
    return library_room.server(port, type("WithQuestions", (Handler,), {"game": Game(cases)}))


def main() -> None:
    if len(sys.argv) > 2 or sys.argv[1:] and not sys.argv[1].isdigit():
        raise SystemExit(__doc__)
    print("Making the worlds. This can take a minute.", flush=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        cases = [opened(*one) for one in chosen(pathlib.Path(folder))]
    library_room.main(__doc__, 8036, lambda port: server(port, cases))


if __name__ == "__main__":
    main()
