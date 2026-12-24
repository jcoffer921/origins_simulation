import pathlib
import tempfile
import unittest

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
