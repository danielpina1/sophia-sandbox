"""Helpers for showing dates in a friendly form."""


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


def weekday_name(d):
    """Return the English weekday name of the datetime.date d, whatever the locale."""
    return _WEEKDAYS[d.weekday()]
