import getpass
import json
import pathlib
import platform
import tempfile
import unittest
from unittest import mock

from origin.bench.__main__ import run
from origin.bench.report import render
from origin.bench.workloads import WORKLOADS

SIZE = 200


class Bench(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.out = pathlib.Path(cls.directory.name)
        names = ["generate", *WORKLOADS]
        cls.results = {name: run(SIZE, name, cls.out, profile=name == "surge", days=30)
                       for name in names}

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def test_every_workload_reports_metrics(self):
        self.assertEqual(set(self.results), {"generate", "routine", "routine_quarterly", "surge",
                                             "storage", "queries", "journal", "skip"})
        for name, result in self.results.items():
            self.assertTrue(result["metrics"], name)
            for metric, value in result["metrics"].items():
                if not metric.startswith("growth_"):
                    self.assertGreaterEqual(value, 0, f"{name}.{metric}")
            self.assertGreater(result["metrics"]["peak_memory_bytes"], 0)

    def test_invariants_hold_after_each(self):
        for name, result in self.results.items():
            self.assertEqual(result["invariant_failures"], [], name)

    def test_surge_does_what_it_says(self):
        metrics = self.results["surge"]["metrics"]
        self.assertEqual(metrics["deaths"], SIZE // 10)
        self.assertEqual(metrics["restores"], SIZE // 10)
        self.assertEqual(metrics["escalations"], SIZE // 10)
        self.assertGreater(metrics["births"], 0)

    def test_partial_year_is_marked_extrapolated(self):
        self.assertEqual(self.results["routine"]["metrics"]["extrapolated"], 1)

    def test_work_copies_are_removed(self):
        self.assertEqual(sorted(p.name for p in self.out.glob("*.save*")), [f"base-{SIZE}.save"])

    def test_report_has_no_identifying_text(self):
        text = render(self.out) + "".join(
            path.read_text(encoding="utf-8") for path in self.out.glob("*.json"))
        for secret in (getpass.getuser(), platform.node(), str(pathlib.Path.home())):
            self.assertNotIn(secret.lower(), text.lower())
            self.assertNotIn(json.dumps(secret)[1:-1].lower(), text.lower())
        self.assertIn("routine", text)


class InterruptedGenerate(unittest.TestCase):
    def test_half_built_save_is_never_used_as_the_base(self):
        def stop_halfway(*_, **__):
            raise KeyboardInterrupt

        with tempfile.TemporaryDirectory() as directory:
            out = pathlib.Path(directory)
            with mock.patch("origin.bench.__main__.generate", stop_halfway):
                with self.assertRaises(KeyboardInterrupt):
                    run(SIZE, "generate", out)
            self.assertFalse((out / f"base-{SIZE}.save").exists())
