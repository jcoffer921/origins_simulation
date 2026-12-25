"""The headless runner: the same command service, no browser."""
import io
import json
from unittest import mock

from origin.__main__ import main
from origin.engine.clock import DAY
from origin.store import db
from origin.store.db import open_save
from tests.helpers import StoreCase


class Headless(StoreCase):
    def run_cli(self, *argv):
        with mock.patch("sys.stdout", new_callable=io.StringIO) as out, \
                mock.patch("sys.stderr", new_callable=io.StringIO) as errors:
            try:
                main(["--saves", str(self.directory), *argv])
                code = 0
            except SystemExit as stop:
                code = stop.code
        return code, out.getvalue() + errors.getvalue()

    def test_new_advance_and_status(self):
        self.assertEqual(self.run_cli("new", "a", "--seed", "4")[0], 0)
        self.assertEqual(self.run_cli("advance", "a", "--months", "2")[0], 0)
        code, text = self.run_cli("status", "a")
        self.assertEqual(code, 0)
        for part in ("2026-03-01", "living 2000", "Millbrook 1100"):
            self.assertIn(part, text)

    def test_a_refusal_is_a_message_not_a_traceback(self):
        code, text = self.run_cli("status", "nothing")
        self.assertEqual(code, 1)
        self.assertIn("does not exist", text)
        self.assertNotIn("Traceback", text)

    def test_an_interrupted_run_is_shown_resumed_or_cancelled_by_name(self):
        self.run_cli("new", "a", "--seed", "4")
        for command, date in (("resume", "2026-04-01"), ("cancel", "2026-04-01")):
            store = open_save(self.directory / "a.save")
            store.conn.execute("INSERT INTO command_record VALUES (?, 'x', ?)",
                               (command, json.dumps({"target": 90 * DAY if command == "resume"
                                                     else 200 * DAY})))
            store.close()
            self.assertIn("interrupted", self.run_cli("status", "a")[1])
            code, text = self.run_cli("advance", "a", "--months", "1")
            self.assertEqual(code, 1)
            self.assertIn("cancel", text)
            code, text = self.run_cli(command, "a")
            self.assertEqual(code, 0, text)
            self.assertIn(date, text)
            self.assertNotIn("interrupted", text)

    def test_upgrade_writes_a_second_save(self):
        with mock.patch.object(db, "MIGRATIONS", db.MIGRATIONS[:1]), \
                mock.patch.object(db, "SCHEMA_VERSION", 2), \
                mock.patch.object(db, "RULES_VERSION", 1):
            db.create_save(self.directory / "old.save", seed=1, cap=10).close()
        code, text = self.run_cli("status", "old")
        self.assertEqual(code, 1)
        self.assertIn("upgrade", text)
        self.assertEqual(self.run_cli("upgrade", "old", "new")[0], 0)
        self.assertIn("living 0", self.run_cli("status", "new")[1])

    def test_an_m1_world_is_refused_with_the_reason(self):
        with mock.patch.object(db, "MIGRATIONS", db.MIGRATIONS[:2]), \
                mock.patch.object(db, "SCHEMA_VERSION", 3), \
                mock.patch.object(db, "RULES_VERSION", 1):
            db.create_save(self.directory / "old.save", seed=1, cap=10,
                           scheduling="event").close()
        for command in (("status", "old"), ("advance", "old", "--months", "1"),
                        ("upgrade", "old", "new")):
            code, text = self.run_cli(*command)
            self.assertEqual(code, 1)
            self.assertIn("no converter", text)
            self.assertNotIn("Traceback", text)
