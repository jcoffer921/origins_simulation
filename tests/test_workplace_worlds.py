"""Whole worlds in which workplaces change much more than usual (step A, part 2)."""
import dataclasses
import json
import pathlib
import shutil
import tempfile
from unittest import mock

from origin.config import default_config
from origin.engine import desk, rust_page
from origin.engine.clock import DAY, YEAR
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.knowledge import developer, player
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.world.region import create_world
from tests.helpers import StoreCase, engine, rust_built


class Worlds(StoreCase):
    BUSY = {"demand": default_config().work["demand"] | {"drift": 0.3, "closing": 0.3}}

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.start = pathlib.Path(folder.name) / "start"
        create_world(cls.start, seed=3, config=dataclasses.replace(
            default_config(), work=default_config().work | cls.BUSY))

    def played(self, years, step=None, version="python", **change):
        path = self.directory / f"{len(list(self.directory.iterdir()))}.save"
        shutil.copyfile(self.start, path)
        store = self.track(open_save(path))
        with engine(version):
            while store.sim_time < years * YEAR:
                advance(store, dataclasses.replace(default_config(), **change),
                        min(years * YEAR, store.sim_time + (step or years * YEAR)))
        self.assertEqual(check_invariants(store), [])
        return store

    def test_simple_fast_stepped_and_rust_are_one_world(self):
        whole = self.played(2)
        kinds = dict(whole.conn.execute("SELECT kind, COUNT(*) FROM event WHERE sim_time > 0"
                                        " GROUP BY kind").fetchall())
        for kind in ("closure", "workplace_opened", "post_cut", "job_loss", "hiring", "grade",
                     "promotion_declined", "school_leave", "high_school_start"):
            self.assertGreater(kinds.get(kind, 0), 0, kind)
        expected = world_digest(whole)
        self.assertEqual(world_digest(self.played(2, hiring_reference=True)), expected)
        self.assertEqual(world_digest(self.played(2, step=23 * DAY + 7, page_size=300)), expected)
        if rust_built():
            self.assertEqual(world_digest(self.played(2, version="rust")), expected)
            self.assertEqual(world_digest(self.played(2, step=41 * DAY, version="rust",
                                                      page_size=300)), expected)

    def test_the_job_market_is_read_once_whatever_happens(self):
        versions = ["python"] + (["rust"] if rust_built() else [])
        for version in versions:
            with mock.patch.object(desk.Desk, "_open", autospec=True,
                                   side_effect=desk.Desk._open) as slow, \
                    mock.patch.object(rust_page, "_world", side_effect=rust_page._world) as fast:
                store = self.played(1, version=version)
            self.assertEqual((slow.call_count, fast.call_count),
                             (1, 0) if version == "python" else (0, 1))
            for kind in ("closure", "post_cut", "job_loss", "left_job", "retirement",
                         "training_start", "school_finish"):
                self.assertIsNotNone(store.conn.execute(
                    "SELECT 1 FROM event WHERE kind = ? AND sim_time > 0", (kind,)).fetchone(), kind)

    def test_every_job_lost_points_to_the_one_cut_or_closure_that_ended_it(self):
        store = self.played(2)
        self.assertEqual(store.conn.execute(
            "SELECT 1 FROM event e LEFT JOIN event c ON c.id = e.cause_event_id"
            " WHERE e.kind = 'job_loss' AND (c.kind IS NULL OR c.kind NOT IN"
            " ('post_cut', 'closure') OR c.sim_time > e.sim_time - 60 * 86400)").fetchall(), [])

    def test_only_closures_and_openings_of_workplaces_are_public(self):
        store = self.played(2)
        conn = player.open_read(store.path)
        self.addCleanup(conn.close)
        view = player.PlayerView(conn)
        people = [row[0] for row in conn.execute("SELECT id FROM npc")]
        lines = {i: view.timeline(i) for i in people}
        text = json.dumps([view.recent(500), view.overview(), view.notices(limit=9999), lines])
        for word in ("post_cut", "given up", "drift", "share", "level", "notice of"):
            self.assertNotIn(word, text)
        lost = [(i, item) for i, line in lines.items() for item in line
                if item["kind"] == "job_loss" and item["date"] >= "2026-01-02"]
        keys = {(i, item["key"]) for i, line in lines.items() for item in line
                if item["kind"] == "closure"}
        linked = [row for row in lost if row[1]["cause"]]
        self.assertTrue(linked and len(linked) < len(lost))
        for who, item in lost:
            if item["cause"]:
                self.assertIn((who, item["cause"]), keys)
            else:
                self.assertEqual(item["reason"], "Reason unknown")
        # The developer sees why.
        who = next(i for i, item in lost if not item["cause"])
        jobs = developer.work(conn, who)["jobs"]
        self.assertIn("post cut", [job.get("cause") for job in jobs])
