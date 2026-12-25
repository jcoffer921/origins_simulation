"""Save files: one SQLite database per world. The Engine is the only writer."""
import contextlib
import os
import pathlib
import sqlite3

from origin.config import default_config

APPLICATION_ID = 0x4F52474E  # "ORGN"
SCHEMA_VERSION = 1
# MIGRATIONS[i] upgrades version i + 1 to i + 2. Append only.
MIGRATIONS: list[str] = []
_SCHEMA = pathlib.Path(__file__).with_name("schema.sql")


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
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA synchronous = NORMAL")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute(f"PRAGMA cache_size = {-default_config().cache_mb * 1024}")
    return conn


def create_save(path: pathlib.Path, *, seed: int, cap: int, birth_margin: int = 0) -> Store:
    path = pathlib.Path(path)
    if path.exists():
        raise SaveError(f"{path.name} already exists")
    conn = _connect(path)
    conn.executescript("BEGIN;" + _SCHEMA.read_text(encoding="utf-8") + "COMMIT;")
    conn.execute("INSERT INTO world (id, seed, cap, birth_margin) VALUES (1, ?, ?, ?)",
                 (seed, cap, birth_margin))
    conn.execute(f"PRAGMA application_id = {APPLICATION_ID}")
    conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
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


def open_save(path: pathlib.Path) -> Store:
    path = pathlib.Path(path)
    version = _check(path)
    conn = _connect(path)
    for step, script in enumerate(MIGRATIONS[version - 1:], start=version + 1):
        conn.executescript(f"BEGIN;{script};PRAGMA user_version = {step};COMMIT;")
    return Store(path, conn)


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
