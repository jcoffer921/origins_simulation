"""Everything a client may ask of a world, with no browser involved.

One writer: each call opens the save, does one thing and closes it. An operation id is
accepted once, with its target date fixed, so a retry can only finish the same run.
"""
import contextlib
import dataclasses
import hashlib
import json
import pathlib
import re
import sqlite3

from origin.config import default_config
from origin.engine import calendar
from origin.engine.scheduler import advance
from origin.store.db import SaveError, Store, open_save, save_copy
from origin.world import region

_SLOT = re.compile(r"[A-Za-z0-9_-]{1,40}")
MOST_MONTHS = 1200  # a century in one request
PAGE_SIZE = None  # tests shorten pages; None keeps the configured size


class CommandError(Exception):
    """A refusal that is safe to show."""


class Saves:
    """Managed save slots in one folder. Callers never give a path."""

    def __init__(self, folder: pathlib.Path):
        self.folder = pathlib.Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)

    def path(self, name: str) -> pathlib.Path:
        if not _SLOT.fullmatch(name):
            raise CommandError("save names use letters, digits, - and _ (40 at most)")
        return self.folder / f"{name}.save"

    @contextlib.contextmanager
    def _open(self, name: str):
        try:
            store = open_save(self.path(name))
        except SaveError as error:
            raise CommandError(str(error)) from error
        try:
            yield store
        finally:
            store.close()

    def list(self) -> list[dict]:
        return [{"name": path.stem} for path in sorted(self.folder.glob("*.save"))
                if _SLOT.fullmatch(path.stem)]

    def status(self, name: str) -> dict:
        with self._open(name) as store:
            return _status(store)

    def new_world(self, name: str, *, seed: int) -> None:
        if not 0 <= seed < 2**63:
            raise CommandError("the seed must be a whole number from 0 to 9223372036854775807")
        try:
            region.create_world(self.path(name), seed=seed)
        except SaveError as error:
            raise CommandError(str(error)) from error

    def advance(self, name: str, operation_id: str, expected_revision: int,
                *, months: int) -> dict:
        if not 1 <= months <= MOST_MONTHS:
            raise CommandError(f"advance by 1 to {MOST_MONTHS} months")
        payload = hashlib.sha256(f"advance:{expected_revision}:{months}".encode()).hexdigest()
        with self._open(name) as store:
            target = self._accept(store, operation_id, payload, expected_revision, months)
            if target > store.sim_time:
                config = default_config()
                if PAGE_SIZE:
                    config = dataclasses.replace(config, page_size=PAGE_SIZE)
                advance(store, config, target)
            revision = _status(store)["revision"]
            return {"operation_id": operation_id, "date": calendar.to_date(target).isoformat(),
                    "revision": revision}

    def _accept(self, store: Store, operation_id: str, payload: str, expected: int,
                months: int) -> int:
        """The target date of this operation, fixed the first time it is seen."""
        with store.transaction():
            row = store.conn.execute(
                "SELECT payload_hash, result FROM command_record WHERE operation_id = ?",
                (operation_id,)).fetchone()
            if row:
                if row[0] != payload:
                    raise CommandError("that operation id was already used for something else")
                return json.loads(row[1])["target"]
            if _status(store)["revision"] != expected:
                raise CommandError("the world changed since this page was loaded; reload it")
            # An interrupted run is finished first, so dates never drift off the calendar.
            target = _unfinished(store) or calendar.add_months(store.sim_time, months)
            store.conn.execute("INSERT INTO command_record VALUES (?, ?, ?)",
                               (operation_id, payload, json.dumps({"target": target})))
            store.conn.execute("UPDATE world_revision SET revision = revision + 1")
            return target

    def copy(self, source: str, dest: str, *, overwrite: bool = False) -> None:
        destination = self.path(dest)
        if destination.exists() and not overwrite:
            raise CommandError(f"{dest} exists: confirm that it should be overwritten")
        with self._open(source) as store:
            try:
                save_copy(store, destination)
            except (SaveError, OSError, sqlite3.Error) as error:
                raise CommandError(f"saving failed; {dest} is unchanged") from error
        marks = self.bookmarks(source)
        self._write_marks(dest, marks)

    # Bookmarks are the viewer's, not the world's, so they live beside the save.

    def _identity(self, name: str) -> int:
        with self._open(name) as store:
            return store.seed

    def bookmarks(self, name: str) -> list[int]:
        try:
            data = json.loads(self.path(name).with_suffix(".prefs.json").read_text("utf-8"))
        except (OSError, ValueError):
            return []
        return data["bookmarks"] if data.get("world") == self._identity(name) else []

    def _write_marks(self, name: str, marks: list[int]) -> None:
        self.path(name).with_suffix(".prefs.json").write_text(
            json.dumps({"world": self._identity(name), "bookmarks": marks}), "utf-8")

    def set_bookmark(self, name: str, npc_id: int, marked: bool) -> None:
        marks = set(self.bookmarks(name))
        marks = marks | {npc_id} if marked else marks - {npc_id}
        self._write_marks(name, sorted(marks))


def _unfinished(store: Store) -> int | None:
    """The target of a run that was accepted and never reached."""
    target = store.conn.execute(
        "SELECT MAX(json_extract(result, '$.target')) FROM command_record").fetchone()[0]
    return target if target is not None and target > store.sim_time else None


def _status(store: Store) -> dict:
    target = _unfinished(store)
    return {"unfinished": None if target is None else calendar.to_date(target).isoformat(),
            "date": calendar.to_date(store.sim_time).isoformat(),
            "revision": store.conn.execute("SELECT revision FROM world_revision").fetchone()[0]}
