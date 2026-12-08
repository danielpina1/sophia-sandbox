# Proposal

## Why

Callers of `dates.py` (for example, the todo app's due dates) sometimes need to know whether a date falls on a weekend. Today they must write `d.weekday() >= 5` inline and remember that Monday is `0`. A small, pure helper gives one tested place for that rule and keeps call sites readable.

## What Changes

- Add `is_weekend(d)` to `dates.py`, after `days_until`. `d` is a `datetime.date`. It returns `True` if `d` is a Saturday or a Sunday and `False` for Monday to Friday, computed as `d.weekday() >= 5`. It does not depend on the locale, reads no clock and has no side effects. The function, with its docstring, is under 6 lines.
- Add an `IsWeekendTests` class to `tests/test_dates.py` covering every day of one week, weekends across month and year ends, a leap day, the `datetime.date.min` and `datetime.date.max` ends, and the result being a `bool`.
- `humanize_date`, `weekday_name`, `days_until` and their tests do not change.

## Impact

- Changed files: `dates.py`, `tests/test_dates.py`.
- No change to `todo.py`, `README.md`, the other tests or any spec.
- Standard library only, compatible with Python 3.8 like the rest of the repo. Running `python3 -m unittest discover tests` from the repo root runs the new tests.
