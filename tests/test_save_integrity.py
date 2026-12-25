"""M1 corrective pass: leftover logs, bookmarks, save identity, versions and the digest."""
import dataclasses
import json
import pathlib
import shutil
import subprocess
import sys
from unittest import mock

from origin.config import default_config
from origin.engine.clock import DAY
from origin.engine.commands import CommandError, Saves
from origin.engine.scheduler import advance
from origin.knowledge.player import open_read
from origin.store import db
from origin.store.db import SaveError, create_save, open_save, save_copy, upgrade
from origin.store.digest import world_digest
from origin.store.people import add_region
from tests.helpers import StoreCase, build_world

SOURCE = str(pathlib.Path(__file__).resolve().parents[1] / "src")
KILLED = """
import os, sys
sys.path.insert(0, sys.argv[2])
from origin.store.db import open_save
from origin.store.people import add_region
store = open_save(sys.argv[1])
store.conn.execute("PRAGMA wal_autocheckpoint = 0")
for number in range(500):
    with store.transaction():
        add_region(store, f"region {number}")
os._exit(1)
"""


class LeftoverLogs(StoreCase):
    def new_store(self, cap=100, seed=1, name="world.save"):
        store = create_save(self.directory / name, seed=seed, cap=cap)
        store.close()
        return store

    def killed(self, name="a.save"):
        """A save whose last session was killed, leaving committed work in its log."""
        path = self.new_store(name=name, seed=7).path
        subprocess.run([sys.executable, "-c", KILLED, str(path), SOURCE], check=False)
        self.assertGreater(self.log(path).stat().st_size, 0)
        return path

    def log(self, path):
        return path.with_name(path.name + "-wal")

    def regions(self, path):
        store = open_save(path)
        try:
            self.assertEqual(store.conn.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            return store.conn.execute("SELECT COUNT(*) FROM region").fetchone()[0]
        finally:
            store.close()

    def test_a_killed_session_loses_nothing_it_committed(self):
        self.assertEqual(self.regions(self.killed()), 500)

    def test_a_new_world_ignores_and_keeps_the_log_of_a_deleted_one(self):
        path = self.killed()
        kept_main = self.directory / "elsewhere"
        shutil.copyfile(path, kept_main)
        log = self.log(path).read_bytes()
        path.unlink()
        create_save(path, seed=8, cap=10).close()
        self.assertEqual(self.regions(path), 0)
        kept = list(self.directory.glob("a.save-wal.kept-*"))
        self.assertEqual([file.read_bytes() for file in kept], [log])
        # Put back beside its own save, the log still gives everything it held.
        recovered = self.directory / "recovered.save"
        shutil.copyfile(kept_main, recovered)
        shutil.copyfile(kept[0], self.log(recovered))
        self.assertEqual(self.regions(recovered), 500)

    def test_a_generated_world_ignores_and_keeps_an_old_log(self):
        path = self.killed("home.save")
        path.unlink()
        saves = Saves(self.directory)
        saves.new_world("home", seed=3)
        self.assertEqual(saves.status("home")["date"], "2026-01-01")
        self.assertEqual(len(list(self.directory.glob("home.save-wal.kept-*"))), 1)

    def test_a_copy_into_an_empty_slot_keeps_an_old_log(self):
        path = self.killed()
        source = self.new_store(name="b.save").path
        path.unlink()
        store = self.track(open_save(source))
        save_copy(store, path)
        self.assertEqual(self.regions(path), 0)
        self.assertEqual(len(list(self.directory.glob("a.save-wal.kept-*"))), 1)

    def test_an_upgrade_into_an_empty_slot_keeps_an_old_log(self):
        path = self.killed()
        path.unlink()
        old = self.directory / "old.save"
        with mock.patch.object(db, "MIGRATIONS", db.MIGRATIONS[:1]), \
                mock.patch.object(db, "SCHEMA_VERSION", 2):
            create_save(old, seed=1, cap=10).close()
        upgrade(old, path)
        self.assertEqual(self.regions(path), 0)
        self.assertEqual(len(list(self.directory.glob("a.save-wal.kept-*"))), 1)

    def test_two_kept_logs_never_replace_each_other(self):
        for _ in range(2):
            path = self.killed()
            path.unlink()
            create_save(path, seed=8, cap=10).close()
            path.unlink()
        self.assertEqual(len(list(self.directory.glob("a.save-wal.kept-*"))), 2)

    def test_replacing_an_unreadable_save_that_has_a_log_is_refused(self):
        path = self.killed()
        path.write_bytes(b"damaged" * 1000)
        log = self.log(path).read_bytes()
        store = self.track(open_save(self.new_store(name="b.save").path))
        with self.assertRaisesRegex(SaveError, "log"):
            save_copy(store, path)
        self.assertEqual(self.log(path).read_bytes(), log)
        self.assertEqual(path.read_bytes(), b"damaged" * 1000)

    def test_a_save_beside_another_worlds_log_is_refused_unchanged(self):
        path = self.killed()
        other = self.new_store(name="b.save", seed=9).path
        shutil.copyfile(self.log(path), self.log(other))
        before = other.read_bytes(), self.log(other).read_bytes()
        for opener in (open_save, open_read):
            with self.assertRaisesRegex(SaveError, "log"):
                opener(other)
        self.assertEqual((other.read_bytes(), self.log(other).read_bytes()), before)

    def test_a_leftover_temporary_log_does_not_reach_a_copy(self):
        path = self.killed()
        store = self.track(open_save(self.new_store(name="b.save").path))
        shutil.copyfile(self.log(path), self.directory / "c.save.tmp-wal")
        save_copy(store, self.directory / "c.save")
        self.assertEqual(self.regions(self.directory / "c.save"), 0)


class Identity(StoreCase):
    def identity(self, store):
        return store.conn.execute("SELECT save_id FROM save_identity").fetchone()[0]

    def test_every_save_has_its_own_lasting_identity(self):
        first, second = self.new_store(name="a.save"), self.new_store(name="b.save")
        self.assertNotEqual(self.identity(first), self.identity(second))
        self.assertEqual(self.identity(self.track(open_save(first.path))), self.identity(first))
        save_copy(first, self.directory / "c.save")
        copy = self.track(open_save(self.directory / "c.save"))
        self.assertNotEqual(self.identity(copy), self.identity(first))

    def test_identity_is_not_simulation_state(self):
        first, second = self.new_store(name="a.save"), self.new_store(name="b.save")
        self.assertEqual(world_digest(first), world_digest(second))

    def test_an_upgraded_save_gets_an_identity_and_the_old_one_is_untouched(self):
        old = self.directory / "old.save"
        with mock.patch.object(db, "MIGRATIONS", db.MIGRATIONS[:1]), \
                mock.patch.object(db, "SCHEMA_VERSION", 2):
            create_save(old, seed=1, cap=10).close()
        before = old.read_bytes()
        with self.assertRaisesRegex(SaveError, "upgrade"):
            open_save(old)
        Saves(self.directory).upgrade("old", "new")
        self.assertEqual(old.read_bytes(), before)
        self.assertTrue(self.identity(self.track(open_save(self.directory / "new.save"))))


class Bookmarks(StoreCase):
    def setUp(self):
        super().setUp()
        self.saves = Saves(self.directory)
        self.saves.new_world("home", seed=3)
        self.prefs = self.directory / "home.prefs.json"

    def test_nobody_can_bookmark_someone_who_does_not_exist(self):
        for number in (0, -1, 99_999, 2**63, 10**30):
            with self.assertRaises(CommandError):
                self.saves.set_bookmark("home", number, True)
        self.assertEqual(self.saves.bookmarks("home"), [])

    def test_damaged_preferences_are_ignored(self):
        self.saves.set_bookmark("home", 5, True)
        good = json.loads(self.prefs.read_text("utf-8"))
        for marks in ([5, 10**30, "x", None, True, -1, [2]], "no", None, 7):
            self.prefs.write_text(json.dumps(good | {"bookmarks": marks}), "utf-8")
            self.assertEqual(self.saves.bookmarks("home"), [5] if isinstance(marks, list) else [])
        for text in ("[]", "null", "{", "3", "{}"):
            self.prefs.write_text(text, "utf-8")
            self.assertEqual(self.saves.bookmarks("home"), [])

    def test_a_recreated_world_with_the_same_seed_inherits_nothing(self):
        self.saves.set_bookmark("home", 5, True)
        self.saves.path("home").unlink()
        self.saves.new_world("home", seed=3)
        self.assertEqual(self.saves.bookmarks("home"), [])

    def test_bookmarks_saved_by_seed_are_not_trusted(self):
        self.prefs.write_text(json.dumps({"world": 3, "bookmarks": [5]}), "utf-8")
        self.assertEqual(self.saves.bookmarks("home"), [])

    def test_a_copy_starts_with_the_bookmarks_and_then_keeps_its_own(self):
        self.saves.set_bookmark("home", 5, True)
        self.saves.copy("home", "other")
        self.saves.set_bookmark("other", 6, True)
        self.assertEqual(self.saves.bookmarks("home"), [5])
        self.assertEqual(self.saves.bookmarks("other"), [5, 6])


class Versions(StoreCase):
    def test_unsupported_rule_and_calendar_versions_are_refused_with_a_reason(self):
        for number, (column, value, reason) in enumerate((
                ("rules_version", 999, "rules version 999"), ("rules_version", 0, "rules version 0"),
                ("calendar", "'julian-7'", "calendar julian-7"))):
            store = self.new_store(name=f"{number}.save")
            store.conn.execute(f"UPDATE world_policy SET {column} = {value}")
            store.close()
            before = store.path.read_bytes()
            for opener in (open_save, open_read):
                with self.assertRaisesRegex(SaveError, reason):
                    opener(store.path)
            self.assertEqual(store.path.read_bytes(), before)
            self.assertFalse(store.path.with_name(store.path.name + "-wal").exists())

    def test_a_save_without_a_policy_is_refused(self):
        store = self.new_store()
        store.conn.execute("DELETE FROM world_policy")
        store.close()
        with self.assertRaisesRegex(SaveError, "rules"):
            open_save(store.path)

    def test_an_upgrade_does_not_launder_an_unsupported_version(self):
        old = self.directory / "old.save"
        with mock.patch.object(db, "MIGRATIONS", db.MIGRATIONS[:1]), \
                mock.patch.object(db, "SCHEMA_VERSION", 2):
            store = create_save(old, seed=1, cap=10)
            store.conn.execute("UPDATE world_policy SET rules_version = 999")
            store.close()
        with self.assertRaisesRegex(SaveError, "rules version 999"):
            upgrade(old, self.directory / "new.save")
        self.assertEqual(list(self.directory.glob("new.save*")), [])


class Digest(StoreCase):
    def world(self, name, **settings):
        config = dataclasses.replace(default_config(), **settings)
        store = self.track(create_save(self.directory / name, seed=4, cap=50, scheduling="event",
                                       config=config))
        build_world(store, 20)
        advance(store, config, 400 * DAY)
        return world_digest(store)

    def test_paging_caching_and_journaling_are_not_part_of_the_world(self):
        plain = self.world("a.save")
        self.assertEqual(self.world("b.save", page_size=3, page_span_seconds=DAY, cache_mb=8,
                                    journal_enabled=False, journal_retention_seconds=DAY), plain)

    def test_rules_are_part_of_the_world_even_before_they_matter(self):
        stores = [self.track(create_save(
            self.directory / f"{days}.save", seed=4, cap=50, scheduling="event",
            config=dataclasses.replace(default_config(), quiet_decay_seconds=days * DAY)))
            for days in (30, 60)]
        self.assertNotEqual(*map(world_digest, stores))


RUN_ON = """
import os, sys
sys.path.insert(0, sys.argv[2])
from origin.store.db import open_save
from origin.store.people import add_region
store = open_save(sys.argv[1])
if len(sys.argv) > 5:
    store.conn.execute("PRAGMA wal_autocheckpoint = " + sys.argv[5])
for number in range(int(sys.argv[3])):
    with store.transaction():
        add_region(store, f"{sys.argv[4]} {number}")
os._exit(1)
"""


class DivergedCopies(StoreCase):
    """Files copied by hand keep the original's identity, so only their history tells them
    apart. A log may join a save only where that save is a point in the log's own past."""

    def setUp(self):
        super().setUp()
        self.path = self.directory / "a.save"
        create_save(self.path, seed=1, cap=10).close()

    def log(self, path):
        return path.with_name(path.name + "-wal")

    def killed(self, path, commits, name, *checkpoint):
        subprocess.run([sys.executable, "-c", RUN_ON, str(path), SOURCE, str(commits), name,
                        *checkpoint], check=False)
        self.assertGreater(self.log(path).stat().st_size, 0)

    def lived(self, path, name):
        store = open_save(path)
        with store.transaction():
            add_region(store, name)
        store.close()
        self.assertFalse(self.log(path).exists())

    def regions(self, path):
        store = self.track(open_save(path))
        return [row[0] for row in store.conn.execute("SELECT name FROM region ORDER BY id")]

    def assert_refused(self, path):
        before = path.read_bytes(), self.log(path).read_bytes()
        for opener in (open_save, open_read):
            with self.assertRaisesRegex(SaveError, "log"):
                opener(path)
        self.assertEqual((path.read_bytes(), self.log(path).read_bytes()), before)

    def test_a_log_is_refused_beside_a_copy_that_went_its_own_way(self):
        copy = self.directory / "b.save"
        shutil.copyfile(self.path, copy)
        self.lived(copy, "copy")
        self.killed(self.path, 3, "original")
        shutil.copyfile(self.log(self.path), self.log(copy))
        self.assert_refused(copy)
        self.assertEqual(self.regions(self.path), [f"original {n}" for n in range(3)])

    def test_an_old_log_is_refused_beside_the_same_save_grown_older(self):
        self.killed(self.path, 3, "first")
        old = self.log(self.path).read_bytes()
        self.lived(self.path, "later")
        self.log(self.path).write_bytes(old)
        self.assert_refused(self.path)

    def test_a_log_is_refused_beside_a_copy_from_before_it_began(self):
        """The copy is a true ancestor, but changes between it and the log are missing."""
        copy = self.directory / "b.save"
        shutil.copyfile(self.path, copy)
        self.lived(self.path, "between")
        self.killed(self.path, 3, "after")
        shutil.copyfile(self.log(self.path), self.log(copy))
        self.assert_refused(copy)

    def test_a_copy_of_both_files_opens(self):
        copy = self.directory / "b.save"
        self.killed(self.path, 3, "original")
        shutil.copyfile(self.path, copy)
        shutil.copyfile(self.log(self.path), self.log(copy))
        self.assertEqual(self.regions(copy), [f"original {n}" for n in range(3)])

    def test_a_killed_run_is_recovered_however_its_log_was_folded_in(self):
        for number, pages in enumerate(("0", "1", "3", "7", "20")):
            path = self.directory / f"k{number}.save"
            create_save(path, seed=1, cap=10).close()
            self.killed(path, 40, "work", pages)
            self.assertEqual(self.regions(path), [f"work {n}" for n in range(40)], pages)

    def test_every_commit_leaves_a_mark_of_its_own_and_names_the_one_before(self):
        store = self.track(open_save(self.path))
        marks = []
        for number in range(3):
            with store.transaction():
                add_region(store, str(number))
            marks.append(store.conn.execute(
                "SELECT previous, mark FROM save_identity").fetchone())
        self.assertEqual([marks[1][0], marks[2][0]], [marks[0][1], marks[1][1]])
        self.assertEqual(len({mark for _, mark in marks}), 3)

    def test_a_save_can_be_looked_at_all_through_a_run(self):
        """Checking the log while someone else writes must never raise a false alarm."""
        process = subprocess.Popen([sys.executable, "-c", RUN_ON, str(self.path), SOURCE,
                                    "1500", "work", "4"])
        looks = 0
        while process.poll() is None:
            db.check_current(self.path)
            looks += 1
        self.assertGreater(looks, 3)
        self.assertEqual(len(self.regions(self.path)), 1500)


class M1Worlds(StoreCase):
    def test_an_m1_world_is_refused_with_an_explanation_and_left_alone(self):
        path = self.directory / "old.save"
        with mock.patch.object(db, "MIGRATIONS", db.MIGRATIONS[:2]), \
                mock.patch.object(db, "SCHEMA_VERSION", 3), \
                mock.patch.object(db, "RULES_VERSION", 1):
            create_save(path, seed=1, cap=10, scheduling="event").close()
        before = path.read_bytes()
        for action in (lambda: open_save(path), lambda: open_read(path),
                       lambda: upgrade(path, self.directory / "new.save")):
            with self.assertRaisesRegex(SaveError, "M1.*not changed"):
                action()
        with self.assertRaisesRegex(CommandError, "M1"):
            Saves(self.directory).upgrade("old", "new")
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual([file.name for file in self.directory.iterdir()], ["old.save"])

    def test_a_quarterly_save_with_the_first_rules_can_still_be_upgraded(self):
        path = self.directory / "old.save"
        with mock.patch.object(db, "MIGRATIONS", db.MIGRATIONS[:2]), \
                mock.patch.object(db, "SCHEMA_VERSION", 3), \
                mock.patch.object(db, "RULES_VERSION", 1):
            create_save(path, seed=1, cap=10).close()
        upgrade(path, self.directory / "new.save")
        self.track(open_save(self.directory / "new.save"))
