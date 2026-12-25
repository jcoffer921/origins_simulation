import sqlite3

from origin.config import default_config
from origin.store.db import SaveError, open_save, save_copy
from origin.store.digest import world_digest
from origin.store.events import record_event
from tests.helpers import StoreCase


def kinds(store):
    return [row[0] for row in store.conn.execute("SELECT kind FROM event ORDER BY id")]


class Saves(StoreCase):
    def test_reopen_keeps_state(self):
        store = self.new_store(seed=9)
        record_event(store, sim_time=5, kind="a", payload={"n": 1})
        store.sim_time = 5
        before = world_digest(store)
        store.close()
        reopened = self.track(open_save(store.path))
        self.assertEqual(world_digest(reopened), before)
        self.assertEqual((reopened.seed, reopened.sim_time), (9, 5))

    def test_cache_setting_applies_to_new_and_reopened_saves(self):
        wanted = -default_config().cache_mb * 1024
        store = self.new_store()
        self.assertEqual(store.conn.execute("PRAGMA cache_size").fetchone()[0], wanted)
        store.close()
        reopened = self.track(open_save(store.path))
        self.assertEqual(reopened.conn.execute("PRAGMA cache_size").fetchone()[0], wanted)

    def test_history_is_append_only(self):
        store = self.new_store()
        record_event(store, sim_time=0, kind="a", payload={})
        for sql in ("UPDATE event SET kind='x'", "DELETE FROM event"):
            with self.assertRaisesRegex(sqlite3.DatabaseError, "append-only"):
                store.conn.execute(sql)

    def test_nested_transaction_rolls_back_inner_only(self):
        store = self.new_store()
        with store.transaction():
            record_event(store, sim_time=0, kind="outer", payload={})
            with self.assertRaises(RuntimeError):
                with store.transaction():
                    record_event(store, sim_time=0, kind="inner", payload={})
                    raise RuntimeError
        self.assertEqual(kinds(store), ["outer"])

    def test_rollback_restores_cached_time(self):
        store = self.new_store()
        with self.assertRaises(RuntimeError):
            with store.transaction():
                store.sim_time = 99
                raise RuntimeError
        self.assertEqual(store.sim_time, 0)

    def test_refuses_foreign_file(self):
        text = self.directory / "notes.txt"
        text.write_bytes(b"not a database at all, just some notes")
        other = self.directory / "other.db"
        connection = sqlite3.connect(other)
        connection.execute("CREATE TABLE t (x)")
        connection.close()
        for path in (text, other):
            original = path.read_bytes()
            with self.assertRaises(SaveError):
                open_save(path)
            self.assertEqual(path.read_bytes(), original)

    def test_refuses_missing_file_without_creating_it(self):
        with self.assertRaises(SaveError):
            open_save(self.directory / "absent.save")
        self.assertFalse((self.directory / "absent.save").exists())

    def test_create_refuses_to_overwrite(self):
        self.new_store()
        with self.assertRaises(SaveError):
            self.new_store()

    def test_refuses_newer_version(self):
        store = self.new_store()
        store.conn.execute("PRAGMA user_version = 99")
        store.close()
        with self.assertRaisesRegex(SaveError, "newer"):
            open_save(store.path)

    def test_save_copy_replaces_atomically(self):
        store = self.new_store()
        destination = self.directory / "copy.save"
        save_copy(store, destination)
        record_event(store, sim_time=0, kind="later", payload={})
        save_copy(store, destination)
        self.assertEqual(world_digest(self.track(open_save(destination))), world_digest(store))
        self.assertEqual(list(self.directory.glob("*.tmp")), [])
