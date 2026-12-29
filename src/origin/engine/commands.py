"""Everything a client may ask of a world, with no browser involved.

One writer: each call opens the save, does one thing and closes it. A command owns the
world until it ends, so any other process is refused meanwhile. An operation id is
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
from origin.knowledge import asking, player
from origin.store import beside
from origin.store.asked import DAMAGED, FOREIGN, Asked, Kept
from origin.store.db import SaveBusy, SaveError, Store, open_save, save_copy, upgrade
from origin.store.ownership import Ownership
from origin.world import answers, names, region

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
        except SaveBusy as error:
            raise CommandError(str(error)) from error
        finally:
            store.close()

    def list(self) -> list[dict]:
        return [{"name": path.stem} for path in sorted(self.folder.glob("*.save"))
                if _SLOT.fullmatch(path.stem)]

    def status(self, name: str) -> dict:
        with self._open(name) as store:
            return _status(store) | {"running": store.ownership.elsewhere()}

    def new_world(self, name: str, *, seed: int) -> None:
        if not 0 <= seed < 2**63:
            raise CommandError("the seed must be a whole number from 0 to 9223372036854775807")
        try:
            region.create_world(self.path(name), seed=seed)
        except names.NamesError as error:
            raise CommandError("the lists of names cannot be used. To see why, run"
                               " py -3.14 -m origin.world.names") from error
        except SaveError as error:
            raise CommandError(str(error)) from error

    def advance(self, name: str, operation_id: str, expected_revision: int,
                *, months: int) -> dict:
        """Move forward by whole months. Refused while a longer run is unfinished: asking
        for a month never authorizes the rest of a century."""
        if not 1 <= months <= MOST_MONTHS:
            raise CommandError(f"advance by 1 to {MOST_MONTHS} months")

        def choose(store: Store) -> dict:
            if unfinished := _status(store)["unfinished"]:
                raise CommandError(
                    f"an advance to {unfinished['to']} was interrupted at "
                    f"{unfinished['reached']}. Resume it or cancel the rest first")
            return {"from": store.sim_time,
                    "target": calendar.add_months(store.sim_time, months)}

        return self._run(name, operation_id, expected_revision,
                         f"advance:{expected_revision}:{months}", choose)

    def resume(self, name: str, operation_id: str, expected_revision: int) -> dict:
        """Finish an interrupted run, to the date it was first asked for."""
        def choose(store: Store) -> dict:
            return {"from": store.sim_time, "target": _need_unfinished(store)}

        return self._run(name, operation_id, expected_revision,
                         f"resume:{expected_revision}", choose)

    def cancel_remaining(self, name: str, operation_id: str, expected_revision: int) -> None:
        """Give up the rest of an interrupted run. The date it reached is kept."""
        def choose(store: Store) -> dict:
            _need_unfinished(store)
            store.conn.execute(
                "UPDATE command_record SET result = json_set(result, '$.cancelled', 1)"
                " WHERE json_extract(result, '$.target') > ?", (store.sim_time,))
            return {}

        with self._open(name) as store, store.owned():
            self._accept(store, operation_id, f"cancel:{expected_revision}", expected_revision,
                         choose)

    def _run(self, name: str, operation_id: str, expected: int, request: str, choose) -> dict:
        with self._open(name) as store, store.owned():
            target = self._accept(store, operation_id, request, expected, choose)["target"]
            if target > store.sim_time:
                config = default_config()
                if PAGE_SIZE:
                    config = dataclasses.replace(config, page_size=PAGE_SIZE)
                advance(store, config, target)
            return {"operation_id": operation_id, "date": calendar.to_date(target).isoformat(),
                    "revision": _status(store)["revision"]}

    def _accept(self, store: Store, operation_id: str, request: str, expected: int,
                choose) -> dict:
        """What this operation settled on, fixed the first time it is seen."""
        payload = hashlib.sha256(request.encode()).hexdigest()
        with store.transaction():
            row = store.conn.execute(
                "SELECT payload_hash, result FROM command_record WHERE operation_id = ?",
                (operation_id,)).fetchone()
            if row:
                if row[0] != payload:
                    raise CommandError("that operation id was already used for something else")
                result = json.loads(row[1])
                if result.get("cancelled"):
                    raise CommandError("the rest of that run was cancelled")
                return result
            if _status(store)["revision"] != expected:
                raise CommandError("the world changed since this page was loaded; reload it")
            result = choose(store)
            store.conn.execute("INSERT INTO command_record VALUES (?, ?, ?)",
                               (operation_id, payload, json.dumps(result)))
            store.conn.execute("UPDATE world_revision SET revision = revision + 1")
            return result

    def upgrade(self, source: str, dest: str) -> None:
        """Write a current-version copy of an older save. The old one is only read."""
        try:
            upgrade(self.path(source), self.path(dest))
        except SaveError as error:
            raise CommandError(str(error)) from error

    def copy(self, source: str, dest: str, *, overwrite: bool = False) -> None:
        destination = self.path(dest)
        if destination.exists() and not overwrite:
            raise CommandError(f"{dest} exists: confirm that it should be overwritten")
        with self._open(source) as store:
            try:
                save_copy(store, destination)
            except SaveError as error:
                raise CommandError(f"saving failed; {dest} is unchanged: {error}") from error
            except (OSError, sqlite3.Error) as error:
                raise CommandError(f"saving failed; {dest} is unchanged") from error
        try:
            before = self._prefs(dest).exists() and self.bookmarks(dest) != self.bookmarks(source)
            self._write_marks(dest, self.bookmarks(source), aside=before)
        except OSError as error:
            raise CommandError(f"{dest} was saved, but without your bookmarks") from error
        try:
            Asked(destination, self._identity(dest)).replace(self.asked(source).answers)
        except OSError as error:
            raise CommandError(f"{dest} was saved, but without the answers people gave you") from error

    # Questions and answers are the player's too. Asking only reads the world.

    def asked(self, name: str) -> Kept:
        return Asked(self.path(name), self._identity(name)).read()

    def ask(self, name: str, person: int, moment: str, who: int, question: str, year: int) -> None:
        """Put one question to `who` about the moment at that address, and keep the answer. Both
        people are named by their public numbers. What was asked before costs nothing.
        asking.NotThere if there is nothing like it to ask."""
        owner = Ownership(self.path(name))
        try:
            with owner.held(CommandError("this world is running in another window or program. "
                                         "Ask when it has stopped")):
                self._ask(name, person, moment, who, question, year)
        except answers.AnswersError as error:
            raise CommandError("the file of answers cannot be used, so the question was not used. "
                               "To see why, run py -3.14 -m origin.world.answers") from error
        finally:
            owner.close()

    def _ask(self, name: str, person: int, moment: str, who: int, question: str, year: int) -> None:
        try:
            conn = player.open_read(self.path(name))
        except SaveError as error:
            raise CommandError(str(error)) from error
        try:
            view = player.PlayerView(conn)
            file = Asked(self.path(name), conn.execute(
                "SELECT save_id FROM save_identity").fetchone()[0])
            kept = file.read()
            if asking.page(view, person, moment, kept) is None:
                raise asking.NotThere
            # The file names people and moments as it always has, by numbers that no page shows.
            whom, about = asking.as_kept(view, person, moment, who)
            if any(entry["question"] == question for entry in kept.about(whom, about)):
                return
            said = asking.reply(view, person, moment, who, question)
            if asking.has_refused(kept, whom, about):
                return  # they will not talk about it at all
            today = calendar.to_date(view.now)
            if year != today.year:
                raise CommandError("the year changed since this page was loaded. Reload it")
            if kept.spent(year) >= asking.rules().questions_a_year:
                raise CommandError(f"you have no questions left in {year}")
            try:
                file.add({"asked": today.isoformat(), "person": whom, "moment": about,
                          "question": question, "said": said})
            except OSError as error:
                raise CommandError("the answer could not be written beside the save, so the "
                                   "question was not used") from error
        finally:
            conn.close()

    # Bookmarks are the viewer's, not the world's, so they live beside the save.

    def _identity(self, name: str) -> str:
        with self._open(name) as store:
            return store.conn.execute("SELECT save_id FROM save_identity").fetchone()[0]

    def _prefs(self, name: str) -> pathlib.Path:
        return self.path(name).with_suffix(".prefs.json")

    def bookmarks(self, name: str) -> list[int]:
        """Only this save's own, and only numbers a person could have, which are the internal ones.
        Anything else in the file is ignored: preferences must never stop a world from opening."""
        return self._read_marks(name)[0]

    def bookmark_fault(self, name: str) -> str:
        """What is wrong with the file, or nothing. It is then kept aside before the next change."""
        return self._read_marks(name)[1]

    def _read_marks(self, name: str) -> tuple[list[int], str]:
        try:
            data = json.loads(self._prefs(name).read_text("utf-8"))
        except FileNotFoundError:
            return [], ""
        except (OSError, ValueError, RecursionError):
            return [], DAMAGED
        if not isinstance(data, dict):
            return [], DAMAGED
        if data.get("save") != self._identity(name):
            return [], FOREIGN if isinstance(data.get("save"), str) else DAMAGED
        marks = data.get("bookmarks")
        if not isinstance(marks, list):
            return [], DAMAGED
        found = sorted({mark for mark in marks if _possible(mark)})
        return found, "" if all(map(_possible, marks)) else DAMAGED

    def _write_marks(self, name: str, marks: list[int], *, aside: bool) -> None:
        beside.write(self._prefs(name), json.dumps(
            {"save": self._identity(name), "bookmarks": marks}), aside=aside)

    def set_bookmark(self, name: str, npc_id: int, marked: bool) -> None:
        """`npc_id` is the internal number."""
        if marked:
            with self._open(name) as store:
                if not _possible(npc_id) or not store.conn.execute(
                        "SELECT 1 FROM npc WHERE id = ? AND birth_time <= ?",
                        (npc_id, store.sim_time)).fetchone():
                    raise CommandError("there is no such person to bookmark")
        marks, fault = self._read_marks(name)
        marks = {*marks, npc_id} if marked else {*marks} - {npc_id}
        try:
            self._write_marks(name, sorted(marks), aside=bool(fault))
        except OSError as error:
            raise CommandError("the bookmark could not be written beside the save") from error


def _possible(npc_id) -> bool:
    return type(npc_id) is int and 0 < npc_id < 2**63


def _unfinished(store: Store) -> tuple[int, int | None] | None:
    """(target, start) of a run that was accepted, never reached and not cancelled."""
    return store.conn.execute(
        "SELECT json_extract(result, '$.target') AS target, json_extract(result, '$.from')"
        " FROM command_record WHERE target > ? AND json_extract(result, '$.cancelled') IS NULL"
        " ORDER BY target DESC, rowid LIMIT 1", (store.sim_time,)).fetchone()


def _need_unfinished(store: Store) -> int:
    found = _unfinished(store)
    if found is None:
        raise CommandError("there is nothing unfinished in this world")
    return found[0]


def _status(store: Store) -> dict:
    found, reached = _unfinished(store), calendar.to_date(store.sim_time).isoformat()
    return {"unfinished": found and {
                "from": None if found[1] is None else calendar.to_date(found[1]).isoformat(),
                "reached": reached, "to": calendar.to_date(found[0]).isoformat()},
            "date": reached,
            "revision": store.conn.execute("SELECT revision FROM world_revision").fetchone()[0]}
