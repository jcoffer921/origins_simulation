"""What the player and the developer see of school, work and hiring."""
import collections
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

    def moved(self, *, to=1, name="t.save", occupation=CLERK, people=1):
        """Someone who left Employer 1 for a senior post at employer `to`, after day 18."""
        town = self.town(name, stay_bonus=-1000)
        for days, work in enumerate([occupation, CLERK - 1, CLERK - 2][:people], 5):
            # One after another, each the only one with the years that their post asks for.
            who = town.person(skills=[(work, 0, 9 * YEAR, 1)])
            town.post(CLERK, holder=who)
            town.post(work, grade=2, workplace=to, closes=days * DAY)
            with town.store.transaction():
                hiring = Hiring(town.store, PlainDesk(town.store, town.config.work))
                hiring.look(hiring.desk.person(who))
        town.advance(18)
        with town.store.transaction():
            town.store.conn.execute("INSERT INTO command_record VALUES ('run', 'x', ?)",
                                    (json.dumps({"from": 18 * DAY, "target": 30 * DAY}),))
        town.advance(12)
        return town, who

    def test_another_post_at_the_same_workplace_that_day_is_one_public_change(self):
        town, who = self.moved()
        self.assertEqual(town.rows("SELECT kind FROM event WHERE kind IN ('left_job', 'hiring')"),
                         [("left_job",), ("hiring",)])  # both stay in the record
        one = ("new_post", "a senior post at Employer 1", None)
        self.assertEqual(self.events(town, who)[1:], [one])
        view = self.view(town)
        for shown in (view.since_last_advance([who])[who], view.recent()):
            self.assertEqual([(i["kind"], i["detail"], i["reason"]) for i in shown], [one])
        self.assertEqual([event[0] for event in self.events(town, who, 18)], ["hiring"])

    def test_the_newest_events_are_as_many_as_asked_for_when_two_of_them_are_one(self):
        town, _ = self.moved(people=3)
        for limit in (1, 2, 3):
            found = self.view(town).recent(limit)
            self.assertEqual([item["kind"] for item in found], ["new_post"] * limit)
            self.assertEqual(len({item["date"] for item in found}), limit)

    def test_a_post_at_another_workplace_is_still_a_job_left_and_a_job_begun(self):
        town, who = self.moved(to=2)
        self.assertEqual(self.events(town, who)[1:], [
            ("left_job", "Employer 1", "Reason unknown"),
            ("hiring", "Office clerk (senior), Employer 2", None)])

    def test_a_move_within_a_workplace_names_the_work_only_if_it_changed(self):
        town, who = self.moved(occupation=COOK)
        self.assertEqual(self.events(town, who)[1:], [
            ("new_post", "a senior post as food service worker at Employer 1", None)])

    def lived(self, *jobs, rules_version=None):
        """Someone out of work with these past jobs: (start, workplace, work, grade, end, why,
        when they became experienced), in years."""
        self.number = getattr(self, "number", 0) + 1
        town = self.town(f"{self.number}.save")
        who = town.person(age=50, state=OUT)
        with town.store.transaction():
            for start, place, work, grade, end, why, *risen in jobs:
                town.store.conn.execute(PUT["job"], (
                    who, start * YEAR, place, None, work, grade,
                    risen[0] * YEAR if risen else None, None, end * YEAR, why))
            if rules_version:
                town.store.conn.execute("UPDATE world_policy SET rules_version = ?",
                                        (rules_version,))
        return [event[:2] for event in self.events(town, who)]

    def test_a_direct_move_to_a_lower_grade_is_a_step_down(self):
        self.assertEqual(self.lived((-20, 1, CLERK, 2, -18, 1), (-18, 1, CLERK, 1, -16, 3))[1:], [
            ("step_down", "an experienced post at Employer 1"), ("left_job", "Employer 1")])
        # Elsewhere, the job that was left stays: only the words of the hiring change.
        self.assertEqual(self.lived((-20, 1, CLERK, 2, -18, 1), (-18, 2, CLERK, 0, -16, 3))[1:], [
            ("left_job", "Employer 1"), ("step_down", "an initial post at Employer 2"),
            ("left_job", "Employer 2")])
        # From the grade they had reached, not the one they were hired at.
        self.assertIn(("step_down", "an initial post at Employer 1"), self.lived(
            (-20, 1, CLERK, 0, -15, 1, -17), (-15, 1, CLERK, 0, -14, 3)))

    def test_nothing_else_is_a_step_down(self):
        def kinds(*jobs, **more):
            return [kind for kind, _ in self.lived(*jobs, **more)]

        def two(why=1, start=-18, place=1, work=CLERK, grade=1, **more):
            return kinds((-20, 1, CLERK, 2, -18, why), (start, place, work, grade, -16, 3), **more)

        self.assertIn("step_down", two())
        for case in ({"why": 2}, {"why": 4}, {"start": -17}, {"work": COOK}, {"grade": 2},
                     {"work": COOK, "place": 2}, {"grade": 2, "place": 2}):
            self.assertNotIn("step_down", two(**case), case)
        # A world from before the rule keeps its words.
        self.assertEqual(two(rules_version=9), ["hiring", "new_post", "left_job"])
        self.assertEqual(two(place=2, rules_version=9),
                         ["hiring", "left_job", "hiring", "left_job"])

    def test_the_generated_past_joins_the_same_two_dates_and_no_others(self):
        town = self.town()
        who = town.person(age=50, state=OUT)
        jobs = ((-20, 1, CLERK, 0, -18, 1), (-18, 1, CLERK, 1, -16, 3),  # moved, then left
                (-16, 1, CLERK, 0, -14, 2), (-14, 1, CLERK, 0, -12, 4),  # lost, then retired
                (-12, 1, CLERK, 0, -10, 3))
        with town.store.transaction():
            for start, place, work, grade, end, why in jobs:
                town.store.conn.execute(PUT["job"], (
                    who, start * YEAR, place, None, work, grade, None, None, end * YEAR, why))
            town.store.conn.execute(PUT["job"], (  # back at the same place, but a day later
                who, -10 * YEAR + DAY, 1, None, CLERK, 0, None, None, -9 * YEAR, 3))
        kinds = [event[0] for event in self.events(town, who)]
        self.assertEqual(kinds, ["hiring", "new_post", "step_down", "job_loss", "hiring",
                                 "hiring", "retirement", "left_job", "hiring", "left_job"])
        self.assertIn(("new_post", "an experienced post at Employer 1", None),
                      self.events(town, who))
        # Before the day of the move, nothing says that one is coming.
        early = self.view(town, -18 * 365.25 - 1)
        self.assertEqual([i["kind"] for i in early.timeline(who) if i["kind"] != "birth"],
                         ["hiring"])

    def test_a_move_within_a_workplace_does_not_tell_whether_it_was_arranged_first(self):
        shown = []
        for why in (1, 3):
            town = self.town(f"why{why}.save")
            who = town.person(age=50, state=OUT)
            with town.store.transaction():
                for start, end, how in ((-20, -18, why), (-18, -16, 3)):
                    town.store.conn.execute(PUT["job"], (
                        who, start * YEAR, 1, None, CLERK, 0, None, None, end * YEAR, how))
            shown.append(self.view(town).timeline(who))
        self.assertEqual(*shown)

    def test_a_generated_past_is_shown_from_its_short_rows(self):
        town = self.town()
        who = town.person(age=50, state=RETIRED)
        execute = town.store.conn.execute
        with town.store.transaction():
            for row in ((-44 * YEAR, 0, -32 * YEAR, 0), (-31 * YEAR, NURSE, -28 * YEAR, 0)):
                execute(PUT["education"], (who, *row))
            execute(PUT["job"], (who, -27 * YEAR, 1, None, CLERK, 0, -24 * YEAR, None,
                                 -20 * YEAR, 2))
            execute(PUT["job"], (who, -19 * YEAR, 2, None, COOK, 1, None, -10 * YEAR, -5 * YEAR, 4))
            execute(PUT["retirement"], (who, -5 * YEAR))
            execute(PUT["search"], (who, -20 * YEAR, -19 * YEAR, 1))
        shown = [event[:2] for event in self.events(town, who)]
        self.assertEqual(shown, [
            ("school_start", None), ("high_school_start", None), ("school_leave", None),
            ("training_start", "college: nursing"), ("training_leave", "college: nursing"), ("hiring", "Office clerk (initial), Employer 1"),
            ("grade", "Office clerk (experienced), Employer 1"), ("job_loss", "Employer 1"),
            ("hiring", "Food service worker (experienced), Employer 2"),
            ("grade", "Food service worker (senior), Employer 2"),
            ("retirement", "Employer 2")])
        keys = [item["key"] for item in self.view(town).timeline(who)]
        self.assertEqual(len(set(keys)), len(keys))
        # On an earlier date the job is running and nothing later shows.
        early = self.view(town, -365 * 22)
        self.assertEqual([e[0] for e in self.events(town, who, -365 * 22)][-1], "grade")
        self.assertEqual(early.profile(who)["job"], "Office clerk (experienced), Employer 1")
        self.assertEqual(self.view(town, -365 * 30).profile(who)["school"], "In college: nursing")
        self.assertEqual(self.view(town, -365 * 42).profile(who)["school"], "At school")
        self.assertEqual(self.view(town, -365 * 34).profile(who)["school"], "In high school")
        self.assertEqual(self.view(town, -365 * 63 // 2).profile(who)["school"],
                         "Dropped out of high school")
        self.assertEqual(self.view(town).profile(who)["school"],
                         "Dropped out of college: nursing")

    def test_each_kind_of_further_study_is_named_with_its_field(self):
        from origin.engine.occupations import OCCUPATIONS, TRAINED, study
        named = collections.defaultdict(set)
        for number in TRAINED:
            path, field = study(number).split(": ")
            self.assertTrue(field)
            named[path].add(OCCUPATIONS[number].name)
        self.assertEqual(named["college"], {
            "Physician", "Nurse", "Pharmacist", "Teacher", "School administrator", "Librarian",
            "Civil servant", "Attorney", "Accountant", "Project manager", "Social worker",
            "Software engineer"})
        self.assertEqual(named["trade school"], {
            "Electrician", "Plumber", "Carpenter", "Mechanic", "Chef", "Baker"})
        self.assertEqual(set(named), {"college", "trade school", "a training program"})
        for done, words in ((1, "Finished trade school: plumbing"), (None, "In trade school: plumbing"),
                            (0, "Dropped out of trade school: plumbing")):
            town = self.town(f"{done}.save")
            who = town.person(age=30)
            with town.store.transaction():
                for row in ((-24 * YEAR, 0, -12 * YEAR, 1),
                            (-11 * YEAR, 16, None if done is None else -8 * YEAR, done)):
                    town.store.conn.execute(PUT["education"], (who, *row))
            self.assertEqual(self.view(town).profile(who)["school"], words)
            self.assertEqual(self.view(town, -365 * 23 // 2).profile(who)["school"],
                             "Graduated high school")

    def test_notices_say_only_their_deadline_and_nothing_of_what_happened(self):
        """EMP-16, EMP-17: one post is filled, one refused by nobody, one had no applicant."""
        town = self.town()
        for _ in range(2):
            town.person(state=LOOKING)
        town.post(closes=5 * DAY)
        town.post(COOK, closes=5 * DAY)
        town.post(NURSE, closes=5 * DAY)
        town.advance(13)
        found = self.view(town).notices()["notices"]
        self.assertEqual({n["past"] for n in found}, {True})
        self.assertEqual({tuple(sorted(n)) for n in found}, {(
            "apply_by", "grade", "note", "number", "occupation", "opened", "past", "pay",
            "requirements", "settlement", "workplace")})
        self.assertEqual({n["note"] for n in found}, {None})
        for day, past in ((3, False), (4, False), (5, True)):  # the deadline is on day 5
            for notice in self.view(town, day).notices()["notices"]:
                self.assertEqual((notice["apply_by"], notice["past"]), ("2026-01-06", past))
        text = json.dumps(found).lower()
        for word in PRIVATE:
            self.assertNotIn(word, text)
        # The same notices with nobody there to apply look exactly alike.
        quiet = self.town("quiet.save")
        for occupation in (CLERK, COOK, NURSE):
            quiet.post(occupation, closes=5 * DAY)
        quiet.advance(13)
        self.assertEqual(self.view(quiet).notices()["notices"], found)

    def test_a_cut_is_private_so_its_notice_stays_until_its_deadline(self):
        shown = []
        for cut in (True, False):
            town = self.town(f"cut{cut}.save")
            post = town.post(closes=20 * DAY)
            town.advance(2)
            if cut:
                with town.store.transaction():
                    hiring = Hiring(town.store, PlainDesk(town.store, town.config.work))
                    hiring.cut(post, 1, hiring._event("post_cut", None, {"workplace": 1}))
                self.assertIsNotNone(town.one("SELECT cut_at FROM post")[0])
            shown.append([self.view(town).notices()])
            town.advance(19)
            shown[-1].append(self.view(town).notices())
        self.assertEqual(*shown)
        self.assertEqual([part["notices"][0]["past"] for part in shown[0]], [False, True])

    def test_only_an_announced_closure_explains_a_notice(self):
        town = self.town()
        town.post(closes=20 * DAY)
        town.advance(2)
        town.announce_closure(1)
        notice, = self.view(town).notices()["notices"]
        self.assertEqual((notice["note"], notice["past"]), ("This workplace is closing", False))
        self.assertIsNone(self.view(town, 1).notices()["notices"][0]["note"])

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
        jobs.schedule_losses(store, 40)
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
