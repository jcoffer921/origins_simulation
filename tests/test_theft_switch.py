"""Thefts are switched off for new worlds until Jay brings them back (CONFIRMED, 2027-01-02).
The code stays, and a world that has them goes on as it did (test_theft.py, test_theft_lies.py)."""
import contextlib
import json

from origin.config import default_config, with_thefts
from origin.engine.clock import YEAR
from origin.engine.scheduler import advance
from origin.store.db import open_save
from origin.world.region import create_world
from tests.helpers import StoreCase, engine, rust_built

VERSIONS = ("python", "rust") if rust_built() else ("python",)
# What the world holds besides the thefts: its settings say whether it has any, and its identity is random.
OWN = {"world_policy", "save_identity", "command_record"}


def tables(conn) -> dict:
    return {name: conn.execute(f'SELECT * FROM "{name}"').fetchall() for name, in conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall()}


class Switch(StoreCase):
    def test_the_usual_settings_have_no_thefts(self):
        self.assertNotIn("theft", default_config().work)

    def test_the_rates_are_kept_for_when_they_come_back(self):
        rates = with_thefts().work["theft"]
        self.assertEqual((rates["every"], rates["chance"], rates["stays"]), (30, 0.1, 0.8))
        self.assertNotIn("on", rates)  # a switch of the file, never saved with a world
        self.assertEqual(with_thefts(chance=1.0).work["theft"], rates | {"chance": 1.0})
        self.assertNotIn("theft", default_config().work)

    def test_a_new_world_has_none_and_all_else_is_the_same(self):
        """Jobs, school, feelings and everything else, for the same seed."""
        for version in VERSIONS:
            found = []
            for name, config in (("with", with_thefts(chance=1.0, resentful_from=5)), ("without", default_config())):
                path = self.directory / f"{version}-{name}.save"
                create_world(path, seed=31, config=config)
                with engine(version), contextlib.closing(open_save(path)) as store:
                    advance(store, default_config(), 3 * YEAR)
                    found.append(tables(store.conn))
            thefts, none = found
            self.assertGreater(len(thefts["theft"]), 3)
            self.assertEqual([name for name in none if name.startswith("theft") and none[name]], [])
            self.assertNotIn("theft", json.loads(none["world_policy"][0][6])["work"])
            for name in ("job", "education", "feeling", "encounter", "encounter_side", "event", "post", "application"):
                self.assertGreater(len(none[name]), 0, name)
            self.assertEqual([name for name in none if not name.startswith("theft") and name not in OWN
                              and none[name] != thefts[name]], [])
