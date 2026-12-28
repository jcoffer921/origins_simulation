"""Generated working lives: what no life may contain, and a shared school calendar."""
import datetime
import unittest

from origin.config import default_config
from origin.engine import calendar
from origin.engine.clock import DAY
from origin.engine.occupations import OCCUPATIONS, study
from origin.world import lives

RATES = default_config().work
PLACES = lives.Places({1: [(1, 1.0)]}, {(1, o.id): [10 * o.id + n for n in range(4)]
                                        for o in OCCUPATIONS.values()})


def some(count=3000, seed=5):
    # Ages 0 to 90, evenly.
    return [lives.live(seed, n, -(n * 90 * 365 // count) - 1, 1, PLACES, RATES)
            for n in range(count)]


def on(day):
    return calendar.to_date(day * DAY)


class Calendar(unittest.TestCase):
    def test_school_years_open_in_september_and_close_in_june_on_weekdays(self):
        for year in range(1940, 2030):
            first, last = on(lives.first_day(year)), on(lives.last_day(year))
            self.assertEqual((first.year, first.month, last.month), (year, 9, 6))
            self.assertLessEqual(first.day, 3)
            self.assertGreaterEqual(last.day, 28)
            self.assertLess(max(first.weekday(), last.weekday()), 5)


class Lives(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lives = some()

    def test_everyone_starts_and_finishes_school_on_the_shared_dates(self):
        for life in self.lives:
            if life.school_start is None:
                continue
            start = on(life.school_start)
            self.assertEqual(life.school_start, lives.first_day(start.year))
            self.assertIn(calendar.age(life.born * DAY, life.school_start * DAY), (6, 7))
            if life.school_end is not None:
                end = on(life.school_end)
                self.assertEqual(life.school_end, lives.last_day(end.year))
                self.assertIn(calendar.age(life.born * DAY, life.school_end * DAY), (15, 16, 17, 18, 19))

    def test_about_one_in_ten_left_school_before_twelve_years(self):
        years = [on(life.school_end).year - on(life.school_start).year
                 for life in self.lives if life.school_end is not None]
        self.assertEqual(set(years), {10, 11, 12})
        self.assertAlmostEqual(sum(y < 12 for y in years) / len(years), 0.10, delta=0.02)

    def test_training_starts_with_a_school_year_and_may_start_a_year_late(self):
        waits = set()
        for life in self.lives:
            if life.training:
                _, start, end, completed = life.training
                self.assertEqual(start, lives.first_day(on(start).year))
                self.assertGreater(start, life.school_end)
                waits.add(on(start).year - on(life.school_end).year)
                if completed:
                    self.assertEqual(end, lives.last_day(on(end).year))
        self.assertEqual(waits, {0, 1})

    def test_nobody_goes_to_college_without_graduating_from_high_school(self):
        went = [(life.graduated, study(life.training[0]).split(":")[0])
                for life in self.lives if life.training]
        self.assertEqual({where for graduated, where in went if not graduated},
                         {"trade school", "a training program"})
        self.assertIn((True, "college"), went)

    def test_a_region_with_college_only_leaves_a_dropout_without_training(self):
        places = lives.Places({1: [(1, 1.0)]}, {(1, o): [o] for o in (2, 31)})
        found = [lives.live(5, n, -40 * 365, 1, places, RATES) for n in range(300)]
        self.assertTrue(any(not life.graduated for life in found))
        self.assertFalse([life for life in found if life.training and not life.graduated])

    def test_no_life_is_impossible(self):
        self.assertEqual([p for life in self.lives for p in lives.problems(life)], [])

    def test_the_same_seed_gives_the_same_lives(self):
        self.assertEqual(some(200), some(200))
        self.assertNotEqual(some(200), some(200, seed=6))

    def test_nothing_is_dated_after_the_start(self):
        for life in self.lives:
            for job in life.jobs:
                self.assertLess(job.start, 0)
                self.assertTrue(job.end is None or job.end < 0)
            for start, end, _ in life.searches:
                self.assertTrue(start < 0 and (end is None or end < 0))

    def test_there_are_quiet_careers_and_people_who_never_worked(self):
        adults = [a for a in self.lives if a.born < -40 * 365]
        self.assertTrue(any(len(a.jobs) == 1 and a.jobs[0].end is None for a in adults))
        self.assertTrue(any(not a.jobs for a in adults))
        self.assertTrue(any(len(a.jobs) >= 5 for a in adults))

    def test_higher_grades_are_reached_only_with_the_years_they_need(self):
        for life in self.lives:
            for at, job in enumerate(life.jobs):
                before = sum(j.end - j.start for j in life.jobs[:at] if j.occupation == job.occupation)
                for grade, day in job.grades():
                    self.assertGreaterEqual(before + day - job.start + 1,
                                            (0, 2, 6)[grade] * 365)

    def test_a_job_is_only_at_a_workplace_that_has_that_work(self):
        for life in self.lives:
            for job in life.jobs:
                self.assertIn(job.workplace, PLACES.by_trade[1, job.occupation])


class Problems(unittest.TestCase):
    def life(self, *jobs, training=None, born=-50 * 365, graduated=True):
        life = lives.Life(born, -44 * 365, -34 * 365, graduated, training)
        life.jobs = list(jobs)
        return life

    def trade(self, name):
        return next(o.id for o in OCCUPATIONS.values() if o.name == name)

    def test_work_before_its_qualification_or_earliest_year_is_found(self):
        nurse, clerk = self.trade("Nurse"), self.trade("Office clerk")
        early = lives.Job(1, nurse, -9000, -8000, "left", 0)
        trained = (nurse, -8500, -8400, True)
        self.assertTrue(lives.problems(self.life(early, training=trained)))
        left = (nurse, -12000, -11000, False)
        self.assertTrue(lives.problems(self.life(early, training=left)))
        self.assertTrue(lives.problems(self.life(
            lives.Job(1, self.trade("Paramedic"), (datetime.date(1965, 1, 1)
                      - datetime.date(2026, 1, 1)).days, -8000, "left", 0),
            training=(self.trade("Paramedic"), -30000, -29000, True), born=-32000)))
        self.assertEqual(lives.problems(self.life(training=(nurse, -8500, -8400, True),
                                                  graduated=False)),
                         ["college without graduating from high school"])
        one = lives.Job(1, clerk, -9000, -8000, "left", 0)
        two = lives.Job(2, clerk, -8500, None, "", 0)
        self.assertTrue(lives.problems(self.life(one, two)))
        self.assertEqual(lives.problems(self.life(one)), [])
