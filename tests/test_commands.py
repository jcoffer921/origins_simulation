from unittest import mock

from origin.engine import commands, processes
from origin.engine.calendar import to_date
from origin.engine.commands import CommandError, Saves
from origin.store.db import open_save
from origin.store.digest import world_digest
from tests.helpers import StoreCase


class Commands(StoreCase):
    def setUp(self):
        super().setUp()
        self.saves = Saves(self.directory)
        self.saves.new_world("home", seed=3)

    def digest(self, name="home"):
        store = open_save(self.saves.path(name))
        try:
            return world_digest(store)
        finally:
            store.close()

    def test_advance_by_calendar_month_and_year(self):
        result = self.saves.advance("home", "op1", 0, months=1)
        self.assertEqual((result["date"], result["revision"]), ("2026-02-01", 1))
        self.assertEqual(self.saves.advance("home", "op2", 1, months=12)["date"], "2027-02-01")

    def test_a_repeated_operation_runs_once(self):
        first = self.saves.advance("home", "op1", 0, months=1)
        self.assertEqual(self.saves.advance("home", "op1", 0, months=1), first)
        self.assertEqual(self.saves.status("home")["date"], "2026-02-01")

    def test_reused_ids_and_stale_revisions_are_refused(self):
        self.saves.advance("home", "op1", 0, months=1)
        with self.assertRaises(CommandError):
            self.saves.advance("home", "op1", 0, months=12)
        with self.assertRaises(CommandError):
            self.saves.advance("home", "op2", 0, months=1)
        self.assertEqual(self.saves.status("home")["date"], "2026-02-01")

    def test_only_whole_positive_months(self):
        for months in (0, -1, 1201):
            with self.assertRaises(CommandError):
                self.saves.advance("home", f"op{months}", 0, months=months)

    def test_an_interrupted_run_resumes_to_the_same_target(self):
        self.saves.copy("home", "control")
        self.saves.advance("control", "c", 0, months=12)
        real, calls = processes.fire, []

        def failing(*arguments):
            calls.append(1)
            if len(calls) == 500:
                raise RuntimeError("power cut")
            real(*arguments)

        with mock.patch.object(processes, "fire", failing), \
                mock.patch.object(commands, "PAGE_SIZE", 100):
            with self.assertRaises(RuntimeError):
                self.saves.advance("home", "op", 0, months=12)
        self.assertNotEqual(self.saves.status("home")["date"], "2027-01-01")
        self.assertEqual(self.saves.advance("home", "op", 0, months=12)["date"], "2027-01-01")
        self.assertEqual(self.digest(), self.digest("control"))

    def test_overwriting_needs_confirmation(self):
        self.saves.copy("home", "other")
        self.saves.advance("home", "op", 0, months=1)
        before = self.digest("other")
        with self.assertRaisesRegex(CommandError, "confirm"):
            self.saves.copy("home", "other")
        self.assertEqual(self.digest("other"), before)
        self.saves.copy("home", "other", overwrite=True)
        self.assertEqual(self.digest("other"), self.digest())

    def test_a_failed_save_keeps_the_old_one(self):
        self.saves.copy("home", "other")
        before = self.digest("other")
        self.saves.advance("home", "op", 0, months=1)
        with mock.patch("os.replace", side_effect=OSError("disk full")):
            with self.assertRaises(CommandError):
                self.saves.copy("home", "other", overwrite=True)
        self.assertEqual(self.digest("other"), before)
        self.assertEqual(list(self.directory.glob("*.tmp")), [])

    def test_new_worlds_never_replace_a_save(self):
        before = self.digest()
        with self.assertRaises(CommandError):
            self.saves.new_world("home", seed=4)
        self.assertEqual(self.digest(), before)

    def test_slot_names_cannot_leave_the_folder(self):
        for name in ("../x", "a/b", "c:\\x", "", "x" * 41, "con."):
            with self.assertRaises(CommandError):
                self.saves.path(name)

    def test_bookmarks_live_outside_the_world_and_follow_copies(self):
        before = self.digest()
        self.saves.set_bookmark("home", 5, True)
        self.assertEqual(self.saves.bookmarks("home"), [5])
        self.assertEqual(self.digest(), before)
        self.saves.copy("home", "other")
        self.assertEqual(self.saves.bookmarks("other"), [5])
        self.saves.path("home").unlink()
        self.saves.new_world("home", seed=99)
        self.assertEqual(self.saves.bookmarks("home"), [])
        self.assertEqual([s["name"] for s in self.saves.list()], ["home", "other"])

    def test_a_new_request_first_finishes_an_interrupted_run(self):
        def failing(*arguments):
            calls.append(1)
            if len(calls) == 500:
                raise RuntimeError("power cut")
            real(*arguments)

        real, calls = processes.fire, []
        with mock.patch.object(processes, "fire", failing), \
                mock.patch.object(commands, "PAGE_SIZE", 100):
            with self.assertRaises(RuntimeError):
                self.saves.advance("home", "lost", 0, months=12)
        self.assertEqual(self.saves.status("home")["unfinished"], "2027-01-01")
        self.assertEqual(self.saves.advance("home", "next", 1, months=1)["date"], "2027-01-01")
        self.assertIsNone(self.saves.status("home")["unfinished"])

    def test_an_unusable_seed_is_refused_cleanly(self):
        for seed in (10**30, -1):
            with self.assertRaises(CommandError):
                self.saves.new_world("big", seed=seed)
        self.assertEqual(list(self.directory.glob("big*")), [])
