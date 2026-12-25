"""The headless runner: the same command service, no browser."""
import io
from unittest import mock

from origin.__main__ import main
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
