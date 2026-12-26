"""When a timing session counts (the owner's rule of 2026-12-26)."""
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

from m2b_first_step import verdict  # noqa: E402


class TimingRule(unittest.TestCase):
    def test_references_inside_the_window_leave_the_result_as_it_is(self):
        self.assertEqual(verdict([11.07, 13.53], 9.3, 9.3), ("PASS", None))
        self.assertEqual(verdict([11.07, 13.53], 9.31, 9.3), ("FAIL", None))

    def test_one_slow_reference_and_nothing_counts(self):
        self.assertEqual(verdict([12.0, 13.54], 5.0, 9.3), ("DOES NOT COUNT", None))
        self.assertEqual(verdict([10.0, 13.54], 5.0, 9.3), ("DOES NOT COUNT", None))

    def test_a_fast_reference_asks_more_of_a_pass(self):
        self.assertEqual(verdict([11.06, 10.0, 12.0], 7.0, 9.3), ("PASS", 8.61))
        self.assertEqual(verdict([10.0, 12.0], 8.0, 9.3), ("DOES NOT COUNT", 9.84))

    def test_a_failure_on_a_fast_computer_is_a_failure(self):
        self.assertEqual(verdict([10.0], 9.4, 9.3), ("FAIL", 11.56))

    def test_the_tool_still_explains_itself(self):
        done = subprocess.run([sys.executable, str(ROOT / "tools/m2b_first_step.py")],
                              capture_output=True, text=True)
        self.assertIn("deciding", done.stderr)
