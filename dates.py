"""Helpers for showing dates in a friendly form."""

import datetime


def humanize_date(d, today):
    """Return "today", "tomorrow", "yesterday" or the ISO YYYY-MM-DD string of d.

    Both arguments are datetime.date values; the clock is never read.
    """
    if d == today:
        return "today"
    if (d - today).days == 1:
        return "tomorrow"
    if (d - today).days == -1:
        return "yesterday"
    return d.isoformat()


_WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def weekday_name(d: datetime.date, short: bool = False) -> str:
    """Return the English weekday name of the datetime.date d ("Mon" if short), whatever the locale.
    >>> weekday_name(datetime.date(2024, 3, 17))
    'Sunday'"""
    if not isinstance(d, datetime.date):
        raise TypeError("weekday_name() needs a datetime.date, not %s" % type(d).__name__)
    name = _WEEKDAYS[d.weekday()]
    return name[:3] if short else name


def days_until(d: datetime.date, today: datetime.date) -> int:
    """Return the number of days from today to d (negative if d is in the past)."""
    if isinstance(d, datetime.datetime):
        d = d.date()
    return (d - today).days


def is_weekend(d: datetime.date) -> bool:
    """Return True if d is a Saturday or a Sunday; a datetime.datetime counts by its date.
    >>> is_weekend(datetime.date(2024, 3, 16))  # a Saturday
    True"""
    if not isinstance(d, datetime.date):
        raise TypeError("is_weekend() needs a datetime.date, not %s" % type(d).__name__)
    return (d.date() if isinstance(d, datetime.datetime) else d).weekday() >= 5
