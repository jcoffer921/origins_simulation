"""Only one process may move a world, from its first commit to its last. Real processes."""
import http.client
import os
import pathlib
import subprocess
import sys
import threading

from origin.engine.commands import CommandError, Saves
from origin.engine.population import check_invariants
from origin.store.db import SaveError, open_save, save_copy
from origin.store.digest import world_digest
from origin.store.people import add_region
from origin.web.server import make_server
from tests.helpers import StoreCase

SOURCE = str(pathlib.Path(__file__).resolve().parents[1] / "src")
# A real advance that waits for a line of input between two commits, when SQLite itself
# holds no lock on the save.
HELD = """
import sys
from origin.engine import commands, scheduler
def held(store, config, target):
    def pause():
        assert not store.conn.in_transaction
        print(store.sim_time, flush=True)
        sys.stdin.readline()
        return False
    return scheduler.advance(store, config, target, should_stop=pause)
commands.advance = held
commands.PAGE_SIZE = 200
saves = commands.Saves(sys.argv[1])
getattr(saves, sys.argv[2])(sys.argv[3], "held-" + sys.argv[2], int(sys.argv[4]),
                            **({"months": int(sys.argv[5])} if len(sys.argv) > 5 else {}))
"""


class Ownership(StoreCase):
    def setUp(self):
        super().setUp()
        self.saves = Saves(self.directory)
        self.saves.new_world("home", seed=3)
        self.env = os.environ | {"PYTHONPATH": SOURCE}

    def start(self, *arguments) -> subprocess.Popen:
        return subprocess.Popen(
            [sys.executable, *arguments], env=self.env, text=True, stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def cli(self, *arguments) -> subprocess.Popen:
        return self.start("-m", "origin", "--saves", str(self.directory), *arguments)

    def held(self, command="advance", name="home", revision=0, months=24) -> subprocess.Popen:
        """A process stopped between two commits of its run."""
        extra = (str(months),) if command == "advance" else ()
        process = self.start("-c", HELD, str(self.directory), command, name, str(revision), *extra)
        self.addCleanup(self.end, process)
        for _ in range(2):  # past the first page, and let it commit a second
            line = process.stdout.readline()
            self.assertTrue(line, "the run ended early")
            process.stdin.write("\n")
            process.stdin.flush()
        process.stdout.readline()
        return process

    def end(self, process):
        process.kill()
        process.communicate()

    def digest(self, name="home"):
        store = open_save(self.saves.path(name))
        try:
            self.assertEqual(check_invariants(store), [])
            return world_digest(store)
        finally:
            store.close()

    def test_other_processes_are_refused_between_commits(self):
        self.held()
        before, status = self.digest(), self.saves.status("home")
        attempts = [self.cli("advance", "home", "--months", "1"), self.cli("resume", "home"),
                    self.cli("cancel", "home")]
        for process in attempts:
            _, errors = process.communicate(timeout=60)
            self.assertEqual(process.returncode, 1, errors)
            self.assertIn("another window or program is advancing this world", errors)
        self.assertEqual(self.digest(), before)
        self.assertEqual(self.saves.status("home"), status)

    def test_a_retry_of_the_running_request_is_refused_too(self):
        self.held()
        with self.assertRaisesRegex(CommandError, "another window or program"):
            self.saves.advance("home", "held-advance", 0, months=24)

    def test_no_other_writer_can_slip_in_between_commits(self):
        self.held()
        store = self.track(open_save(self.saves.path("home")))
        with self.assertRaisesRegex(SaveError, "another window or program"):
            with store.transaction():
                add_region(store, "Intruder")

    def test_a_running_world_is_not_called_interrupted(self):
        process = self.held()
        status = self.saves.status("home")
        self.assertTrue(status["running"])
        self.assertEqual(status["unfinished"]["to"], "2028-01-01")
        output, _ = self.cli("status", "home").communicate(timeout=60)
        self.assertIn("in progress", output)
        self.assertNotIn("interrupted", output)
        self.end(process)
        status = self.saves.status("home")
        self.assertFalse(status["running"])
        output, _ = self.cli("status", "home").communicate(timeout=60)
        self.assertIn("interrupted", output)

    def test_a_dead_run_can_be_resumed_or_cancelled_from_other_processes(self):
        self.saves.copy("home", "control")
        self.saves.advance("control", "c", 0, months=24)
        self.end(self.held())
        reached = self.saves.status("home")["date"]
        self.saves.copy("home", "stopped")
        resumed, cancelled = self.cli("resume", "home"), self.cli("cancel", "stopped")
        for process in (resumed, cancelled):
            _, errors = process.communicate(timeout=60)
            self.assertEqual(process.returncode, 0, errors)
        self.assertEqual(self.digest(), self.digest("control"))
        status = self.saves.status("stopped")
        self.assertEqual((status["unfinished"], status["date"]), (None, reached))

    def test_a_resumed_run_is_owned_and_survives_being_killed_again(self):
        self.saves.copy("home", "control")
        self.saves.advance("control", "c", 0, months=24)
        self.end(self.held())
        second = self.held("resume", revision=1)
        with self.assertRaisesRegex(CommandError, "another window or program"):
            self.saves.cancel_remaining("home", "stop", 2)
        self.end(second)
        self.saves.resume("home", "third", 2)
        self.assertEqual(self.digest(), self.digest("control"))

    def test_commands_started_together_never_share_a_run(self):
        together = [self.cli("advance", "home", "--months", "6") for _ in range(4)]
        done = 0
        for process in together:
            _, errors = process.communicate(timeout=120)
            done += process.returncode == 0
            self.assertIn(process.returncode, (0, 1), errors)
            self.assertNotIn("Traceback", errors)
        self.assertGreaterEqual(done, 1)
        status = self.saves.status("home")
        self.assertEqual((status["revision"], status["unfinished"]), (done, None))
        self.saves.new_world("control", seed=3)
        self.saves.advance("control", "c", 0, months=6 * done)
        self.assertEqual(self.digest(), self.digest("control"))

    def test_a_running_world_can_be_copied_but_not_replaced(self):
        self.held()
        self.saves.copy("home", "snapshot")
        self.assertFalse(self.saves.status("snapshot")["running"])
        before = self.digest()
        with self.assertRaisesRegex(CommandError, "another window or program"):
            self.saves.copy("snapshot", "home", overwrite=True)
        self.assertEqual(self.digest(), before)

    def test_a_replacement_waits_for_nobody_and_blocks_a_new_run(self):
        """While a copy replaces a save, no run may begin in it."""
        source = self.track(open_save(self.saves.path("home")))
        self.saves.copy("home", "other")
        owner = self.track(open_save(self.saves.path("other")))
        with owner.owned():
            with self.assertRaisesRegex(SaveError, "another window or program"):
                save_copy(source, self.saves.path("other"))

    def test_the_page_offers_nothing_while_another_program_runs(self):
        self.held()
        server = make_server(self.directory, port=0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        conn = http.client.HTTPConnection(*server.server_address, timeout=60)
        self.addCleanup(conn.close)
        conn.request("GET", "/w/home")
        page = conn.getresponse().read().decode()
        self.assertIn("in progress", page)
        for offer in ("Resume to", "Cancel the rest", "Advance one month", "interrupted"):
            self.assertNotIn(offer, page)

    def test_a_leftover_lock_file_blocks_nobody(self):
        self.end(self.held())
        self.assertTrue(self.saves.path("home").with_name("home.save.lock").exists())
        self.assertFalse(self.saves.status("home")["running"])
        self.assertEqual([s["name"] for s in self.saves.list()], ["home"])
        self.saves.cancel_remaining("home", "stop", 1)
