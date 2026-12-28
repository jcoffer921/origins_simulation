"""Which version of the engine runs, how it says so, and what makes a computer unfit."""
import io
import math
import types
from unittest import mock

from origin import __main__ as cli
from origin.config import default_config
from origin.engine import processes, rng, versions
from origin.engine.clock import DAY, YEAR
from origin.engine.scheduler import advance
from origin.store.db import RULES_VERSION
from origin.web import pages
from tests.helpers import StoreCase, engine


def built(**change):
    """A Rust part that calculates as Python does."""
    return types.SimpleNamespace(**{"draw": rng.draw, "wait": processes.wait,
                                    "RULES": RULES_VERSION, "SOURCE": versions.source_mark()}
                                 | change)


def one_step_more(*key):
    return math.nextafter(rng.draw(*key), 1.0)


class Versions(StoreCase):
    def setUp(self):
        super().setUp()
        versions.forget()
        self.addCleanup(versions.forget)

    def found(self, module=None, error=None):
        """As if this were what importing the Rust part gave."""
        return mock.patch.object(versions, "_import", side_effect=error, return_value=module)

    def test_this_computer_gives_the_known_draws_and_waits(self):
        versions.check(rng.draw, processes.wait, "Python")

    def test_the_smallest_difference_is_refused(self):
        late = lambda *key: processes.wait(*key) + (key[3] == versions.WAITS[-1][3])  # noqa: E731
        for draw, wait in ((one_step_more, processes.wait), (rng.draw, late)):
            with self.assertRaisesRegex(versions.EngineError, "calculates differently"):
                versions.check(draw, wait, "Python")

    def test_a_logarithm_off_in_its_last_bit_changes_no_real_wait_and_is_accepted(self):
        """Linux (glibc 2.39) rounds some logarithms differently from Windows. No wait at an
        average that a timer uses changes by even one second."""
        real = math.log1p
        for towards in (-math.inf, math.inf):
            with mock.patch.object(math, "log1p", lambda x: math.nextafter(real(x), towards)):
                versions.check(rng.draw, processes.wait, "Python")

    def test_any_real_average_with_different_waits_is_refused(self):
        for average in versions.AVERAGES:
            for change in (lambda due: due + 1, lambda due: due - 1,
                           lambda due: round(due * (1 + 1e-6))):
                def wait(*key):
                    due = processes.wait(*key)
                    return change(due) if key[4] == average else due
                with self.assertRaises(versions.EngineError):
                    versions.check(rng.draw, wait, "Python")

    def test_the_averages_checked_are_those_timers_use(self):
        config = default_config()
        used = {processes.mean(config, kind, 0, age * YEAR + DAY)
                for kind in processes.KINDS for age in range(120)}
        self.assertLessEqual(max(used), max(versions.AVERAGES))
        self.assertGreaterEqual(min(used), min(versions.AVERAGES))
        self.assertLessEqual({key[4] for key in versions.WAITS} | used, set(versions.AVERAGES))

    def test_without_the_part_python_runs_and_says_so(self):
        with engine("auto"), self.found(error=ModuleNotFoundError("no")):
            self.assertEqual(versions.chosen(), "python")
            self.assertRegex(versions.start(), "Python.*slower.*not built")

    def test_a_part_windows_will_not_load_leaves_python(self):
        with engine("auto"), self.found(error=ImportError("blocked by policy")):
            self.assertEqual(versions.chosen(), "python")
            self.assertIn("blocked by policy", versions.start())

    def test_an_old_part_is_never_used(self):
        for old in (built(SOURCE="another"), built(RULES=RULES_VERSION - 1)):
            versions.forget()
            with engine("auto"), self.found(old):
                self.assertEqual(versions.chosen(), "python")
                self.assertRegex(versions.start(), "out of date.*build_rust")

    def test_the_part_runs_when_it_fits(self):
        with self.found(built()):
            with engine("auto"):
                self.assertEqual(versions.chosen(), "rust")
                self.assertIn("Rust", versions.start())
            with engine("python"):
                self.assertEqual(versions.chosen(), "python")
                self.assertRegex(versions.start(), "Python.*ORIGIN_ENGINE")

    def test_a_part_that_calculates_differently_is_refused(self):
        with engine("auto"), self.found(built(draw=one_step_more)):
            with self.assertRaisesRegex(versions.EngineError, "calculates differently.*Rust part"):
                versions.start()

    def test_asking_for_what_is_not_there_is_refused(self):
        with engine("rust"), self.found(error=ModuleNotFoundError("no")):
            with self.assertRaisesRegex(versions.EngineError, "not built"):
                versions.start()
        with engine("fortran"), self.assertRaisesRegex(versions.EngineError, "fortran"):
            versions.start()

    def test_no_world_moves_on_a_computer_that_calculates_differently(self):
        store = self.new_store()
        with mock.patch.object(versions, "python_draw", one_step_more):
            with self.assertRaises(versions.EngineError):
                advance(store, None, 10)
        self.assertEqual(store.sim_time, 0)

    def run_cli(self, *arguments):
        with mock.patch("sys.stdout", new_callable=io.StringIO) as out, \
                mock.patch("sys.stderr", new_callable=io.StringIO) as errors:
            try:
                cli.main(["--saves", str(self.directory), *arguments])
            except SystemExit as stop:
                return stop.code, out.getvalue() + errors.getvalue()
        return 0, out.getvalue()

    def test_the_runner_names_its_version(self):
        with engine("python"):
            code, text = self.run_cli("new", "home")
        self.assertEqual(code, 0)
        self.assertRegex(text, "Engine: Python")

    def test_the_runner_refuses_to_start_on_such_a_computer(self):
        with mock.patch.object(versions, "python_draw", one_step_more):
            code, text = self.run_cli("new", "home")
        self.assertEqual(code, 1)
        self.assertIn("calculates differently", text)
        self.assertEqual(list(self.directory.iterdir()), [])

    def test_every_page_names_the_version(self):
        with engine("python"):
            for page in (pages.title(), pages.menu(None, "t"), pages.worlds([]),
                     pages.message("Title", "Text")):
                self.assertIn("Engine: Python", page)
