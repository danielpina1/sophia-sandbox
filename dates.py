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
    """Return True if d (a datetime.datetime counts by its date) is a Saturday or a Sunday, e.g. is_weekend(datetime.date(2024, 3, 16)) is True."""
    if not isinstance(d, datetime.date):
        raise TypeError("is_weekend() needs a datetime.date, not %s" % type(d).__name__)
    return d.weekday() >= 5


def business_days_between(a: datetime.date, b: datetime.date) -> int:
    """Return the number of weekdays after a and up to b (a excluded, b included), the negative of the forward count if b is before a, e.g. business_days_between(datetime.date(2024, 3, 15), datetime.date(2024, 3, 18)) is 1."""
    for value in (a, b):
        if not isinstance(value, datetime.date):
            raise TypeError("business_days_between() needs a datetime.date, not %s" % type(value).__name__)
    if isinstance(a, datetime.datetime):
        a = a.date()
    if isinstance(b, datetime.datetime):
        b = b.date()
    if b < a:
        return -business_days_between(b, a)
    count = 0
    for n in range(1, (b - a).days + 1):
        if not is_weekend(a + datetime.timedelta(days=n)):
            count += 1
    return count
