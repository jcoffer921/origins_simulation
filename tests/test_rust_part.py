"""The Rust part against the Python it copies. Skipped, and said so, where it is not built."""
import collections
import dataclasses
import os
import pathlib
import random
import shutil
import subprocess
import sys
import unittest
from unittest import mock

from origin.bench import jobs
from origin.config import default_config
from origin.engine import processes, rng, rust_page, versions
from origin.engine.clock import DAY, YEAR
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.world.region import create_world
from tests.helpers import StoreCase, engine, rust_built

ROOT = pathlib.Path(__file__).resolve().parents[1]
END = round(1.5 * YEAR)
# Dies without any clean-up, in the given write of the given page.
KILLED = """
import os, pathlib, sys
from origin.config import default_config
from origin.engine import rust_page
from origin.engine.scheduler import advance
from origin.store.db import open_save
import dataclasses
path, method, last = sys.argv[1], sys.argv[2], int(sys.argv[3])
real, calls = getattr(rust_page.Helper, method), []
def dying(*arguments):
    calls.append(1)
    if len(calls) == last:
        os._exit(9)
    return real(*arguments)
setattr(rust_page.Helper, method, dying)
advance(open_save(pathlib.Path(path)), dataclasses.replace(default_config(), page_size=400),
        int(sys.argv[4]))
"""


@unittest.skipUnless(rust_built(), "the Rust part is not built")
class RustPart(StoreCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        import tempfile
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.start = pathlib.Path(folder.name) / "start"
        create_world(cls.start, seed=11)
        store, rules = open_save(cls.start), default_config().work
        jobs.schedule_departures(store, rules, 72)
        jobs.schedule_entries(store, rules)
        store.close()
        control = pathlib.Path(folder.name) / "control.save"
        shutil.copyfile(cls.start, control)
        store = open_save(control)
        store.tally = collections.Counter()
        with engine("python"):
            advance(store, default_config(), END)
        cls.expected, cls.tally = world_digest(store), +store.tally
        store.close()

    def world(self, name="world"):
        path = self.directory / f"{name}.save"
        shutil.copyfile(self.start, path)
        return self.track(open_save(path))

    def finish(self, store, version="rust"):
        with engine(version):
            advance(store, default_config(), END)
        self.assertEqual(check_invariants(store), [])
        self.assertEqual(world_digest(store), self.expected)

    def test_one_world_and_one_account_of_it(self):
        store = self.world()
        store.tally = collections.Counter()
        self.finish(store)
        self.assertEqual(+store.tally, self.tally)

    def test_it_really_is_rust_that_runs(self):
        with mock.patch.object(processes, "fire", side_effect=AssertionError("Python ran")):
            self.finish(self.world())
        with mock.patch.object(rust_page, "run", side_effect=AssertionError("Rust ran")):
            self.finish(self.world("other"), "python")

    def test_each_version_continues_the_others_saves(self):
        for first in (0, 1):
            store, turn = self.world(f"turns-{first}"), first
            while store.sim_time < END:
                with engine(("python", "rust")[turn % 2]):
                    advance(store, default_config(), min(END, store.sim_time + 37 * DAY + 11))
                turn += 1
                path = store.path
                store.close()
                store = self.track(open_save(path))
            self.assertGreater(turn, 10)
            self.assertEqual(check_invariants(store), [])
            self.assertEqual(world_digest(store), self.expected, first)

    def test_killed_inside_a_page_and_carried_on_by_either_version(self):
        for number, (method, last) in enumerate((("write_page", 3), ("write_events", 6),
                                                 ("write_table", 40), ("write_page", 9),
                                                 ("cancel", 60), ("post", 5))):
            path = self.directory / f"killed-{number}.save"
            shutil.copyfile(self.start, path)
            done = subprocess.run(
                [sys.executable, "-c", KILLED, str(path), method, str(last), str(END)],
                env=os.environ | {"PYTHONPATH": str(ROOT / "src"), "ORIGIN_ENGINE": "rust"},
                capture_output=True, text=True)
            self.assertEqual(done.returncode, 9, done.stderr)
            store = self.track(open_save(path))
            self.assertLess(store.sim_time, END)
            self.assertEqual(check_invariants(store), [], (method, last))
            self.finish(store, ("rust", "python")[number % 2])

    def fails(self, store, error=BaseException):
        """The advance fails, and the save and its handle are as if that page never began."""
        before, at = world_digest(store), store.sim_time
        with engine("rust"), self.assertRaises(error) as caught:
            advance(store, default_config(), END)
        self.assertFalse(store.conn.in_transaction)
        self.assertEqual((world_digest(store), store.sim_time), (before, at))
        self.assertEqual(check_invariants(store), [])
        self.assertIsNone(store.desk)
        return caught.exception

    def test_an_error_at_any_write_leaves_no_half_saved_page(self):
        for method in ("load", "level", "write_events", "write_table", "write_page"):
            store, real = self.world(method), getattr(rust_page.Helper, method)

            def failing(*arguments, real=real):
                real(*arguments)  # the harm is done, and only then does it fail
                raise OSError("disk full")

            with self.subTest(method), mock.patch.object(rust_page.Helper, method, failing):
                self.fails(store, OSError)
            self.finish(store, "python")

    def test_a_crash_inside_rust_is_an_error_and_leaves_no_half_saved_page(self):
        """People without aptitudes: Rust reads past the end of a list and panics."""
        real = rust_page.Helper.load

        def damaged(helper, wanted):
            return [(*row[:3], [], *row[4:]) for row in real(helper, wanted)]

        store = self.world()
        with engine("rust"):
            advance(store, default_config(), 3 * DAY)
        with mock.patch.object(rust_page.Helper, "load", damaged):
            error = self.fails(store, versions.EngineError)
        self.assertIn("nothing of that page was saved", str(error))
        self.finish(store)

    def test_a_missing_timer_is_an_error_and_not_a_guess(self):
        store = self.world()
        with mock.patch.object(rust_page.Helper, "age_rate",
                               lambda *_: ([1, 1], [None, None], None)):
            self.fails(store, RuntimeError)
        self.finish(store)

    def test_draws_waits_and_rounding_are_pythons(self):
        rust, r = versions.part()[0], random.Random(5)
        for _ in range(20_000):
            key = (r.randrange(2**62), r.randrange(-9, 2**62), r.choice(("work", "é", "want")),
                   r.choice((r.randrange(2**40), f"{r.randrange(999)}:{r.randrange(99)}")))
            self.assertEqual(rng.draw(*key), rust.draw(*key), key)
            key = (r.randrange(5000), r.randrange(10**6), r.choice(processes.KINDS),
                   r.randrange(1, 9000), r.randrange(1, 2**r.randrange(1, 53)))
            self.assertEqual(processes.wait(*key), rust.wait(*key), key)
            key = r.randrange(10**10), r.randrange(1, 10**9), r.randrange(1, 10**9)
            self.assertEqual(processes.rescaled(*key), rust.rescaled(*key), key)
            whole, by = r.randrange(-10**12, 10**12), r.choice((5, 100, 2000, YEAR))
            self.assertEqual(whole // by, rust.floor_div(whole, by))
            value = r.choice((r.randrange(-4000, 4000) / 2, r.uniform(-1e12, 1e12)))
            self.assertEqual(round(value), rust.round(value), value)

    def test_births_deaths_and_commands_inside_a_page(self):
        from tests import m1_scenario
        config = dataclasses.replace(m1_scenario.RULES, timer_event_log=False)
        found = []
        for version in ("python", "rust"):
            with engine(version), mock.patch.object(rust_page, "run", wraps=rust_page.run) as ran:
                store = self.track(m1_scenario.play(self.directory / f"{version}.save", config))
            self.assertEqual(ran.called, version == "rust")
            self.assertEqual(check_invariants(store), [])
            self.assertGreater(store.conn.execute(
                "SELECT COUNT(*) FROM npc WHERE death_time IS NOT NULL").fetchone()[0], 0)
            found.append(world_digest(store))
        self.assertEqual(*found)


class Notes(unittest.TestCase):
    def test_the_lock_file_names_only_approved_direct_additions(self):
        text = (ROOT / "rust" / "Cargo.toml").read_text("utf-8")
        wanted = text.split("[dependencies]")[1].split("[")[0].split("\n")
        self.assertEqual([line for line in wanted if line.strip()],
                         ['pyo3 = "=0.30.1"', 'blake2 = "=0.11.0"'])
        self.assertTrue((ROOT / "rust" / "Cargo.lock").exists())
