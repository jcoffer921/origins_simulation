"""Save files: one SQLite database per world. The Engine is the only writer."""
import contextlib
import dataclasses
import json
import os
import pathlib
import sqlite3
import threading

from origin.config import Config, default_config
from origin.store import log_check
from origin.store.ownership import SUFFIX, Ownership

APPLICATION_ID = 0x4F52474E  # "ORGN"
SCHEMA_VERSION = 16
# Opened as they are. A world of schema 9 has no place for small moments, one of schema 10 none for
# what an argument is about, one of schema 11 none for hours of work, one of schema 12 none for what
# a workplace is, one of schema 13 none for thefts, one of schema 14 none for harmless lies, and one of schema 15 none for friends. Each goes
# on without.
_ALSO_OPENED = (9, 10, 11, 12, 13, 14, 15)
RULES_VERSION = 22
CALENDAR = "gregorian-utc-1"
# What this build can continue without changing how a saved world works.
# Rules 9 added social life, which a world of rules 8 does not have and goes on without.
# Rules 10 drop someone's older applications for a lower grade once they start a job. The world's
# own settings say so, and an older world has no such setting.
# Rules 11 let children play, ask to join and race, and stand up for a brother or sister. The rates
# for that are in the world's own settings, so an older world goes on without it.
# Rules 12 give every argument a subject, and save a declined race as a race. The world's own
# settings say so again.
# Rules 13 choose from lines for a declined game, standing up and a race, and keep plain wording for
# a declined race. An older world keeps its own lines, which have none of these.
# Rules 14 save hours with each post, and cuts and new posts look at them. An older world's settings
# have no schedules, so it goes on without.
# Rules 15 never close a workplace of public safety by the yearly draw, and a service may have its own
# weeks on call. The world's own settings say both, and an older world has neither.
# Rules 16 never close a school or a clinic that way either, and give hours to the services of an
# occupation in their order. The world's own settings say both again.
# Rules 17 know what each workplace is, such as a library or a diner. Hours, services, closing, errands, school
# and small moments follow that and no longer the sector. An older world's settings have no places.
# Rules 18 let somebody take something at work (engine/theft.py). The rates are in the world's own settings, so an older
# world has no thefts.
# Rules 19 let whoever works there think of it once in 30 days, end a reason when somebody at home starts a new job, and
# never let an owner see their own thing being hidden. The world's own settings say so (`every`), and a world of rules 18
# has no such setting.
# Rules 20 let whoever owned the thing always tell, and never see it later with its buyer. The settings say so
# (`owner_tells`).
# Rules 21 let one innocent person lie about something harmless, save the hour in which a stolen thing comes back, and let
# innocent people be seen putting something away. The settings say so (`lies`, `returns`, `stores`).
# Rules 22 let people spend time together of their own accord (engine/friends.py), and count the older pupils of a town
# without their school among those of the town where they go (`school_towns`). Both are in the world's own settings.
SUPPORTED_RULES = (8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, RULES_VERSION)
QUARTERLY_RULES = tuple(range(1, RULES_VERSION + 1))  # M2 changed nothing for quarterly worlds
SUPPORTED_CALENDARS = (CALENDAR,)
_LOOKS = 10
_SCHEMA = pathlib.Path(__file__).with_name("schema.sql")
# MIGRATIONS[i] upgrades version i + 1 to i + 2. Append only.
MIGRATIONS: list[str] = [
    pathlib.Path(__file__).with_name(f"schema_v{number}.sql").read_text(encoding="utf-8")
    for number in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16)]


class SaveError(Exception):
    pass


class SaveBusy(SaveError):
    """Someone else is changing this world now."""

    def __init__(self, path: pathlib.Path):
        super().__init__("another window or program is advancing this world"
                         f" ({path.stem}) now; wait for it to finish")


class Store:
    def __init__(self, path: pathlib.Path, conn: sqlite3.Connection):
        self.path = path
        self.conn = conn
        self.on_scheduled = None  # set while advancing, so new items join the page
        self.on_cancelled = None
        self.page = None  # page memory, while an event-driven world works through a page
        self.desk = None  # the job market in memory, during an advance (engine/desk.py)
        self.social = None  # what the social step remembers, during an advance (engine/social.py)
        self.changed = None  # what the last command changed of those two (engine/changed.py)
        self.free = []  # moments of initiative that work left free, in the page being run
        self.tally = None  # a Counter, when a measurement wants to know what hiring did
        self._depth = 0
        self.ownership = Ownership(path)
        self.seed = conn.execute("SELECT seed FROM world").fetchone()[0]
        version = conn.execute("PRAGMA user_version").fetchone()[0]
        self.versioned, self.marked = version >= 2, version >= 4
        self.scheduling = (conn.execute("SELECT scheduling FROM world_policy").fetchone()[0]
                           if self.versioned else "quarterly")
        self._reload()

    def _reload(self) -> None:
        self._sim_time = self.conn.execute("SELECT sim_time FROM world").fetchone()[0]

    @property
    def sim_time(self) -> int:
        return self._sim_time

    @sim_time.setter
    def sim_time(self, value: int) -> None:
        self.conn.execute("UPDATE world SET sim_time = ?", (value,))
        self._sim_time = value

    def set_item_time(self, value: int) -> None:
        """Move the clock during a page; persist_time() writes it at page end."""
        self._sim_time = value

    def persist_time(self) -> None:
        self.sim_time = self._sim_time

    def owned(self):
        """Hold the world against every other process and handle, across commits."""
        return self.ownership.held(SaveBusy(self.path))

    def transaction(self):
        return self._savepoint() if self._depth else self._owned_transaction()

    @contextlib.contextmanager
    def _owned_transaction(self):
        with self.owned(), self._savepoint():
            yield

    @contextlib.contextmanager
    def _savepoint(self):
        name = f"s{self._depth}"
        self.conn.execute(f"SAVEPOINT {name}" if self._depth else "BEGIN IMMEDIATE")
        self._depth += 1
        try:
            if self._depth == 1:
                self._reload()  # another handle may have written since we last looked
            yield
            if self._depth == 1 and self.marked:  # see log_check.py
                self.conn.execute("UPDATE save_identity SET commits = commits + 1,"
                                  " previous = mark, mark = lower(hex(randomblob(16)))")
            self.conn.execute(f"RELEASE {name}" if self._depth > 1 else "COMMIT")
        except BaseException:
            # SQLite rolls back by itself on some errors, such as a full disk.
            if self.conn.in_transaction:
                if self._depth > 1:
                    self.conn.execute(f"ROLLBACK TO {name}")
                    self.conn.execute(f"RELEASE {name}")
                else:
                    self.conn.execute("ROLLBACK")
            self._reload()
            raise
        finally:
            self._depth -= 1

    def close(self) -> None:
        self.conn.close()
        self.ownership.close()


def _connect(path: pathlib.Path) -> sqlite3.Connection:
    conn = sqlite3.connect(path, isolation_level=None)
    try:
        conn.execute("PRAGMA journal_mode = WAL")
        # Folding the log into the save is slow, so it is done rarely. FULL writes each commit
        # to disk; otherwise a power cut would lose everything since the last folding.
        conn.execute("PRAGMA synchronous = FULL")
        conn.execute(f"PRAGMA wal_autocheckpoint = {default_config().log_fold_pages}")
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute(f"PRAGMA cache_size = {-default_config().cache_mb * 1024}")
    except BaseException:
        conn.close()
        raise
    return conn


def _migrate(conn: sqlite3.Connection, version: int) -> None:
    for step, script in enumerate(MIGRATIONS[version - 1:], start=version + 1):
        conn.executescript(f"BEGIN;{script};PRAGMA user_version = {step};COMMIT;")


def _record_policy(conn: sqlite3.Connection, scheduling: str, config: Config,
                   *, assumed: bool) -> None:
    conn.execute(
        "INSERT INTO world_policy (id, scheduling, calendar, rules_version, settings,"
        " settings_assumed) VALUES (1, ?, ?, ?, ?, ?)",
        (scheduling, CALENDAR, RULES_VERSION,
         json.dumps(dataclasses.asdict(config), sort_keys=True), int(assumed)))


def create_save(path: pathlib.Path, *, seed: int, cap: int, birth_margin: int = 0,
                scheduling: str = "quarterly", config: Config | None = None) -> Store:
    path = pathlib.Path(path)
    if path.exists():
        raise SaveError(f"{path.name} already exists")
    set_aside(path)
    conn = _connect(path)
    conn.executescript("BEGIN;" + _SCHEMA.read_text(encoding="utf-8") + "COMMIT;")
    conn.execute("INSERT INTO world (id, seed, cap, birth_margin) VALUES (1, ?, ?, ?)",
                 (seed, cap, birth_margin))
    conn.execute(f"PRAGMA application_id = {APPLICATION_ID}")
    conn.execute("PRAGMA user_version = 1")
    _migrate(conn, 1)
    if SCHEMA_VERSION >= 2:
        _record_policy(conn, scheduling, config or default_config(), assumed=False)
    conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")  # so every log starts at a marked commit
    return Store(path, conn)


def _log(path: pathlib.Path) -> pathlib.Path:
    return path.with_name(path.name + "-wal")


def _has_content(path: pathlib.Path) -> bool:
    return path.exists() and path.stat().st_size > 0


@contextlib.contextmanager
def _peek(path: pathlib.Path, *, without_log: bool = False):
    """Read-only. With no log to read, SQLite is told not to create files beside the save."""
    alone = without_log or not _has_content(_log(path))
    conn = sqlite3.connect(
        f"{path.resolve().as_uri()}?mode=ro{'&immutable=1' if alone else ''}", uri=True)
    try:
        yield conn
    finally:
        conn.close()


def _look(path: pathlib.Path, read, *, without_log: bool = False):
    """What `read` finds. While another process starts or ends a session, Windows can
    refuse a read for a moment, so an operational error gets another look."""
    for attempt in range(_LOOKS):
        try:
            with _peek(path, without_log=without_log) as conn:
                return read(conn)
        except sqlite3.OperationalError:
            if attempt == _LOOKS - 1:
                raise
            threading.Event().wait(0.01)


def _identity(path: pathlib.Path, *, without_log: bool) -> str | None:
    try:
        return _look(path, lambda conn: conn.execute(
            "SELECT save_id FROM save_identity").fetchone()[0], without_log=without_log)
    except (sqlite3.DatabaseError, TypeError):
        return None  # an older save, or one whose log holds the only good copy


def _continues(path: pathlib.Path) -> bool:
    """Whether the log belongs to this very file at this point in its history, not merely
    to one with the same identity. Saves from before schema 4 carry nothing to tell by."""
    try:
        version, root = _look(path, lambda conn: (
            conn.execute("PRAGMA user_version").fetchone()[0],
            conn.execute("SELECT max(rootpage) FROM sqlite_master"
                         " WHERE name = 'save_identity'").fetchone()[0]))
    except sqlite3.DatabaseError:
        return False
    return version < 4 or (root is not None and log_check.continues(path, _log(path), root))


def _check_log(path: pathlib.Path) -> None:
    """A killed session leaves committed work in a log, which SQLite replays. A log from
    some other file, or from another copy of this one, would be replayed too and ruin it,
    so look before the first write. Only a save with a log is examined."""
    if not _has_content(_log(path)):
        return
    try:
        sound = _look(path, lambda conn: conn.execute(
            "PRAGMA quick_check(1)").fetchone()[0]) == "ok"
    except sqlite3.DatabaseError:
        sound = False
    alone, together = (_identity(path, without_log=flag) for flag in (True, False))
    if (not sound or (alone and together and alone != together)
            or not _continues(path)):
        raise SaveError(f"{path.name} does not match the log beside it ({_log(path).name})."
                        " Neither file was changed. The log may belong to a deleted save"
                        " or to another copy of this one: move it elsewhere, keep it, and open this save again")


def set_aside(path: pathlib.Path) -> None:
    """Free a slot that has no save in it from what an earlier save left beside it. A log
    can hold work that exists nowhere else, so it is renamed, never deleted."""
    try:
        path.with_name(path.name + "-shm").unlink(missing_ok=True)  # an index, rebuilt freely
        for suffix in ("-wal", "-journal"):
            left = path.with_name(path.name + suffix)
            if not _has_content(left):
                left.unlink(missing_ok=True)
                continue
            number = 1
            while (kept := left.with_name(f"{left.name}.kept-{number}")).exists():
                number += 1
            os.rename(left, kept)
    except PermissionError as error:
        raise SaveError(f"files beside {path.name} are in use") from error


def discard(path: pathlib.Path) -> None:
    """Remove unfinished work that never carried a save's name."""
    for suffix in ("", "-wal", "-shm", "-journal", SUFFIX):
        path.with_name(path.name + suffix).unlink(missing_ok=True)


def _check_policy(conn: sqlite3.Connection, name: str) -> None:
    row = conn.execute("SELECT rules_version, calendar, scheduling FROM world_policy").fetchone()
    if row is None:
        raise SaveError(f"{name} does not say which rules it uses, so it cannot be opened safely")
    if row[0] == 1 and row[2] == "event":
        raise SaveError(
            f"{name} was made by Stage 1A M1, whose worlds this version cannot continue: "
            "timers are now stored differently, and there is no converter. The file was not "
            "changed; open it with the M1 version")
    if row[0] == 2 and row[2] == "event":
        raise SaveError(
            f"{name} was made by Stage 1A M2A, whose worlds this version cannot continue: "
            "their people have no school or working lives, and none can be invented for a world "
            "that is already running. The file was not changed; open it with the M2A version")
    if row[0] == 3 and row[2] == "event":
        raise SaveError(
            f"{name} was made by the first step of M2B, whose worlds this version cannot "
            "continue: nobody in them has a date for starting or leaving school, and people "
            "could retire before 60. The file was not changed; open it with the version that "
            "made it, or make a new world")
    if row[0] == 4 and row[2] == "event":
        raise SaveError(
            f"{name} was made by part 1 of step A, whose worlds this version cannot continue: "
            "their workplaces never recorded whom they served at the start, so nothing can say "
            "when they should grow or shrink. The file was not changed; open it with the version "
            "that made it, or make a new world")
    if row[0] == 5 and row[2] == "event":
        raise SaveError(
            f"{name} was made by the first version of part 2 of step A, whose worlds this version "
            "cannot continue: when a workplace closes, the others now take over its work sooner, "
            "so the same world would go on differently. The file was not changed; open it with "
            "the version that made it, or make a new world")
    if row[0] == 6 and row[2] == "event":
        raise SaveError(
            f"{name} was made by part 2 of step A, whose worlds this version cannot continue: "
            "nobody in them has a date for high school or for being offered a promotion, and "
            "leaving school early was saved as finishing it. The file was not changed; open it "
            "with the version that made it, or make a new world")
    if row[0] == 7 and row[2] == "event":
        raise SaveError(
            f"{name} was made by the first version of part 3 of step A, whose worlds this version "
            "cannot continue: people who dropped out of high school could go to college in them, "
            "and in some it has already happened. The file was not changed; open it with the "
            "version that made it, or make a new world")
    rules = QUARTERLY_RULES if row[2] == "quarterly" else SUPPORTED_RULES
    for what, found, known in (("rules version", row[0], rules),
                               ("calendar", row[1], SUPPORTED_CALENDARS)):
        if found not in known:
            raise SaveError(
                f"{name} uses {what} {found}, but this version of Origin supports only "
                f"{', '.join(map(str, known))}. Continuing would change how its world works. "
                "The file was not changed; open it with the version that made it")


def _check(path: pathlib.Path) -> int:
    """Read-only look, so a refused file is never modified."""
    if not path.is_file():
        raise SaveError(f"{path.name} does not exist")
    _check_log(path)

    def read(conn: sqlite3.Connection) -> int:
        application = conn.execute("PRAGMA application_id").fetchone()[0]
        version = conn.execute("PRAGMA user_version").fetchone()[0]
        if application != APPLICATION_ID:
            raise SaveError(f"{path.name} is not an Origin save")
        if version > SCHEMA_VERSION:
            raise SaveError(f"{path.name} is from a newer version of the game")
        if version >= 2:
            _check_policy(conn, path.name)
        return version

    try:
        return _look(path, read)
    except sqlite3.DatabaseError as error:
        raise SaveError(f"{path.name} is not an Origin save") from error


def save_version(path: pathlib.Path) -> int:
    return _check(pathlib.Path(path))


def check_current(path: pathlib.Path) -> None:
    """Refuse, with the reason, anything this version cannot open as it is."""
    path = pathlib.Path(path)
    if _check(path) not in (*_ALSO_OPENED, SCHEMA_VERSION):
        raise SaveError(f"{path.name} is from an older version: upgrade it to a new file with "
                        "python -m origin upgrade OLD NEW")


def open_save(path: pathlib.Path) -> Store:
    path = pathlib.Path(path)
    check_current(path)
    return Store(path, _connect(path))


def upgrade(source: pathlib.Path, dest: pathlib.Path) -> None:
    """Write an upgraded copy. The source is only read and dest is never replaced."""
    source, dest = pathlib.Path(source), pathlib.Path(dest)
    version = _check(source)
    if dest.exists():
        raise SaveError(f"{dest.name} already exists")
    if version >= SCHEMA_VERSION:
        raise SaveError(f"{source.name} needs no upgrade")
    temporary = dest.with_name(dest.name + ".tmp")
    discard(temporary)
    try:
        target = sqlite3.connect(temporary, isolation_level=None)
        try:
            with _peek(source) as reader:
                reader.backup(target)
            _migrate(target, version)
            if version < 2:  # schema 1 never stored its settings
                _record_policy(target, "quarterly", default_config(), assumed=True)
            target.execute("VACUUM")  # give back the room that larger records left
        finally:
            target.close()
        set_aside(dest)
        os.rename(temporary, dest)  # refuses an existing dest on Windows
    except sqlite3.DatabaseError as error:
        raise SaveError(f"{source.name} could not be upgraded") from error
    finally:
        discard(temporary)


def save_copy(store: Store, dest: pathlib.Path) -> None:
    """Write a consistent copy, replacing dest only once the copy is complete. The copy
    is a save of its own, with its own identity."""
    dest = pathlib.Path(dest)
    if dest.exists() and os.path.samefile(dest, store.path):
        raise SaveError("a save cannot be copied over itself")
    temporary = dest.with_name(dest.name + ".tmp")
    discard(temporary)
    try:
        target = sqlite3.connect(temporary, isolation_level=None)
        try:
            store.conn.backup(target)
            target.execute("UPDATE save_identity SET save_id = lower(hex(randomblob(16))),"
                           " previous = mark, mark = lower(hex(randomblob(16)))")
        finally:
            target.close()
        owner = Ownership(dest)
        try:
            with owner.held(SaveBusy(dest)):
                _settle(dest)
                os.replace(temporary, dest)
        finally:
            owner.close()
    finally:
        discard(temporary)


def _settle(dest: pathlib.Path) -> None:
    """Leave no log beside dest, so none is ever replayed into the new copy."""
    if dest.exists():
        _check_log(dest)  # a log that cannot be folded in may be all that is left: refuse
        try:
            conn = sqlite3.connect(dest, isolation_level=None, timeout=1)
            try:
                conn.execute("PRAGMA journal_mode = DELETE")  # needs the file to itself
            finally:
                conn.close()
        except sqlite3.OperationalError as error:
            raise SaveError(f"{dest.name} is in use and cannot be replaced") from error
        except sqlite3.DatabaseError:
            pass  # not a database, and it has no log
    set_aside(dest)
