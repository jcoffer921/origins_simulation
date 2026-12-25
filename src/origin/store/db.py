"""Save files: one SQLite database per world. The Engine is the only writer."""
import contextlib
import dataclasses
import json
import os
import pathlib
import sqlite3

from origin.config import Config, default_config

APPLICATION_ID = 0x4F52474E  # "ORGN"
SCHEMA_VERSION = 2
RULES_VERSION = 1
CALENDAR = "gregorian-utc-1"
_SCHEMA = pathlib.Path(__file__).with_name("schema.sql")
# MIGRATIONS[i] upgrades version i + 1 to i + 2. Append only.
MIGRATIONS: list[str] = [
    pathlib.Path(__file__).with_name("schema_v2.sql").read_text(encoding="utf-8")]


class SaveError(Exception):
    pass


class Store:
    def __init__(self, path: pathlib.Path, conn: sqlite3.Connection):
        self.path = path
        self.conn = conn
        self.on_scheduled = None  # set while advancing, so new items join the page
        self.on_cancelled = None
        self._depth = 0
        self.seed = conn.execute("SELECT seed FROM world").fetchone()[0]
        self.versioned = conn.execute("PRAGMA user_version").fetchone()[0] >= 2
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

    @contextlib.contextmanager
    def transaction(self):
        name = f"s{self._depth}"
        self.conn.execute(f"SAVEPOINT {name}" if self._depth else "BEGIN IMMEDIATE")
        self._depth += 1
        try:
            if self._depth == 1:
                self._reload()  # another handle may have written since we last looked
            yield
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


def _connect(path: pathlib.Path) -> sqlite3.Connection:
    conn = sqlite3.connect(path, isolation_level=None)
    try:
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA synchronous = NORMAL")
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
    conn = _connect(path)
    conn.executescript("BEGIN;" + _SCHEMA.read_text(encoding="utf-8") + "COMMIT;")
    conn.execute("INSERT INTO world (id, seed, cap, birth_margin) VALUES (1, ?, ?, ?)",
                 (seed, cap, birth_margin))
    conn.execute(f"PRAGMA application_id = {APPLICATION_ID}")
    conn.execute("PRAGMA user_version = 1")
    _migrate(conn, 1)
    if SCHEMA_VERSION >= 2:
        _record_policy(conn, scheduling, config or default_config(), assumed=False)
    return Store(path, conn)


def _check(path: pathlib.Path) -> int:
    """Read-only look, so a refused file is never modified."""
    if not path.is_file():
        raise SaveError(f"{path.name} does not exist")
    try:
        conn = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
        try:
            application = conn.execute("PRAGMA application_id").fetchone()[0]
            version = conn.execute("PRAGMA user_version").fetchone()[0]
        finally:
            conn.close()
    except sqlite3.DatabaseError as error:
        raise SaveError(f"{path.name} is not an Origin save") from error
    if application != APPLICATION_ID:
        raise SaveError(f"{path.name} is not an Origin save")
    if version > SCHEMA_VERSION:
        raise SaveError(f"{path.name} is from a newer version of the game")
    return version


def save_version(path: pathlib.Path) -> int:
    return _check(pathlib.Path(path))


def open_save(path: pathlib.Path) -> Store:
    path = pathlib.Path(path)
    if _check(path) < SCHEMA_VERSION:
        raise SaveError(f"{path.name} is from an older version: upgrade it to a new file")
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
    temporary.unlink(missing_ok=True)
    try:
        reader = sqlite3.connect(f"{source.resolve().as_uri()}?mode=ro", uri=True)
        target = sqlite3.connect(temporary, isolation_level=None)
        try:
            reader.backup(target)
            _migrate(target, version)
            if version < 2:  # schema 1 never stored its settings
                _record_policy(target, "quarterly", default_config(), assumed=True)
        finally:
            target.close()
            reader.close()
        os.rename(temporary, dest)  # refuses an existing dest on Windows
    except sqlite3.DatabaseError as error:
        raise SaveError(f"{source.name} could not be upgraded") from error
    finally:
        temporary.unlink(missing_ok=True)


def save_copy(store: Store, dest: pathlib.Path) -> None:
    """Write a consistent copy, replacing dest only once the copy is complete."""
    dest = pathlib.Path(dest)
    if dest.exists() and os.path.samefile(dest, store.path):
        raise SaveError("a save cannot be copied over itself")
    temporary = dest.with_name(dest.name + ".tmp")
    temporary.unlink(missing_ok=True)
    try:
        target = sqlite3.connect(temporary)
        try:
            store.conn.backup(target)
        finally:
            target.close()
        _settle(dest)
        os.replace(temporary, dest)
    finally:
        temporary.unlink(missing_ok=True)


def _settle(dest: pathlib.Path) -> None:
    """Fold in or discard an old log, so it is never replayed into the new copy."""
    if dest.exists():
        try:
            conn = sqlite3.connect(dest, isolation_level=None, timeout=1)
            try:
                conn.execute("PRAGMA journal_mode = DELETE")  # needs the file to itself
            finally:
                conn.close()
        except sqlite3.OperationalError as error:
            raise SaveError(f"{dest.name} is in use and cannot be replaced") from error
        except sqlite3.DatabaseError:
            pass  # not a database: nothing in its log is worth keeping
    for suffix in ("-wal", "-shm", "-journal"):
        dest.with_name(dest.name + suffix).unlink(missing_ok=True)
