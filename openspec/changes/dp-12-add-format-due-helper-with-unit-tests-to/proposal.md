# Proposal

## Why

The todo app has no way to show a date in a friendly form. A small `format_due(date)` helper that prints `today`, `tomorrow`, `yesterday` or the ISO date gives later features (such as due dates on items) one tested place for that wording.

## What Changes

- Add `format_due(date, today=None)` to `todo.py`, in a new `# Due dates` section above `# Command line`, with a short docstring.
  - `date` is a `datetime.date`. `today` defaults to `datetime.date.today()`. The optional `today` argument lets tests pin the current day without mocking.
  - Returns `"today"` when `date == today`, `"tomorrow"` when `date == today + timedelta(days=1)`, `"yesterday"` when `date == today - timedelta(days=1)`, and `date.isoformat()` (for example `2026-12-24`) for every other date, past or future.
  - Use `import datetime` (the module), not `from datetime import date`, so the parameter named `date` does not shadow the class.
  - The function, docstring included, is under 20 lines, uses only the standard library and works on Python 3.8.
- Add `tests/test_format_due.py`, a unittest file that imports `todo` and covers today, tomorrow, yesterday, a later date, the month and year boundary (31 December to 1 January) and the default `today`.
- The command line, the storage format and the existing tests do not change. Items do not get a due date in this change.

## Impact

- Affected files: `todo.py` (new function and the `datetime` import) and the new `tests/test_format_due.py`.
- No change to command behaviour, output or the items file.
- `python -m unittest discover tests` from the repo root runs the new tests with the existing ones.
