"""The log is folded into the save rarely, so far more committed work waits in it."""
import pathlib
import shutil
import subprocess
import sys

from origin.config import default_config
from origin.engine.commands import Saves
from origin.engine.population import check_invariants
from origin.knowledge.player import open_read
from origin.store.db import SaveError, create_save, open_save, save_copy
from origin.store.digest import world_digest
from tests.helpers import StoreCase

SOURCE = str(pathlib.Path(__file__).resolve().parents[1] / "src")
MEGABYTE = 2**20
# Commits one megabyte at a time with the shipped settings, then dies.
FILL = """
import os, sys
sys.path.insert(0, sys.argv[2])
from origin.store.db import open_save
from origin.store.people import add_region
store = open_save(sys.argv[1])
for number in range(int(sys.argv[3])):
    with store.transaction():
        add_region(store, f"{sys.argv[4]} {number} " + "x" * 2**20)
os._exit(1)
"""
# A real advance killed between two commits, with nothing folded in yet.
DIES = """
import os, sys
sys.path.insert(0, sys.argv[2])
from origin.engine import commands, scheduler
def dies(store, config, target):
    left = [6]
    def stop():
        left[0] -= 1
        if not left[0]:
            os._exit(1)
        return False
    return scheduler.advance(store, config, target, should_stop=stop)
commands.advance = dies
commands.Saves(sys.argv[1]).advance("home", "run", 0, months=24)
"""


class Folding(StoreCase):
    def log(self, path):
        return path.with_name(path.name + "-wal")

    def filled(self, name="a.save", commits=3, word="work", path=None):
        path = path or self.directory / name
        if not path.exists():
            create_save(path, seed=1, cap=10).close()
        subprocess.run([sys.executable, "-c", FILL, str(path), SOURCE, str(commits), word],
                       check=False)
        return path

    def names(self, path):
        store = open_save(path)
        try:
            self.assertEqual(store.conn.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            return [row[0].rsplit(" ", 1)[0] for row in store.conn.execute(
                "SELECT name FROM region ORDER BY id")]
        finally:
            store.close()

    def test_every_session_folds_rarely_and_makes_each_commit_durable(self):
        first = self.new_store()
        self.addCleanup(first.close)
        again = self.track(open_save(first.path))
        for store in (first, again):
            self.assertEqual(store.conn.execute("PRAGMA wal_autocheckpoint").fetchone()[0],
                             default_config().log_fold_pages)
            self.assertEqual(store.conn.execute("PRAGMA synchronous").fetchone()[0], 2)  # FULL

    def test_a_kill_before_the_first_fold_loses_nothing(self):
        path = self.filled(commits=30)
        self.assertGreater(self.log(path).stat().st_size, 30 * MEGABYTE)
        self.assertEqual(self.names(path), [f"work {n}" for n in range(30)])
        self.assertFalse(self.log(path).exists())

    def test_a_kill_after_a_fold_loses_nothing(self):
        path = self.filled(commits=90)
        self.assertGreater(path.stat().st_size, 60 * MEGABYTE)  # it was folded in once
        self.assertGreater(self.log(path).stat().st_size, 0)
        self.assertEqual(self.names(path), [f"work {n}" for n in range(90)])

    def test_a_large_log_never_joins_a_copy_that_went_its_own_way(self):
        path = self.filled(commits=1, word="shared")
        self.names(path)
        copy = self.directory / "b.save"
        shutil.copyfile(path, copy)
        store = open_save(copy)
        with store.transaction():
            store.conn.execute("INSERT INTO region (name) VALUES ('copy x')")
        store.close()
        self.filled(path=path, commits=20, word="original")
        shutil.copyfile(self.log(path), self.log(copy))
        before = copy.read_bytes()
        for opener in (open_save, open_read):
            with self.assertRaisesRegex(SaveError, "log"):
                opener(copy)
        self.assertEqual(copy.read_bytes(), before)
        self.assertEqual(self.names(path)[1:], [f"original {n}" for n in range(20)])

    def test_a_copy_made_while_the_log_is_large_holds_everything(self):
        path = self.filled(commits=20)
        by_hand = self.directory / "hand.save"
        shutil.copyfile(path, by_hand)
        shutil.copyfile(self.log(path), self.log(by_hand))
        store = open_save(path)
        save_copy(store, self.directory / "saved.save")
        store.close()
        for name in ("hand.save", "saved.save"):
            self.assertEqual(self.names(self.directory / name), [f"work {n}" for n in range(20)])

    def test_a_run_killed_with_nothing_folded_in_resumes_to_the_same_world(self):
        saves = Saves(self.directory)
        saves.new_world("home", seed=3)
        saves.copy("home", "control")
        size = saves.path("home").stat().st_size
        subprocess.run([sys.executable, "-c", DIES, str(self.directory), SOURCE], check=False)
        self.assertEqual(saves.path("home").stat().st_size, size)
        self.assertGreater(self.log(saves.path("home")).stat().st_size, 0)
        self.assertTrue(saves.status("home")["unfinished"])
        saves.resume("home", "again", 1)
        saves.advance("control", "c", 0, months=24)
        digests = []
        for name in ("home", "control"):
            store = self.track(open_save(saves.path(name)))
            self.assertEqual(check_invariants(store), [])
            digests.append(world_digest(store))
        self.assertEqual(*digests)
