# Proposal

## Why

Callers of `dates.py` need to show the day of the week of a date ("Monday" … "Sunday") in English. `strftime("%A")` and `calendar.day_name` depend on the process locale, so they can give "lundi" or "Montag" on a non-English machine. A small pure function backed by a fixed English list always gives the same answer and is easy to test.

## What Changes

- Add `weekday_name(d)` to `dates.py`. It takes a `datetime.date` and returns its English weekday name, from `"Monday"` to `"Sunday"`, by indexing a fixed tuple of the seven names with `d.weekday()` (Monday is 0). No locale, no clock, no side effects. The function (with its docstring and the names tuple) stays under 10 lines.
- Add a `WeekdayNameTests` class to `tests/test_dates.py` that checks all seven names over one known week, plus a few boundary dates (leap day, year end, `datetime.date.min` and `datetime.date.max`).
- `humanize_date` and its tests are not changed.

## Impact

- Changed files: `dates.py`, `tests/test_dates.py`.
- No change to `todo.py`, `README.md`, the other tests or any spec.
- Standard library only, compatible with Python 3.8 like the rest of the repo; `python3 -m unittest discover tests` from the repo root runs the new tests.
