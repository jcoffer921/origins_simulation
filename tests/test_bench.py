import dataclasses
import getpass
import json
import pathlib
import platform
import tempfile
import unittest
from unittest import mock

from origin.bench import activity
from origin.bench.__main__ import run
from origin.bench.report import judge, render
from origin.bench.workloads import WORKLOADS
from origin.config import load_config
from origin.engine.clock import DAY, YEAR
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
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
                                             "storage", "queries", "journal", "skip", "events",
                                             "varied"})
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
                          f"base-{SIZE}-events.save", f"base-{SIZE}-varied.save"])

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

    def test_timer_workloads_report_how_activity_is_spread(self):
        for name in ("events", "varied"):
            metrics = self.results[name]["metrics"]
            for kind in ("initiative", "chance"):
                low, middle, high = (metrics[f"{kind}_per_person_{part}"]
                                     for part in ("min", "median", "max"))
                self.assertLessEqual(low, middle)
                self.assertLess(middle, high)
                self.assertGreater(metrics[f"{kind}_nobody_yet"], 0)
        self.assertNotEqual(self.results["events"]["metrics"]["timers_initiative"],
                            self.results["varied"]["metrics"]["timers_initiative"])

    def test_waits_are_measured_from_the_log_including_unfinished_ones(self):
        found = activity.waits([(1, 10), (1, 50), (2, 90)], people={1: 0, 2: 0, 3: 0}, end=100)
        self.assertEqual(sorted(found), [(1, 10), (1, 40), (1, 50), (2, 10), (2, 90), (3, 100)])

    def test_database_operations_can_be_counted(self):
        result = run(SIZE, "events", self.out, days=30, count_statements=True)
        self.assertGreater(result["statements"]["UPDATE"], 0)
        self.assertEqual(self.results["events"]["statements"], {})


class Judgement(unittest.TestCase):
    """The owner's rule of 2026-12-25: seconds count only on a machine as fast as M1's."""

    def test_a_slow_or_fast_reference_decides_nothing(self):
        for reference in ([14.6, 15.1, 14.7], [10.9, 11.0, 11.05], [13.54, 13.54, 13.54]):
            found = judge(reference, [4.0, 4.1, 4.2])
            self.assertEqual((found["counts"], found["target_met"]), (False, None))

    def test_a_matching_reference_lets_the_median_decide(self):
        self.assertEqual(judge([12.0, 99.0, 13.5], [5.9, 9.0, 6.0])["target_met"], True)
        self.assertEqual(judge([11.1, 11.1, 11.1], [5.9, 6.1, 6.1])["target_met"], False)
        self.assertEqual(judge([12.3], [6.0])["six_second_target"], 6.0)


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
                            scheduling="event",
                            config=dataclasses.replace(load_config(), age_rates=(), work={}))
        self.addCleanup(store.close)
        generate(store, living=200, dead=50)
        self.assertEqual(check_invariants(store), [])
        self.assertEqual(dict(store.conn.execute("SELECT kind, COUNT(*) FROM queue GROUP BY kind")),
                         {})
        self.assertEqual(store.conn.execute("SELECT COUNT(*) FROM process").fetchone()[0], 400)

    def test_fixed_workload_ignores_the_configured_background_interval(self):
        config = load_config()
        self.assertEqual(config.review_interval_seconds["background"], 90 * DAY)
        store = self.world("fixed.save")
        # Monthly: 200 people are reviewed about six times in 180 days, quarterly twice.
        self.assertGreater(WORKLOADS["routine"](store, config, 180)["items"], 900)

    def test_the_report_by_age_accounts_for_every_firing_and_every_living_person(self):
        config = dataclasses.replace(activity.varied(load_config()), timer_event_log=True)
        store = create_save(pathlib.Path(self.directory.name) / "e.save", seed=5, cap=220,
                            scheduling="event", config=config)
        self.addCleanup(store.close)
        generate(store, living=200, dead=50)
        advance(store, config, 3 * YEAR)
        found = activity.by_age(store, 0)
        for kind, bands in found.items():
            fired = store.conn.execute(
                "SELECT SUM(occurrence - 1) FROM process WHERE kind = ?", (kind,)).fetchone()[0]
            self.assertEqual(sum(row["firings"] for row in bands.values()), fired)
            self.assertEqual(list(bands), [f"from age {row[0]}" for row in activity.VARIED_RATES])
            self.assertTrue(all(0 < row["longest_wait_years"] <= 3 for row in bands.values()))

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
