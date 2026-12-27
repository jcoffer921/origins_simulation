"""Regression tests for the Stage 0 review findings."""
import dataclasses
import sqlite3
import subprocess
import sys

from origin.config import load_config
from origin.engine import lifecycle
from origin.engine.clock import DAY, YEAR
from origin.engine.commands import Saves
from origin.engine.scheduler import advance
from origin.store.db import SaveError, open_save, save_copy
from origin.store.digest import world_digest
from origin.world.region import create_world
from origin.world.synthetic import generate
from tests.helpers import StoreCase, build_world

CRASH = """
import os, sys
sys.path.insert(0, sys.argv[2])
from origin.store.db import open_save
from origin.store.people import add_region
store = open_save(sys.argv[1])
store.conn.execute("PRAGMA wal_autocheckpoint = 0")
for number in range(2000):
    with store.transaction():
        add_region(store, f"region {number}")
os._exit(1)
"""


class SaveOverSlot(StoreCase):
    def test_slot_left_by_a_crashed_session_is_replaced_cleanly(self):
        source = self.new_store(name="a.save")
        build_world(source, 20)
        slot = self.directory / "b.save"
        self.new_store(name="b.save").close()
        source_path = str(__import__("pathlib").Path(__file__).resolve().parents[1] / "src")
        subprocess.run([sys.executable, "-c", CRASH, str(slot), source_path], check=False)
        self.assertTrue(slot.with_name("b.save-wal").exists())
        save_copy(source, slot)
        copy = self.track(open_save(slot))
        self.assertEqual(copy.conn.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        self.assertEqual(world_digest(copy), world_digest(source))

    def test_slot_in_use_is_refused_and_unchanged(self):
        source = self.new_store(name="a.save")
        build_world(source, 3)
        other = self.new_store(name="b.save")
        before = world_digest(other)
        with self.assertRaises(SaveError):
            save_copy(source, other.path)
        self.assertEqual(world_digest(other), before)
        self.assertEqual(list(self.directory.glob("*.tmp")), [])

    def test_saving_over_itself_is_refused(self):
        store = self.new_store()
        with self.assertRaises(SaveError):
            save_copy(store, store.path)


class SmallWorldSkip(StoreCase):
    def test_small_world_skip_can_be_stopped_after_one_page(self):
        config = dataclasses.replace(load_config(), page_size=50)
        store = self.new_store()
        build_world(store, 20)
        result = advance(store, config, 10 * YEAR, should_stop=lambda: True)
        self.assertTrue(result.stopped)
        self.assertLessEqual(result.processed, 50)
        self.assertLess(result.reached, YEAR)

    def test_stop_at_the_shipped_page_size_does_not_overshoot_by_years(self):
        config = load_config()
        store = self.new_store(cap=3_000)
        generate(store, living=2_000, dead=0,
                 review_interval=config.review_interval_seconds["background"])
        first_due = store.conn.execute("SELECT min(due_time) FROM queue").fetchone()[0]
        result = advance(store, config, store.sim_time + 10 * YEAR, should_stop=lambda: True)
        self.assertTrue(result.stopped)
        self.assertLessEqual(result.reached, first_due + 90 * DAY)

    def test_the_shipped_settings_write_every_three_simulated_months(self):
        path = self.directory / "region.save"
        create_world(path, seed=1)
        store, config = self.track(open_save(path)), load_config()
        reached = []
        for _ in range(4):
            before = store.sim_time
            advance(store, config, 2 * YEAR, should_stop=lambda: True)
            reached.append(store.sim_time - before)
        self.assertLessEqual(max(reached), 91 * DAY)
        self.assertGreater(min(reached), 89 * DAY)

    def test_single_months_end_on_their_own_days_and_give_the_same_world(self):
        saves = Saves(self.directory)
        saves.new_world("whole", seed=1)
        saves.copy("whole", "months")
        saves.advance("whole", "year", 0, months=12)
        dates = [saves.advance("months", f"m{n}", n, months=1)["date"] for n in range(12)]
        self.assertEqual(dates, [f"2026-{month:02}-01" for month in range(2, 13)]
                         + ["2027-01-01"])
        found = [world_digest(self.track(open_save(saves.path(name))))
                 for name in ("whole", "months")]
        self.assertEqual(*found)


class RestorationBoundary(StoreCase):
    def _die(self, cause=None):
        store = self.new_store()
        ids, *_ = build_world(store, 2)
        lifecycle.record_death(store, command_key="die", npc_id=ids[0], reversible=True,
                               cause_event_id=cause)
        return store, ids[0]

    def test_restore_after_advancing_exactly_one_day(self):
        store, npc_id = self._die()
        advance(store, load_config(), DAY)
        result = lifecycle.restore_death(store, command_key="back", npc_id=npc_id)
        self.assertEqual(result.status, "accepted", result.reason)

    def test_place_is_released_just_after_the_window(self):
        store, npc_id = self._die()
        advance(store, load_config(), DAY + 1)
        result = lifecycle.restore_death(store, command_key="back", npc_id=npc_id)
        self.assertEqual(result.status, "rejected")


class FailedTransaction(StoreCase):
    def test_original_error_survives_when_sqlite_already_rolled_back(self):
        store = self.new_store()
        with self.assertRaisesRegex(RuntimeError, "disk is full"):
            with store.transaction():
                store.sim_time = 500
                store.conn.execute("ROLLBACK")
                raise RuntimeError("disk is full")
        self.assertEqual(store.sim_time, 0)

    def test_failed_commit_leaves_the_store_usable(self):
        store = self.new_store()
        with self.assertRaises(sqlite3.IntegrityError):
            with store.transaction():
                store.sim_time = 500
                store.conn.execute("PRAGMA defer_foreign_keys = ON")
                store.conn.execute("INSERT INTO restoration_hold VALUES (999, 999, 0, 1)")
        self.assertEqual(store.sim_time, 0)
        self.assertFalse(store.conn.in_transaction)
        with store.transaction():
            store.sim_time = 5


class TwoHandles(StoreCase):
    def test_second_handle_cannot_move_time_backwards(self):
        first = self.new_store()
        build_world(first, 3)
        second = self.track(open_save(first.path))
        advance(first, load_config(), 10 * DAY)
        with self.assertRaises(ValueError):
            advance(second, load_config(), 5 * DAY)
        self.assertEqual(second.sim_time, 10 * DAY)
