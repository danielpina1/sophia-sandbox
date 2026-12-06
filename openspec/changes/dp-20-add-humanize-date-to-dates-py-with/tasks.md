# Tasks

## 1. humanize_date

- [ ] 1.1 Add humanize_date in dates.py with unittest tests `test -f dates.py` `grep -q def.humanize_date dates.py` `test -f tests/test_dates.py` `grep -q unittest tests/test_dates.py` `grep -q humanize_date tests/test_dates.py` `git diff --exit-code -- todo.py`
  <!-- sophia: files=dates.py,tests/test_dates.py role=implementer est=25 -->
  Create `dates.py` at the repo root with a module docstring and one pure function `humanize_date(d, today)`, where both arguments are `datetime.date` values:
  - return `"today"` when `d == today`;
  - return `"tomorrow"` when `d == today + datetime.timedelta(days=1)`;
  - return `"yesterday"` when `d == today - datetime.timedelta(days=1)`;
  - otherwise return `d.isoformat()` (the `YYYY-MM-DD` string).
  The function must not read the clock (no `date.today()` or `datetime.now()`), print anything or have other side effects. Standard library only, compatible with Python 3.8.
  Create `tests/test_dates.py`, a self-contained `unittest` file that does `import dates` (the suite runs from the repo root, like `tests/test_storage.py` with `import todo`). Do not add `tests/__init__.py`. Cover at least:
  - the same date gives `"today"`;
  - the next day gives `"tomorrow"`, also across a month end (2024-01-31 to 2024-02-01), a year end (2024-12-31 to 2025-01-01) and a leap day (2024-02-28 to 2024-02-29);
  - the previous day gives `"yesterday"`, also across a month start, a year start and a leap day;
  - two days ago, two days ahead and a far date give the ISO string, for example `"2024-03-14"`, with zero-padded month and day (2024-01-05 gives `"2024-01-05"`).
  Do not change `todo.py`, `README.md` or the existing tests.
  Done when `python3 -m unittest discover tests` passes from the repo root, including the new tests, and `git diff` shows no change to `todo.py`.
