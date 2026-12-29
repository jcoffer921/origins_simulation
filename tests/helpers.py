import contextlib
import inspect
import os
import pathlib
import tempfile
import unittest
from unittest import mock

from origin.store.db import Store, create_save


class StoreCase(unittest.TestCase):
    """Gives each test its own directory and closes every store it opened."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = pathlib.Path(directory.name)

    def new_store(self, cap=100, seed=1, name="world.save") -> Store:
        return self.track(create_save(self.directory / name, seed=seed, cap=cap))

    def track(self, store: Store) -> Store:
        self.addCleanup(store.close)
        return store


def build_world(store, people: int, birth_time: int = -30 * 31_557_600):
    """One region and household, with people created through the real command."""
    from origin.engine import lifecycle
    from origin.store.people import add_household, add_region

    region = add_region(store, "Test region")
    household = add_household(store, region)
    ids = []
    for number in range(people):
        result = lifecycle.create_person(
            store, command_key=f"seed:{number}", birth_time=birth_time, sex="f",
            region_id=region, household_id=household, traits=(1, 2, 3))
        ids.extend(result.entity_ids)
    return ids, region, household


class Inside:
    """A player view whose answers name people by the internal numbers again, so that a test can say
    whom it means. Pages never see this: they get the public ones."""

    def __init__(self, view):
        self._view = view

    def __getattr__(self, name):
        found = getattr(self._view, name)
        return (lambda *args, **options: self._named(found(*args, **options))) if inspect.ismethod(found) \
            else found

    def _named(self, answer):
        if isinstance(answer, list):
            return [self._named(item) for item in answer]
        if not isinstance(answer, dict):
            return answer
        return {key: self._view.numbers.whose(value) if key == "id" and isinstance(value, int)
                else self._named(value) for key, value in answer.items()}


def same_numbers(store) -> None:
    """Worlds that a test compares with each other need the same public numbers."""
    with store.transaction():
        store.conn.execute("UPDATE save_identity SET save_id = ?", ("5a" * 16,))
    # A log that names another save than the file does is refused, so nothing may stay in the log.
    store.conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")


def engine(name: str):
    """Run the block with one version of the engine: "python" or "rust"."""
    return mock.patch.dict(os.environ, {"ORIGIN_ENGINE": name})


def rust_built() -> bool:
    from origin.engine import versions

    return versions.part()[0] is not None


@contextlib.contextmanager
def power_cut():
    """The running version dies inside a page: Python's at a timer, Rust's while it is writing
    that page, with its events and tables already in the open transaction."""
    from origin.engine import commands, processes, rust_page, versions

    owner, name, last = ((rust_page.Helper, "write_page", 5) if versions.chosen() == "rust"
                         else (processes, "fire", 500))
    real, calls = getattr(owner, name), []

    def failing(*arguments):
        calls.append(1)
        if len(calls) == last:
            raise RuntimeError("power cut")
        real(*arguments)

    with mock.patch.object(owner, name, failing), mock.patch.object(commands, "PAGE_SIZE", 100):
        yield
