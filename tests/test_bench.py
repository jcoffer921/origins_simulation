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
from origin.config import load_config
from origin.engine.clock import DAY
from origin.engine.population import check_invariants
from origin.store.db import create_save
from origin.store.digest import world_digest
from origin.world.synthetic import generate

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
        self.assertEqual(set(self.results), {"generate", "routine", "adaptive", "surge",
                                             "storage", "queries", "journal", "skip", "events"})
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
        self.assertEqual(sorted(p.name for p in self.out.glob("*.save*")), [f"base-{SIZE}-30d.save", f"base-{SIZE}-90d.save",
                          f"base-{SIZE}-events.save"])

    def test_report_has_no_identifying_text(self):
        text = render(self.out) + "".join(
            path.read_text(encoding="utf-8") for path in self.out.glob("*.json"))
        for secret in (getpass.getuser(), platform.node(), str(pathlib.Path.home())):
            self.assertNotIn(secret.lower(), text.lower())
            self.assertNotIn(json.dumps(secret)[1:-1].lower(), text.lower())
        self.assertIn("routine", text)


    def test_event_workload_runs_the_m1_scheduler_and_counts_its_timers(self):
        metrics = self.results["events"]["metrics"]
        self.assertGreater(metrics["timers_initiative"], 0)
        self.assertGreater(metrics["timers_chance"], 0)
        self.assertEqual(metrics["placeholder_events"], 0)
        self.assertGreaterEqual(metrics["cpu_seconds"], 0)  # Windows ticks at 16 ms

    def test_database_operations_can_be_counted(self):
        result = run(SIZE, "events", self.out, days=30, count_statements=True)
        self.assertGreaterEqual(result["statements"]["DELETE"], result["metrics"]["items"])
        self.assertEqual(self.results["events"]["statements"], {})


class InterruptedGenerate(unittest.TestCase):
    def test_half_built_save_is_never_used_as_the_base(self):
        def stop_halfway(*_, **__):
            raise KeyboardInterrupt

        with tempfile.TemporaryDirectory() as directory:
            out = pathlib.Path(directory)
            with mock.patch("origin.bench.__main__.generate", stop_halfway):
                with self.assertRaises(KeyboardInterrupt):
                    run(SIZE, "generate", out)
            self.assertEqual(list(out.glob("base-*.save")), [])


class Workloads(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

    def world(self, name, people=200):
        store = create_save(pathlib.Path(self.directory.name) / name, seed=5, cap=people + 20)
        self.addCleanup(store.close)
        generate(store, living=people)
        return store

    def test_an_event_world_population_has_timers_and_no_reviews(self):
        store = create_save(pathlib.Path(self.directory.name) / "e.save", seed=5, cap=220,
                            scheduling="event")
        self.addCleanup(store.close)
        generate(store, living=200, dead=50)
        self.assertEqual(check_invariants(store), [])
        self.assertEqual(dict(store.conn.execute("SELECT kind, COUNT(*) FROM queue GROUP BY kind")),
                         {"timer": 400})

    def test_fixed_workload_ignores_the_configured_background_interval(self):
        config = load_config()
        self.assertEqual(config.review_interval_seconds["background"], 90 * DAY)
        store = self.world("fixed.save")
        # Monthly: 200 people are reviewed about six times in 180 days, quarterly twice.
        self.assertGreater(WORKLOADS["routine"](store, config, 180)["items"], 900)

    def test_adaptive_workload_is_reproducible(self):
        digests = []
        for name in ("a.save", "b.save"):
            store = self.world(name)
            metrics = WORKLOADS["adaptive"](store, load_config(), 360)
            digests.append(world_digest(store))
        self.assertEqual(digests[0], digests[1])
        for part in (1, 2, 3, 4):
            self.assertEqual(sum(metrics[f"part{part}_{level}"] for level in
                                 ("background", "active", "high_impact")), 200)

    def test_adaptive_reports_the_mix_that_actually_ran(self):
        metrics = WORKLOADS["adaptive"](self.world("mix.save", 2000), load_config(), 365.25)
        # Counted right after seeding: 1% burst on top of 0.1% high-impact in part 2.
        self.assertGreaterEqual(metrics["part2_high_impact"], 10)
        self.assertGreater(metrics["average_high_impact"], 0)
        self.assertAlmostEqual(sum(metrics[f"average_{level}"] for level in
                                   ("background", "active", "high_impact")), 2000)
