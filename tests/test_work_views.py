"""What the player and the developer see of school, work and hiring."""
import json

from origin.engine.clock import DAY, YEAR
from origin.engine.hiring import LEAVING, Hiring
from origin.engine.desk import PlainDesk
from origin.knowledge import developer, player
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.store.work import LOOKING, OUT, PUT, RETIRED
from origin.world.region import create_world
from tests.helpers import StoreCase
from tests.town import CLERK, COOK, NURSE, Town, rules

PRIVATE = ("moved", "why", "applied", "applicant", "offer", "refus", "withdr", "search", "looking",
           "seek", "aspiration", "belief", "means", "exposure", "vacancy_id", "reserved",
           "choosing", "unfilled", "no job", "no new job", "gap", "benchmark")


class WorkViews(StoreCase):
    def town(self, name="t.save", **work):
        town = Town(self.directory / name, rules(seeker_bar=-100, **work))
        self.track(town.store)
        return town

    def view(self, town, day=None):
        conn = player.open_read(town.store.path)
        self.addCleanup(conn.close)
        return player.PlayerView(conn, None if day is None else day * DAY)

    def events(self, town, who, day=None):
        return [(item["kind"], item["detail"], item["reason"])
                for item in self.view(town, day).timeline(who) if item["kind"] != "birth"]

    def test_leaving_reads_the_same_whether_or_not_a_job_follows(self):
        town = self.town(stay_bonus=-1000, seek_at_once={"lost": 0, "left": 0, "education": 0})
        mover, leaver = town.person(), town.person(beliefs=(0, 100) * 5)
        town.post(COOK, holder=mover, workplace=2)
        town.post(COOK, holder=leaver, workplace=2)
        town.post(closes=5 * DAY)
        with town.store.transaction():
            hiring = Hiring(town.store, PlainDesk(town.store, town.config.work))
            hiring.look(hiring.desk.person(mover))
        town.queue(26 * DAY, LEAVING, "job_end", leaver, {"why": "left", "load": "benchmark"})
        town.advance(30)
        left = ("left_job", "Employer 2", "Reason unknown")
        self.assertIn(left, self.events(town, mover))
        self.assertEqual(self.events(town, leaver)[-1], left)
        self.assertEqual(self.events(town, mover)[-2:], [left, (
            "hiring", "Office clerk (initial), Employer 1", None)])
        self.assertEqual(self.view(town).profile(leaver)["job"], "Not known")
        for who in (mover, leaver):
            text = json.dumps([self.view(town).timeline(who), self.view(town).profile(who)])
            for word in PRIVATE:
                self.assertNotIn(word, text.lower())

    def test_a_generated_past_is_shown_from_its_short_rows(self):
        town = self.town()
        who = town.person(age=50, state=RETIRED)
        execute = town.store.conn.execute
        with town.store.transaction():
            for row in ((-44 * YEAR, 0, -32 * YEAR, 1), (-31 * YEAR, NURSE, -28 * YEAR, 0)):
                execute(PUT["education"], (who, *row))
            execute(PUT["job"], (who, -27 * YEAR, 1, None, CLERK, 0, -24 * YEAR, None,
                                 -20 * YEAR, 2))
            execute(PUT["job"], (who, -19 * YEAR, 2, None, COOK, 1, None, -10 * YEAR, -5 * YEAR, 4))
            execute(PUT["retirement"], (who, -5 * YEAR))
            execute(PUT["search"], (who, -20 * YEAR, -19 * YEAR, 1))
        shown = [event[:2] for event in self.events(town, who)]
        self.assertEqual(shown, [
            ("school_start", None), ("school_finish", None), ("training_start", "Nurse"),
            ("training_leave", "Nurse"), ("hiring", "Office clerk (initial), Employer 1"),
            ("grade", "experienced"), ("job_loss", "Employer 1"),
            ("hiring", "Food service worker (experienced), Employer 2"), ("grade", "senior"),
            ("retirement", "Employer 2")])
        keys = [item["key"] for item in self.view(town).timeline(who)]
        self.assertEqual(len(set(keys)), len(keys))
        # On an earlier date the job is running and nothing later shows.
        early = self.view(town, -365 * 22)
        self.assertEqual([e[0] for e in self.events(town, who, -365 * 22)][-1], "grade")
        self.assertEqual(early.profile(who)["job"], "Office clerk (experienced), Employer 1")
        self.assertEqual(self.view(town, -365 * 30).profile(who)["school"], "In training: Nurse")
        self.assertEqual(self.view(town, -365 * 40).profile(who)["school"], "At school")

    def test_notices_say_open_or_closed_and_nothing_of_what_happened(self):
        """EMP-16, EMP-17: one post is filled, one refused by nobody, one had no applicant."""
        town = self.town()
        for _ in range(2):
            town.person(state=LOOKING)
        town.post(closes=5 * DAY)
        town.post(COOK, closes=5 * DAY)
        town.post(NURSE, closes=5 * DAY)
        town.advance(13)
        found = self.view(town).notices()["notices"]
        self.assertEqual({n["status"] for n in found}, {"closed"})
        self.assertEqual({tuple(sorted(n)) for n in found}, {(
            "closes", "grade", "number", "occupation", "opened", "pay", "requirements",
            "settlement", "status", "workplace")})
        for notice in self.view(town, 3).notices()["notices"]:
            self.assertEqual(notice["status"], "open")
        text = json.dumps(found).lower()
        for word in PRIVATE:
            self.assertNotIn(word, text)
        # The same notices with nobody there to apply look exactly alike.
        quiet = self.town("quiet.save")
        for occupation in (CLERK, COOK, NURSE):
            quiet.post(occupation, closes=5 * DAY)
        quiet.advance(13)
        self.assertEqual(self.view(quiet).notices()["notices"], found)

    def test_a_cut_post_closes_its_notice_early(self):
        from origin.engine.hiring import announce_closure
        town = self.town()
        town.post(closes=20 * DAY)
        town.advance(2)
        announce_closure(town.store, town.config, command_key="c", workplace_id=1,
                         closing_at=90 * DAY)
        self.assertEqual(self.view(town).notices()["notices"][0]["status"], "closed")
        self.assertEqual(self.view(town, 1).notices()["notices"][0]["status"], "open")

    def test_the_developer_sees_gaps_and_what_is_not_recorded_about_them(self):
        """HIST-13, Maya: six months without work, two of them looking."""
        town = self.town()
        maya = town.person(state=OUT)
        day = lambda y, m, d: (__import__("datetime").date(y, m, d)  # noqa: E731
                               - __import__("datetime").date(2026, 1, 1)).days * DAY
        with town.store.transaction():
            execute = town.store.conn.execute
            execute(PUT["job"], (maya, day(2020, 1, 1), 1, None, CLERK, 0, None, None,
                                 day(2023, 7, 1), 3))
            execute(PUT["job"], (maya, day(2024, 1, 1), 2, None, CLERK, 0, None, None,
                                 day(2025, 1, 1), 2))
            execute(PUT["search"], (maya, day(2023, 11, 1), day(2024, 1, 1), 1))
        conn = player.open_read(town.store.path)
        self.addCleanup(conn.close)
        work = developer.profile(conn, maya)["work"]
        self.assertEqual(work["gaps"], [
            {"from": "2023-07-01", "to": "2024-01-01", "reason": "not recorded",
             "searches": [{"from": "2023-11-01", "to": "2024-01-01", "result": "hired"}],
             "other_searching": "not recorded"},
            {"from": "2025-01-01", "to": None, "reason": "not recorded beyond the lost job",
             "searches": [], "other_searching": "not recorded"}])
        self.assertEqual(work["standing"], "not working or looking")

    def test_the_developer_sees_applications_as_they_stood_on_a_date(self):
        """HIST-08, after they have been summarized."""
        town = self.town()
        plain = town.person(state=LOOKING)
        town.person(state=LOOKING, skills=[(CLERK, 60, 0, 0)])
        town.post(closes=5 * DAY)
        town.advance(30)
        self.assertEqual(town.rows("SELECT * FROM application"), [])
        conn = player.open_read(town.store.path)
        self.addCleanup(conn.close)
        for day, expected in ((0.5, []), (3, ["sent"]), (13, ["told they were not chosen"]),
                              (27, ["refused"])):
            found = developer.applications_on(conn, plain, int(day * DAY))
            self.assertEqual([row["state"] for row in found], expected, day)

    def test_nothing_private_shows_anywhere_in_a_whole_world_and_looking_changes_nothing(self):
        """ASP-12, HIST-19, EMP-18."""
        from origin.bench import jobs
        from origin.config import default_config
        from origin.engine.scheduler import advance
        create_world(self.directory / "w.save", seed=6)
        store, config = self.track(open_save(self.directory / "w.save")), default_config()
        jobs.schedule_departures(store, config.work, 72)
        store.conn.execute("INSERT INTO command_record VALUES ('run', 'x', ?)",
                           (json.dumps({"from": 0, "target": YEAR // 2}),))
        advance(store, config, YEAR // 2)
        before = world_digest(store)
        conn = player.open_read(store.path)
        self.addCleanup(conn.close)
        people = [row[0] for row in conn.execute("SELECT id FROM npc")]
        for at in (None, -9 * YEAR):
            view = player.PlayerView(conn, at)
            text = json.dumps([view.overview(), view.notices(limit=10_000), view.recent(200),
                               view.last_advance(), view.since_last_advance(people), [
                (view.profile(i), view.timeline(i)) for i in people]]).lower()
            for word in PRIVATE:
                self.assertNotIn(word, text)
            shown = [item for i in people for item in view.timeline(i)]
            self.assertTrue(all(item["date"] <= ("2026-07-03" if at is None else "2017-01-02")
                                for item in shown))
            self.assertGreater(sum(item["kind"] == "left_job" for item in shown), 100)
        self.assertEqual(world_digest(store), before)

    def test_family_shows_the_job_the_relative_has_that_day(self):
        town = self.town()
        parent, child = town.person(age=40), town.person(age=8)
        town.post(COOK, holder=parent)
        with town.store.transaction():
            town.store.conn.execute("INSERT INTO family_edge VALUES (?, ?, 'biological', ?)",
                                    (parent, child, -8 * YEAR))
            town.store.conn.execute(PUT["education"], (child, -2 * YEAR, 0, None, None))
        view = self.view(town)
        self.assertEqual(view.profile(child)["relatives"][0]["job"],
                         "Food service worker (initial), Employer 1")
        self.assertEqual(view.profile(parent)["relatives"][0]["school"], "At school")
        self.assertEqual(self.view(town, -300).profile(child)["relatives"][0]["job"], "Not known")
        self.assertTrue(view.overview()["working_lives"])
