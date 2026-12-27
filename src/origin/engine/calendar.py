"""Gregorian UTC dates over the engine's whole seconds. Epoch: 2026-01-01T00:00:00Z."""
import calendar as _months
import datetime
import functools

from origin.engine.clock import DAY

EPOCH = datetime.date(2026, 1, 1)


_FIRST = EPOCH.toordinal()


def to_date(time: int) -> datetime.date:
    return datetime.date.fromordinal(_FIRST + time // DAY)


def to_time(date: datetime.date) -> int:
    return (date.toordinal() - _FIRST) * DAY


def _weekday(year: int, month: int, day: int, step: int) -> int:
    date = datetime.date(year, month, day)
    while date.weekday() > 4:
        date += datetime.timedelta(days=step)
    return (date - EPOCH).days


@functools.cache
def first_day(year: int) -> int:
    """The shared first day of the school year that begins in `year`, as a day number."""
    return _weekday(year, 9, 1, 1)


@functools.cache
def last_day(year: int) -> int:
    """The shared last day of the school year that ends in `year`."""
    return _weekday(year, 6, 30, -1)


def school_begins(born: datetime.date) -> int:
    """The year someone starts school: when they are 6 by the end of August."""
    return born.year + (6 if (born.month, born.day) <= (8, 31) else 7)


def add_months(anchor: int, months: int) -> int:
    """The same day and time of day `months` later. A missing day uses the month's last.
    Always count from the original anchor, so that day is not lost on the way."""
    date = to_date(anchor)
    year, month = divmod(date.year * 12 + date.month - 1 + months, 12)
    day = min(date.day, _months.monthrange(year, month + 1)[1])
    return to_time(datetime.date(year, month + 1, day)) + anchor % DAY


def add_years(anchor: int, years: int) -> int:
    """`add_months` for whole years. Only 29 February can be missing from another year."""
    date = to_date(anchor)
    if date.day == 29 and date.month == 2:
        return add_months(anchor, 12 * years)
    return to_time(date.replace(year=date.year + years)) + anchor % DAY


def age(born: int, at: int) -> int:
    """Completed birthdays."""
    birth, today = to_date(born), to_date(at)
    years = today.year - birth.year
    if (birth.month, birth.day) == (2, 29):
        return years if to_date(add_years(born, years)) <= today else years - 1
    return years if (birth.month, birth.day) <= (today.month, today.day) else years - 1
