import dataclasses
import pathlib
import sqlite3
from unittest import mock

from origin.config import default_config
from origin.engine.clock import DAY
from origin.store import db
from origin.store.db import SaveError, create_save, open_save, upgrade
from origin.store.digest import legacy_digest, world_digest
from origin.store.events import record_event
from origin.store.policy import effective_config, read_policy
from tests.helpers import StoreCase


class Policy(StoreCase):
    def old_save(self, name="old.save") -> pathlib.Path:
        """A schema-1 save, as M0 wrote it."""
        path = self.directory / name
        with mock.patch.object(db, "MIGRATIONS", []), mock.patch.object(db, "SCHEMA_VERSION", 1):
            store = create_save(path, seed=5, cap=10)
            record_event(store, sim_time=0, kind="a", payload={})
            store.close()
        return path

    def test_new_save_records_its_policy(self):
        policy = read_policy(self.new_store())
        self.assertEqual(policy.scheduling, "quarterly")
        self.assertFalse(policy.settings_assumed)
        self.assertEqual(policy.settings["p_escalate"], default_config().p_escalate)

    def test_event_world_keeps_its_rules_when_the_config_changes(self):
        store = self.track(create_save(self.directory / "e.save", seed=1, cap=10,
                                       scheduling="event"))
        changed = dataclasses.replace(default_config(), quiet_decay_seconds=DAY, page_size=3)
        used = effective_config(store, changed)
        self.assertEqual(used.quiet_decay_seconds, default_config().quiet_decay_seconds)
        self.assertEqual(used.page_size, 3)  # how work is paged is not a rule

    def test_quarterly_world_still_takes_the_callers_config(self):
        changed = dataclasses.replace(default_config(), quiet_decay_seconds=DAY)
        self.assertEqual(effective_config(self.new_store(), changed), changed)

    def test_open_refuses_an_old_save_without_touching_it(self):
        path = self.old_save()
        before = path.read_bytes()
        with self.assertRaisesRegex(SaveError, "upgrade"):
            open_save(path)
        self.assertEqual(path.read_bytes(), before)

    def test_upgrade_writes_a_new_quarterly_save(self):
        path, dest = self.old_save(), self.directory / "new.save"
        before = path.read_bytes()
        upgrade(path, dest)
        store = self.track(open_save(dest))
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(read_policy(store).scheduling, "quarterly")
        self.assertTrue(read_policy(store).settings_assumed)
        source = sqlite3.connect(path)
        self.addCleanup(source.close)
        self.assertEqual(store.seed, source.execute("SELECT seed FROM world").fetchone()[0])
        self.assertEqual(store.conn.execute("SELECT COUNT(*) FROM event").fetchone()[0], 1)

    def test_upgrade_keeps_legacy_state(self):
        path, dest = self.old_save(), self.directory / "new.save"
        with mock.patch.object(db, "MIGRATIONS", []), mock.patch.object(db, "SCHEMA_VERSION", 1):
            old = open_save(path)
            expected = legacy_digest(old)
            old.close()
        upgrade(path, dest)
        self.assertEqual(legacy_digest(self.track(open_save(dest))), expected)

    def test_upgrade_never_overwrites(self):
        path, dest = self.old_save(), self.directory / "new.save"
        dest.write_bytes(b"mine")
        with self.assertRaisesRegex(SaveError, "exists"):
            upgrade(path, dest)
        self.assertEqual(dest.read_bytes(), b"mine")

    def test_failed_upgrade_leaves_no_trace(self):
        path, dest = self.old_save(), self.directory / "new.save"
        before = path.read_bytes()
        with mock.patch.object(db, "MIGRATIONS", [*db.MIGRATIONS, "CREATE TABLE ("]), \
                mock.patch.object(db, "SCHEMA_VERSION", db.SCHEMA_VERSION + 1):
            with self.assertRaises(SaveError):
                upgrade(path, dest)
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(list(self.directory.glob("new.save*")), [])

    def test_policy_is_part_of_the_world(self):
        quarterly = self.new_store(name="q.save")
        event = self.track(create_save(self.directory / "e.save", seed=1, cap=100,
                                       scheduling="event"))
        self.assertNotEqual(world_digest(quarterly), world_digest(event))
        self.assertEqual(legacy_digest(quarterly), legacy_digest(event))
