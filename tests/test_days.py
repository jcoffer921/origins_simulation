"""Where everybody was through a day (origin.engine.days). See docs/superpowers/specs/2026-12-30-daily-places-and-times.md.

In a world made before hours were saved with each post. tests/test_days_saved_hours.py has the others."""
import contextlib
import datetime
import hashlib
import pathlib
import random
import secrets
import shutil
import sqlite3
import tempfile
import unittest

from origin.config import default_config
from origin.engine import calendar, days
from origin.engine.clock import DAY, HOUR
from origin.engine.commands import Saves
from origin.engine.scheduler import advance
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.world.region import BEFORE_HOURS, create_world
from tests.web_case import WebCase

MONTHS = 30
EIGHT_TO_TEN = range(32, 40)


def made(folder, months=MONTHS, name="test", preset=BEFORE_HOURS):
    saves = Saves(pathlib.Path(folder))
    create_world(saves.path(name), seed=5, preset=preset)
    for _ in range(months // 12):
        step(saves, name, 12)
    if months % 12:
        step(saves, name, months % 12)
    return saves.path(name)


def step(saves, name, months):
    saves.advance(name, secrets.token_hex(16), saves.status(name)["revision"], months=months)


class DaysCase(unittest.TestCase):
    preset = BEFORE_HOURS

    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(temp.cleanup)
        cls.folder = pathlib.Path(temp.name)
        cls.save = made(cls.folder, preset=cls.preset)
        cls.conn = sqlite3.connect(cls.save)
        cls.addClassCleanup(cls.conn.close)
        cls.rule = days.Days(cls.conn)
        cls.last = cls.conn.execute("SELECT sim_time / 86400 FROM world").fetchone()[0] - 1

    def copy(self):
        """Another file of the same world, to change by hand."""
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(temp.cleanup)
        path = pathlib.Path(temp.name) / "test.save"
        with contextlib.closing(sqlite3.connect(path)) as to:
            self.conn.backup(to)
        conn = sqlite3.connect(path)
        self.addCleanup(conn.close)
        return conn

    def some_days(self, number=40):
        return random.Random(1).sample(range(self.last + 1), number)


class WholeWorlds(DaysCase):
    def test_a_day_is_whole_and_nobody_is_in_two_places_or_faster_than_the_way(self):
        for day in self.some_days(12):
            for npc_id, stays in self.rule.everybody(day).items():
                self.assertEqual((stays[0].start, stays[-1].end), (0, 96))
                for one in stays:
                    self.assertLess(one.start, one.end)
                for one, two in zip(stays, stays[1:]):
                    self.assertEqual(one.end, two.start)
                    self.assertFalse(one.doing == two.doing == days.WAY)
                    if days.WAY not in (one.doing, two.doing):  # no way between them, so the same place
                        self.assertEqual(self.rule.spot(npc_id, one), self.rule.spot(npc_id, two))
                for one, way, two in zip(stays, stays[1:], stays[2:]):
                    if way.doing == days.WAY:
                        self.assertGreaterEqual(way.end - way.start, self.rule.way(self.rule.spot(npc_id, one), self.rule.spot(npc_id, two)))

    def moments(self):
        """day -> [(encounter, place, everybody in it, what it follows)] in saved order"""
        found = {}
        for number, at, place, follows in self.conn.execute("SELECT id, at, place, follows FROM encounter WHERE place IS NOT NULL ORDER BY at, id"):
            people = [i for i, in self.conn.execute("SELECT npc_id FROM encounter_side WHERE encounter_id = ? ORDER BY role", (number,))]
            found.setdefault(at // DAY, []).append((number, place, people, follows))
        return found

    def test_every_public_moment_has_everybody_there_in_saved_order(self):
        seen = linked = 0
        for day, moments in self.moments().items():
            settled = {one.number: one for one in self.rule.moments(day)}
            self.assertEqual(list(settled), [number for number, *_ in moments])  # the order they were saved in
            ends = {}
            for number, place, people, follows in moments:
                start, end = settled[number].start, settled[number].end
                self.assertEqual(end - start, 2)
                for npc_id in people:
                    there = [one for one in self.rule.day(npc_id, day) if one.start < end and one.end > start]
                    self.assertEqual({self.rule.spot(npc_id, one) for one in there}, {place}, (day, number))
                    self.assertGreaterEqual(start, ends.get(npc_id, 0))  # after their last one
                    linked += npc_id in ends
                    ends[npc_id] = end
                if follows in settled:
                    self.assertGreaterEqual(start, settled[follows].end)
                seen += 1
        self.assertGreater(seen, 700)  # fewer than before friends, who use some of the free moments
        self.assertGreater(linked, 0)

    def test_the_order_of_moments_in_the_save_is_the_order_of_time(self):
        """The rule finds a day by halving, which needs this."""
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM encounter a JOIN encounter b ON b.id = a.id + 1 WHERE b.at < a.at").fetchone()[0], 0)

    def test_whoever_is_asked_about_first(self):
        busiest = max(self.moments().items(), key=lambda pair: len(pair[1]))[0]
        for day in (busiest, *self.some_days(3)):
            whole = self.rule.everybody(day)
            for turn in range(3):
                asked, fresh = list(whole), days.Days(self.conn)
                random.Random(turn).shuffle(asked)
                self.assertEqual({npc_id: fresh.day(npc_id, day) for npc_id in asked}, whole)
        npc_id = self.moments()[busiest][-1][2][0]
        self.assertEqual(days.Days(self.conn).day(npc_id, busiest), self.rule.day(npc_id, busiest))

    def test_everybody_present_agrees_however_it_is_asked(self):
        """The visitors of the library and the staff of a workplace, found quickly, are those of the days themselves."""
        for day in self.some_days(6):
            whole = self.rule.everybody(day)
            self.assertEqual({(npc_id, one.start, one.end) for npc_id, one in self.rule.library(day)},
                             {(npc_id, one.start, one.end) for npc_id, stays in whole.items() for one in stays if one.doing == days.LIBRARY})
            for place in self.rule.workplaces(day):
                self.assertEqual({(npc_id, *stays) for npc_id, stays in self.rule.at_work(place, day).items() if stays},
                                 {(npc_id, *own) for npc_id, stays in whole.items()
                                  if (own := [one for one in stays if one.doing == days.WORK and one.place == place])})

    def test_shops_and_restaurants_have_somebody_at_work_while_open(self):
        opened = 0
        for day in self.some_days(20):
            for place in self.rule.workplaces(day):
                for start, end in self.rule.hours(place, day):
                    opened += 1
                    staff = [one for stays in self.rule.at_work(place, day).values() for one in stays]
                    for quarter in range(start, end):
                        self.assertTrue(any(one.start <= quarter < one.end for one in staff), (day, place, quarter))
        self.assertGreater(opened, 300)

    def test_somebody_keeps_their_hours_when_a_colleague_leaves(self):
        """The same week, week after week, whoever else comes or goes. Two days off in each."""
        weeks = {}
        first = self.last - 400
        for day in range(first, self.last + 1):
            for jobs in self.rule.jobs.values():
                for job in jobs:
                    if job.started <= first * DAY and job.ended is None and days.KIND[job.occupation] in days.SHIFTS:
                        weeks.setdefault(job, {}).setdefault(day % 7, set()).add(self.rule._shift(job, day))  # noqa: SLF001
        self.assertGreater(len(weeks), 150)
        for week in weeks.values():
            self.assertEqual({len(found) for found in week.values()}, {1})
            self.assertEqual(sum(found == {None} for found in week.values()), 2)

    def test_whoever_comes_next_is_there_before_the_others_leave(self):
        """CONFIRMED by Jay, 2026-12-31: a clinic or station is never left alone between two shifts."""
        hours = self.rule.rules["work"]["clock"]["shifts"]
        for one, two in (("D", "E"), ("E", "N")):
            self.assertLess(hours[two][0], hours[one][1])
        self.assertLess(hours["D"][0], hours["N"][1] - 96)
        for kind in ("shop", "kitchen"):
            early, late = self.rule.rules["work"][kind]["shifts"]
            self.assertLess(late[0], early[1])

    def test_four_people_can_keep_evenings_and_nights_all_week(self):
        """Whoever has the fourth post works when the second and the third are off."""
        weeks = self.rule.rules["work"]["clock"]["weeks"]
        for shift in "EN":
            self.assertTrue(all(any(week[day] == shift for week in weeks[:4]) for day in range(7)), shift)
        self.assertTrue(all(any(week[day] == "D" for week in weeks[:5]) for day in range(7)))
        for week in weeks:  # nobody works on the day after a night, unless at night
            self.assertFalse(any(week[day] == "N" and week[(day + 1) % 7] in "DE" for day in range(7)), week)

    def test_customers_only_come_while_it_is_open(self):
        for day in self.some_days(6):
            for stays in self.rule.everybody(day).values():
                for one in stays:
                    if one.doing in (days.SHOP, days.MEAL):
                        self.assertTrue(any(start <= one.start and one.end <= end for start, end in self.rule.hours(one.place, day)))

    def test_who_goes_to_the_library(self):
        towns = dict(self.conn.execute("SELECT n.id, r.name FROM npc n JOIN region r ON r.id = n.region_id"))
        came = 0
        for day in range(self.last - 60, self.last + 1):
            visits = self.rule.library(day)
            if calendar.to_date(day * DAY).weekday() == 6:
                self.assertEqual(visits, [])
            for npc_id, one in visits:
                came += 1
                self.assertEqual(towns[npc_id], "Millbrook")
                self.assertGreaterEqual(self.rule.age(npc_id, day), 18)
                self.assertTrue(36 <= one.start < one.end <= 76)
        self.assertGreater(came, 100)

    def test_pupils_are_at_school_on_school_days_only(self):
        pupil, = self.conn.execute("SELECT npc_id FROM education WHERE occupation = 0 AND ended IS NULL AND started < 0 ORDER BY started DESC LIMIT 1").fetchone()
        at_school = {date: any(one.doing == days.SCHOOL for one in self.rule.day(pupil, calendar.to_time(date) // DAY)) for date in (
            datetime.date(2026, 3, 11), datetime.date(2026, 3, 14), datetime.date(2026, 7, 15), datetime.date(2026, 10, 14))}
        self.assertEqual(list(at_school.values()), [True, False, False, True])


class TheSameAnswer(DaysCase):
    def told(self, conn, those=None):
        rule = days.Days(conn)
        return hashlib.sha256(repr([sorted(rule.everybody(day).items()) for day in those or self.some_days(12)]).encode()).hexdigest()

    def test_however_the_world_was_stepped_and_after_a_copy(self):
        first = self.told(self.conn)
        self.assertEqual(self.told(self.copy()), first)
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            create_world(pathlib.Path(folder) / "test.save", seed=5, preset=self.preset)
            store = open_save(pathlib.Path(folder) / "test.save")
            try:
                now, end = 0, (self.last + 1) * DAY
                while now < end:  # by odd stretches of hours, not by months
                    now = min(end, now + 173 * HOUR)
                    advance(store, default_config(), now)
                self.assertEqual(self.told(store.conn), first)
            finally:
                store.close()

    def test_a_past_day_stays_as_it_was(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            shutil.copyfile(self.save, pathlib.Path(folder) / "test.save")
            saves = Saves(pathlib.Path(folder))
            for _ in range(10):
                step(saves, "test", 12)
            with contextlib.closing(sqlite3.connect(saves.path("test"))) as conn:
                self.assertEqual(self.told(conn), self.told(self.conn))

    def test_sex_and_name_change_nobodys_day(self):
        """The save knows nothing of ancestry or faith beyond the name."""
        conn = self.copy()
        conn.execute("UPDATE npc SET sex = CASE sex WHEN 'm' THEN 'f' ELSE 'm' END")
        conn.execute("UPDATE person_name SET given = 'Someone', family = 'Else'")
        self.assertEqual(self.told(conn), self.told(self.conn))

    def test_neither_feelings_nor_the_player_change_a_day(self):
        conn = self.copy()
        for table in ("feeling", "trait", "psychology", "belief"):
            conn.execute(f"DELETE FROM {table}")
        self.assertEqual(self.told(conn), self.told(self.conn))

    def test_only_reading(self):
        store = open_save(self.save)
        try:
            before = world_digest(store)
            changes = store.conn.total_changes
            days.Days(store.conn).everybody(100)
            self.assertEqual((world_digest(store), store.conn.total_changes), (before, changes))
        finally:
            store.close()

    def test_what_is_not_known(self):
        with self.assertRaises(days.NotRecorded):
            self.rule.day(1, -1)
        with self.assertRaises(days.NotYet):
            self.rule.day(1, self.last + 1)
        with self.assertRaises(days.NotYet):
            self.rule.library(self.last + 1)
        self.assertIsNone(self.rule.day(10**9, 5))

    def test_the_numbers_are_not_saved_with_a_world_while_it_is_a_draft(self):
        self.assertTrue(days.values()["draft"])
        self.assertNotIn("visits_a_year", self.conn.execute("SELECT settings FROM world_policy").fetchone()[0])
        self.assertEqual(self.rule.version, 1)  # of a world that names none

    def test_no_page_of_the_player_reads_it(self):
        source = pathlib.Path(days.__file__).parents[1]
        for file in (*(source / "knowledge").glob("*.py"), *(source / "engine").glob("*.py"), source / "web" / "library.py"):
            if file.name not in ("days.py", "developer.py", "roster.py", "theft.py"):  # tests/test_theft.py looks at theft.py
                self.assertNotRegex(file.read_text("utf-8"), r"engine import .*\bdays\b|engine\.days|\broster\b", file)


class Settled(DaysCase):
    """Days with moments written by hand."""
    DAY = 63  # Thursday, March 5, 2026, a day of school and work

    def world(self, *moments):
        """Each is (hour it was saved at, place, inside, people, which of these it follows)."""
        conn = self.copy()
        conn.executescript("DROP TRIGGER IF EXISTS encounter_no_update; DROP TRIGGER IF EXISTS encounter_no_delete;")
        for trigger, in conn.execute("SELECT name FROM sqlite_master WHERE type = 'trigger' AND tbl_name LIKE 'encounter%'").fetchall():
            conn.execute(f"DROP TRIGGER {trigger}")
        conn.execute("DELETE FROM encounter_side")
        conn.execute("DELETE FROM encounter")
        for number, (hour, place, inside, people, follows) in enumerate(moments, 1):
            conn.execute("INSERT INTO encounter (id, at, act, answer, tie, place, inside, line, follows) VALUES (?, ?, 0, 0, 0, ?, ?, 1, ?)",
                         (number, self.DAY * DAY + int(hour * HOUR), place, inside, follows))
            conn.executemany("INSERT INTO encounter_side VALUES (?, ?, ?, 0, 0, 0, 0, NULL)", [(number, role, who) for role, who in enumerate(people)])
        return days.Days(conn)

    def setUp(self):
        self.shops = [place for place, in self.conn.execute("SELECT w.id FROM workplace w JOIN region r ON r.id = w.region_id"
                                                            " WHERE w.sector = 'Business' AND r.name = 'Millbrook' ORDER BY w.id")]
        free = "SELECT n.id FROM npc n JOIN region r ON r.id = n.region_id WHERE r.name = 'Millbrook' AND n.birth_time < -2300000000 AND n.death_time IS NULL"
        self.old = [i for i, in self.conn.execute(free + " AND NOT EXISTS (SELECT 1 FROM job j WHERE j.npc_id = n.id AND (j.ended IS NULL OR j.ended > 0)) ORDER BY n.id LIMIT 8")]
        self.office = [i for i, in self.conn.execute(
            "SELECT j.npc_id FROM job j JOIN region r JOIN npc n ON n.id = j.npc_id AND n.region_id = r.id WHERE r.name = 'Millbrook' AND j.occupation = 34"
            " AND j.started < 0 AND (j.ended IS NULL OR j.ended > 90 * 86400) ORDER BY j.npc_id LIMIT 4")]

    def test_two_moments_with_different_people(self):
        a, b, c, d = self.old[:4]
        one, two = self.shops[:2]
        for hours in ((3, 4, 5), (23, 23.2, 23.4), (12, 12, 12)):
            moments = [(hours[0], one, 0, (a, b), None), (hours[1], two, 0, (b, c), None), (hours[2], one, 0, (c, d), None)]
            answers = []
            for asked in ((a, b, c, d), (d, c, b, a), (c, a, d, b)):
                rule = self.world(*moments)
                found = {who: rule.day(who, self.DAY) for who in asked}
                answers.append(sorted(found.items()))
            self.assertEqual(answers[0], answers[1])
            self.assertEqual(answers[0], answers[2])
            first, second, third = rule.moments(self.DAY)
            self.assertGreater(second.start, first.end)  # and time for the way
            self.assertGreater(third.start, second.end)
            self.assertFalse(first.out or second.out or third.out)
            for moment, people in ((first, (a, b)), (second, (b, c)), (third, (c, d))):
                for who in people:
                    self.assertTrue(any(s.place == moment.place and s.start <= moment.start and s.end >= moment.end for s in rule.day(who, self.DAY)))

    def test_what_follows_comes_after_even_in_the_same_second(self):
        a, b, c = self.old[:3]
        rule = self.world((10, self.shops[0], 0, (a, b), None), (10, self.shops[0], 0, (c, a, b), 1))
        one, two = rule.moments(self.DAY)
        self.assertGreaterEqual(two.start, one.end)

    def test_moments_of_different_people_do_not_wait_for_each_other(self):
        """CONFIRMED by Jay, 2026-12-31. The first can only be after work, the second is not held back by it."""
        clerk, other, c, d = self.office[0], *self.old[:3]
        rule = self.world((14, self.shops[-1], 0, (clerk, other), None), (14.1, self.shops[1], 0, (c, d), None))
        one, two = rule.moments(self.DAY)
        self.assertGreater(one.start, two.start)
        self.assertEqual((one.number, two.number), (1, 2))
        alone, = self.world((14.1, self.shops[1], 0, (c, d), None)).moments(self.DAY)
        self.assertEqual(two.start, alone.start)

    def test_rather_late_in_the_evening_than_leave_a_post(self):
        """One works early and the other late, so they only meet after 22:00. Never with a child."""
        early, late = [next(job.npc for jobs in self.rule.jobs.values() for job in jobs
                            if self.rule._shift(job, self.DAY) == shift) for shift in ((28, 62), (56, 88))]  # noqa: SLF001
        rule = self.world((12, self.shops[0], 0, (early, late), None))
        moment, = rule.moments(self.DAY)
        self.assertEqual(moment.out, ())
        self.assertGreater(moment.start, 88)
        rule = self.world((12, self.shops[0], 0, (early, late), None))
        rule.age = lambda *_: 17
        moment, = rule.moments(self.DAY)
        self.assertLessEqual(moment.end, 88)

    def test_somebody_at_work_elsewhere_is_met_outside_working_hours(self):
        worker, other = self.office[0], self.old[0]
        rule = self.world((12, self.shops[-1], 0, (worker, other), None))
        moment, = rule.moments(self.DAY)
        self.assertFalse(moment.out)
        work = next(s for s in rule.day(worker, self.DAY) if s.doing == days.WORK)
        self.assertTrue(moment.end < work.start or moment.start > work.end)

    def test_when_no_time_suits_somebody_steps_out(self):
        """More moments than fit before and after work. The moment always wins."""
        worker = self.office[0]
        places = [self.shops[-1], self.shops[-2]]
        rule = self.world(*((8 + n / 10, places[n % 2], 0, (worker, self.old[n % 8]), None) for n in range(12)))
        settled = rule.moments(self.DAY)
        self.assertTrue(any(worker in moment.out for moment in settled))
        stays = rule.day(worker, self.DAY)
        self.assertGreater(sum(s.doing == days.WORK for s in stays), 1)  # work, a way out and back, and work again
        for moment in settled:
            self.assertTrue(any(s.place == moment.place and s.start <= moment.start and s.end >= moment.end for s in stays))

    def test_a_coworker_who_was_off_comes_in(self):
        place, = self.conn.execute("SELECT workplace_id FROM job WHERE npc_id = ? AND started < 0 AND (ended IS NULL OR ended > 90 * 86400)", (self.office[0],)).fetchone()
        saturday = self.DAY
        self.DAY = 65
        self.addCleanup(setattr, self, "DAY", saturday)
        rule = self.world((2, place, 0, (self.office[0], self.old[0]), None))
        moment, = rule.moments(self.DAY)
        self.assertTrue(any(s.doing == days.MOMENT and s.place == place for s in rule.day(self.office[0], self.DAY)))
        self.assertFalse(moment.out)

    def test_inside_only_while_it_is_open(self):
        rule = self.world((0.5, self.shops[0], 1, (self.old[0], self.old[1]), None))
        moment, = rule.moments(self.DAY)
        self.assertTrue(any(start <= moment.start and moment.end <= end for start, end in rule.hours(self.shops[0], self.DAY)))

    def test_rather_step_out_than_be_inside_a_closed_shop(self):
        """An office clerk and a full day at the shop: free time only while it is closed."""
        clerk, other = self.office[0], self.old[0]
        shop = next(place for place in self.shops if self.rule.hours(place, self.DAY))
        rule = self.world((12, shop, 1, (clerk, other), None))
        rule._hours = lambda *_: [(44, 60)]  # noqa: SLF001
        moment, = rule.moments(self.DAY)
        self.assertEqual((moment.closed, moment.out), (False, (clerk,)))


class TheDeveloperPage(WebCase):
    def test_only_a_developer_sees_it(self):
        saves = Saves(self.directory)
        step(saves, "home", 2)
        self.serve()
        self.assertEqual(self.get("/w/home/dev/days")[0], 404)
        self.assertNotIn("dev/days", self.get("/w/home")[1])

    def test_ten_weeks_the_library_and_three_workplaces(self):
        saves = Saves(self.directory)
        step(saves, "home", 2)
        self.serve(developer=True)
        self.assertIn("/w/home/dev/days", self.get("/w/home/dev")[1])
        status, page = self.get("/w/home/dev/days")
        self.assertEqual(status, 200)
        self.assertIn("DEVELOPER VIEW", page)
        self.assertEqual(page.count('class="week"'), 10)
        self.assertEqual(page.count('class="staff"'), 3)
        self.assertIn("A week in the library", page)
        self.assertIn("DRAFT", page)
        self.assertEqual(self.get("/w/home/dev/days")[1], page)
        self.assertNotEqual(self.get("/w/home/dev/days?lot=2")[1], page)
        self.assertEqual(self.get("/w/home/dev/days?week=2026-01-12")[0], 200)
        self.assertEqual(self.get("/w/home/dev/days?week=2025-01-12")[0], 400)

    def test_a_world_that_has_not_had_a_week_yet(self):
        self.serve(developer=True)
        self.assertEqual(self.get("/w/home/dev/days")[0], 400)


if __name__ == "__main__":
    unittest.main()
