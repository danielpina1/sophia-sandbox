# Proposal

## Why

Callers of `dates.py` (for example, the todo app's due dates) need to know how many days remain until a date, or how many days ago it was. Today they must write `(d - today).days` inline. A small, pure helper that takes `today` as an argument (the clock is never read) gives one tested place for that rule and keeps call sites readable.

## What Changes

- Add `days_until(d, today)` to `dates.py`, after `weekday_name`. `today` is a `datetime.date`; `d` is a `datetime.date` or a `datetime.datetime`, in which case its date is used (`d.date()`, time of day ignored). It returns the number of days from `today` to `d` as an `int`: positive if `d` is in the future, `0` if `d` falls on `today`, negative if `d` is in the past. It is computed as `(d - today).days` after that conversion. No clock reads, no side effects. The function, with its docstring, stays under 8 lines.
- Add a `DaysUntilTests` class to `tests/test_dates.py` covering same day, future and past dates, month, year and leap-day boundaries, the full `datetime.date.min` to `datetime.date.max` range, and a `datetime.datetime` passed as `d`.
- `humanize_date`, `weekday_name` and their tests are not changed.

## Impact

- Changed files: `dates.py`, `tests/test_dates.py`.
- No change to `todo.py`, `README.md`, the other tests or any spec.
- Standard library only, compatible with Python 3.8 like the rest of the repo; `python3 -m unittest discover tests` from the repo root runs the new tests.
