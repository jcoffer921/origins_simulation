"""The week arranged by hand in tools/crews_review.py, and what the review says about it (J1)."""
import contextlib
import io
import pathlib
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import crews_review as review  # noqa: E402
from origin.engine import days, shifts  # noqa: E402
from origin.engine.clock import DAY  # noqa: E402
from origin.knowledge import roster  # noqa: E402

MON, TUE, WED, THU, FRI, SAT, SUN = range(review.MONDAY, review.MONDAY + 7)


class Week(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(temp.cleanup)
        cls.folder = pathlib.Path(temp.name)
        cls.made = review.Example(cls.folder)
        cls.places = cls.made.build()
        cls.addClassCleanup(cls.made.conn.close)
        cls.rule = days.Days(cls.made.conn)

    def gaps(self, place, service, day):
        """[(from, to, why)] in hours."""
        found, = [one for one in roster.day(self.rule, self.places[place], day) if one["service"] == service]
        return [(one["from"] / 4, one["to"] / 4, one["reason"]) for one in found["intervals"] if one["missing"]]

    def test_consultations_stop_and_reception_goes_on(self):
        self.assertEqual(self.gaps("Millbrook clinic", "Consultations", TUE), [])
        self.assertEqual(self.gaps("Millbrook clinic", "Consultations", WED), [(12, 17, "the post is empty")])
        self.assertEqual(self.gaps("Millbrook clinic", "Reception", WED), [])

    def test_a_planned_weekend_is_no_shortage(self):
        for one in roster.day(self.rule, self.places["Millbrook clinic"], SAT):
            self.assertEqual((one["required"], one["uncovered"], one["open"]), (0, 0, None))

    def test_the_desk_comes_first_and_a_handover_is_not_one_more(self):
        self.assertEqual(self.gaps("Oakridge station", "Desk", MON), [])
        self.assertEqual(self.gaps("Oakridge station", "Patrol", MON),
                         [(7, 19, "whoever has the shift is not qualified"), (19, 24, "the post is empty")])
        self.assertEqual(self.gaps("Oakridge station", "Patrol", TUE), [(0, 7, "the post is empty")])

    def test_a_job_that_ends_in_the_night_and_one_filled_the_same_day(self):
        self.assertEqual(self.gaps("Oakridge station", "Desk", SAT), [(2, 7, "the post is empty")])
        self.assertEqual(self.gaps("Oakridge station", "Patrol", THU), [(0, 7, "the post is empty")])
        for jobs in self.rule.jobs.values():
            for job in jobs:
                if job.ended is not None and job.ended > 0 and job.place in self.places.values():
                    for day in range(MON, SUN + 1):
                        for stay in self.rule.day(job.npc, day) or ():
                            if stay.doing == days.WORK and stay.place == job.place:
                                self.assertLessEqual(day * DAY + stay.end * DAY // 96, job.ended)

    def test_on_call_is_named_and_ends_with_the_job(self):
        self.assertEqual(self.gaps("Oakridge station", "Fire call-out", THU), [])
        self.assertEqual(self.gaps("Oakridge station", "Fire call-out", FRI),
                         [(12, 24, "nobody holds the post on call this week")])

    def test_a_cleaner_sells_nothing_and_flexible_hours_cover_nothing(self):
        there = self.rule.at_work(self.places["Fairmont shop"], SUN)
        self.assertTrue(any(there.values()))  # the cleaner
        self.assertEqual(self.gaps("Fairmont shop", "Sales", SUN), [(9, 17, "no post has these hours")])
        self.assertEqual(self.gaps("Fairmont shop", "Sales", MON), [])

    def test_nobody_has_two_essential_duties_at_once(self):
        for day in range(MON - 1, SUN + 2):
            found = [one for one in roster.day(self.rule, self.places["Oakridge station"], day) if one["level"] != 3]
            for quarter in range(96):
                there = [who for service in found for one in service["intervals"] if one["from"] <= quarter < one["to"]
                         for those in one["crew"].values() for who in those]
                self.assertEqual(len(there), len(set(there)))

    def test_an_officer_needed_in_millbrook_is_no_help_elsewhere(self):
        conn = self.made.conn
        main, = conn.execute("SELECT w.id FROM workplace w JOIN region r ON r.id = w.region_id WHERE w.sector ="
                             " 'Public safety' AND r.name = 'Millbrook'").fetchone()
        busy = {who for one in roster.day(self.rule, main, MON) if "Police officer" in one["need"]
                for row in one["intervals"] if row["from"] <= 48 < row["to"] for who in row["crew"]["Police officer"]}
        self.assertTrue(busy)
        self.assertFalse(busy & set(roster.backup(self.rule, self.places["Oakridge station"], MON, "Police officer", 48)))

    def test_a_service_is_missing_after_its_workplace_closes_unless_the_town_has_another(self):
        """For a station, a clinic, a shop and a workshop alike."""
        path = self.folder / "closed.save"
        review.discard(path)
        review.create_world(path, seed=5, social=False, config=review.J1)
        store = review.open_save(path)
        review.advance(store, review.default_config(), 60 * DAY)
        store.close()
        with contextlib.closing(sqlite3.connect(path)) as conn:
            def places(town, sector):
                return [row[0] for row in conn.execute(
                    "SELECT w.id FROM workplace w JOIN region r ON r.id = w.region_id WHERE r.name = ?"
                    " AND w.sector = ? ORDER BY w.id", (town, sector))]

            def missing(name):
                row = review.uncovered(conn)[name]
                return row.get(f"why: {review.CLOSED}", 0), row

            for town, sector, name in (("Oakridge", "Public safety", "Oakridge: Police day desk"),
                                       ("Oakridge", "Public safety", "Oakridge: Fire call-out"),
                                       ("Millbrook", "Healthcare", "Millbrook: Reception"),
                                       ("Millbrook", "Business", "Millbrook: Sales"),
                                       ("Oakridge", "Skilled trades", "Oakridge: Emergency repairs")):
                those = places(town, sector)
                self.assertEqual(missing(name)[0], 0, name)
                for number, place in enumerate(those):
                    conn.execute("UPDATE workplace SET closing_at = ? WHERE id = ?", (30 * DAY, place))
                    gone, row = missing(name)
                    if number < len(those) - 1:
                        self.assertEqual(gone, 0, name)  # another one in the town goes on
                self.assertGreater(gone, 0, name)
                self.assertGreaterEqual(row["missing, day"] + row.get("missing, night", 0), gone)
                self.assertGreater(row["needed, day"] + row.get("needed, night", 0), gone)  # before it closed
                conn.rollback()
            # Another workplace in the same town takes it up again.
            old, = places("Oakridge", "Public safety")
            new, = conn.execute("SELECT MAX(id) + 1 FROM workplace").fetchone()
            conn.execute("UPDATE workplace SET closing_at = ? WHERE id = ?", (20 * DAY, old))
            conn.execute("INSERT INTO workplace SELECT ?, region_id, sector, 'Oakridge Station 2', NULL FROM workplace"
                         " WHERE id = ?", (new, old))
            shifts.replace(conn, old, new, 40 * DAY)
            gaps = review.Kept(conn, days.Days(conn)).gaps()
            self.assertEqual([one for one in gaps if one[0] == "Oakridge"], [
                ("Oakridge", kind, 20 * DAY, 40 * DAY) for kind in ("Fire call-out", "Police day desk")])

    def test_the_page(self):
        with contextlib.redirect_stdout(io.StringIO()):
            review.example(self.folder / "page" if (self.folder / "page").mkdir() is None else None)
        page = (self.folder / "page" / "week.html").read_text("utf-8")
        self.assertIn("EXAMPLE, arranged by hand", page)
        self.assertIn("closed as planned", page)


if __name__ == "__main__":
    unittest.main()
