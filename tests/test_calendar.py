import datetime
import unittest

from origin.engine import calendar
from origin.engine.clock import DAY


def at(year, month, day):
    return calendar.to_time(datetime.date(year, month, day))


class Calendar(unittest.TestCase):
    def test_epoch(self):
        self.assertEqual(at(2026, 1, 1), 0)
        self.assertEqual(calendar.to_date(0), datetime.date(2026, 1, 1))
        self.assertEqual(calendar.to_date(-1), datetime.date(2025, 12, 31))

    def test_century_and_millennium_lengths(self):
        self.assertEqual(calendar.add_years(0, 100), 36_524 * DAY)
        self.assertEqual(calendar.add_years(0, 1000), 365_242 * DAY)

    def test_century_leap_exceptions(self):
        for year, last_day in ((2100, 28), (2200, 28), (2300, 28), (2400, 29), (2800, 29),
                               (3000, 28)):
            after = calendar.add_months(at(year, 1, 31), 1)
            self.assertEqual(calendar.to_date(after), datetime.date(year, 2, last_day))

    def test_month_end_keeps_the_anchor(self):
        start = at(2026, 1, 31)
        self.assertEqual(calendar.to_date(calendar.add_months(start, 1)),
                         datetime.date(2026, 2, 28))
        self.assertEqual(calendar.to_date(calendar.add_months(start, 2)),
                         datetime.date(2026, 3, 31))

    def test_leap_day_anniversaries(self):
        born = at(2028, 2, 29)
        self.assertEqual(calendar.to_date(calendar.add_years(born, 1)),
                         datetime.date(2029, 2, 28))
        self.assertEqual(calendar.to_date(calendar.add_years(born, 4)),
                         datetime.date(2032, 2, 29))

    def test_time_of_day_is_kept(self):
        self.assertEqual(calendar.add_months(3600, 1), 31 * DAY + 3600)

    def test_age_counts_completed_birthdays(self):
        born = at(2028, 2, 29)
        self.assertEqual(calendar.age(born, at(2029, 2, 27)), 0)
        self.assertEqual(calendar.age(born, at(2029, 2, 28)), 1)
        self.assertEqual(calendar.age(at(1990, 6, 15), at(2026, 6, 14)), 35)
        self.assertEqual(calendar.age(at(1990, 6, 15), at(2026, 6, 15)), 36)

    def test_stepping_months_from_a_fixed_anchor_equals_years(self):
        anchor = at(2028, 2, 29)
        self.assertEqual(calendar.add_months(anchor, 48), calendar.add_years(anchor, 4))
