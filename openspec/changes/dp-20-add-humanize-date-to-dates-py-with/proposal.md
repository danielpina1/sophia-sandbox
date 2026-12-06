# Proposal

## Why

The project needs a small, reusable way to show a date in friendly form: "today", "tomorrow" or "yesterday" for the nearest dates, and a plain ISO date for every other date. A pure function that receives the current date as an argument is easy to test and has no hidden dependency on the system clock.

## What Changes

- Add a new module `dates.py` at the repo root with a pure function `humanize_date(d, today)`. Both arguments are `datetime.date` values. It returns:
  - `"today"` when `d == today`;
  - `"tomorrow"` when `d == today + timedelta(days=1)`;
  - `"yesterday"` when `d == today - timedelta(days=1)` (asked by the owner at review);
  - the ISO `YYYY-MM-DD` string of `d` (`d.isoformat()`) for every other date, further in the past or future.
- Add `tests/test_dates.py`, a self-contained `unittest` file that covers each case, including month, year and leap-day boundaries.
- `todo.py` is not changed, and the new module is not wired into it.

## Impact

- New files: `dates.py`, `tests/test_dates.py`.
- No change to `todo.py`, `README.md`, the existing tests or any spec.
- Standard library only, compatible with Python 3.8 like the rest of the repo; `python3 -m unittest discover tests` from the repo root picks up the new tests.
