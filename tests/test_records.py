"""Schema 5: smaller records that lose nothing."""
import sqlite3
from unittest import mock

from origin.engine.population import check_invariants
from origin.store import db, known
from origin.store.db import create_save, open_save, upgrade
from origin.store.digest import legacy_digest
from origin.store.events import record_event
from tests.helpers import StoreCase

# Repeats, an exact duplicate, odd text and an uneven confidence.
ROWS = [(7, 1, 2, "occupation", "baker", "observed", 0.1 + 0.2, 5),
        (8, 1, 2, "occupation", "baker", "observed", 0.1 + 0.2, 5),
        (9, 1, 2, "occupation", "nurse", "told", 1 / 3, 90),
        (12, 1, 1, "name", "", "observed", 1.0, -40),
        (13, 3, 1, "name", "Zoë 'Z' 日本", "it's said", 0.0, 2**40)]
COLUMNS = "id, observer_id, subject_id, fact, value, source, confidence, observed_at"


class SmallerRecords(StoreCase):
    def old_save(self, knowledge=ROWS):
        """A schema 4 world, as that version wrote it."""
        path = self.directory / "old.save"
        with mock.patch.object(db, "MIGRATIONS", db.MIGRATIONS[:3]), \
                mock.patch.object(db, "SCHEMA_VERSION", 4):
            store = create_save(path, seed=1, cap=10, scheduling="event")
            first = record_event(store, sim_time=1, kind="a", payload={"n": 1})
            second = record_event(store, sim_time=2, kind="b", payload={}, cause_event_id=first)
            record_event(store, sim_time=3, kind="c", payload={}, cause_event_id=second)
            store.conn.executemany(
                f"INSERT INTO knowledge ({COLUMNS}) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", knowledge)
            before = legacy_digest(store)
            store.close()
        return path, before

    def upgraded(self, **options):
        path, before = self.old_save(**options)
        new = self.directory / "new.save"
        upgrade(path, new)
        return self.track(open_save(new)), before

    def test_an_upgrade_keeps_every_fact_date_and_cause(self):
        store, before = self.upgraded()
        self.assertEqual(store.conn.execute(
            f"SELECT {COLUMNS} FROM knowledge ORDER BY id").fetchall(), ROWS)
        self.assertEqual(legacy_digest(store), before)
        self.assertEqual(check_invariants(store), [])
        self.assertEqual(store.conn.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_an_upgraded_save_is_smaller(self):
        many = [(i + 1, i // 10 + 1, i % 97, "occupation", "unknown", "observed", 0.5, i)
                for i in range(40_000)]  # enough that the empty tables of later schemas hardly count
        store, _ = self.upgraded(knowledge=many)
        store.close()
        self.assertLess(store.path.stat().st_size,
                        0.6 * (self.directory / "old.save").stat().st_size)

    def test_what_someone_knows_is_written_and_read_back_unchanged(self):
        store = self.new_store()
        with store.transaction():
            known.record_many(store, ROWS[:2])
            known.record_many(store, ROWS[2:])
        self.assertEqual(store.conn.execute(
            f"SELECT {COLUMNS} FROM knowledge ORDER BY id").fetchall(), ROWS)

    def test_repeated_words_are_stored_once(self):
        store = self.new_store()
        with store.transaction():
            known.record_many(store, ROWS)
        texts = [row[0] for row in store.conn.execute("SELECT text FROM term")]
        self.assertEqual(sorted(texts), sorted({t for row in ROWS for t in row[3:6]}))

    def test_a_word_in_use_can_never_change_its_meaning(self):
        store = self.new_store()
        with store.transaction():
            known.record_many(store, ROWS)
        for sql in ("UPDATE term SET text = 'x'", "DELETE FROM term"):
            with self.assertRaisesRegex(sqlite3.DatabaseError, "append-only"):
                store.conn.execute(sql)

    def test_only_events_with_a_cause_are_in_the_index_of_causes(self):
        store, _ = self.upgraded()
        sql = store.conn.execute(
            "SELECT sql FROM sqlite_master WHERE name = 'event_cause'").fetchone()[0]
        self.assertIn("IS NOT NULL", sql)
        query = "SELECT id FROM event WHERE cause_event_id = ?"
        plan = store.conn.execute(f"EXPLAIN QUERY PLAN {query}", (1,)).fetchone()[3]
        self.assertIn("event_cause", plan)
        self.assertEqual(store.conn.execute(query, (1,)).fetchall(), [(2,)])
