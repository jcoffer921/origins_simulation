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
