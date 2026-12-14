# Tasks

## 1. business_days_between

- [ ] 1.1 Add business_days_between to dates.py with unittest tests `grep -q def.business_days_between dates.py` `grep -q def.is_weekend dates.py` `grep -q def.days_until dates.py` `grep -q def.weekday_name dates.py` `grep -q def.humanize_date dates.py` `grep -q BusinessDaysBetweenTests tests/test_dates.py` `grep -q IsWeekendTests tests/test_dates.py` `grep -q DaysUntilTests tests/test_dates.py` `git diff --exit-code -- todo.py README.md docs tests/test_storage.py tests/test_commands.py`
  <!-- sophia: files=dates.py,tests/test_dates.py role=implementer est=30 difficulty=2 -->
  Difficulty: one small new pure function and one new test class in two files, with every edge case decided in the spec.
  In `dates.py`, add `business_days_between(a: datetime.date, b: datetime.date) -> int` after `is_weekend`. Give it a one-line docstring with a plain-text example (no `>>>`) that states a is excluded, b is included, and a reversed range returns the negative of the forward count.
  - Check both arguments first: if `not isinstance(value, datetime.date)`, raise `TypeError("business_days_between() needs a datetime.date, not %s" % type(value).__name__)`, as `is_weekend` does (D3).
  - Then turn any `datetime.datetime` into `value.date()` (D2), with no time-zone conversion.
  - If `b < a`, return `-business_days_between(b, a)` (D1, mirror).
  - Otherwise, walk `n` in `range(1, (b - a).days + 1)` and count the days `a + datetime.timedelta(days=n)` for which `is_weekend(...)` is False (D4). Call the module-level `is_weekend` by name so that a test can patch `dates.is_weekend`. Do not use week arithmetic, `weekday()` directly or `isoweekday`. Return a plain `int`.
  - Standard library only, Python 3.8 compatible, no clock reads. Do not change the other helpers, `_WEEKDAYS` or the module docstring.
  In `tests/test_dates.py`, add `BusinessDaysBetweenTests(unittest.TestCase)` after `IsWeekendTests`. Reuse `D`, and use `unittest.mock` for the patch test. Use March 2024, where the 11th is a Monday and the 16th and 17th are the weekend. Cover:
  - within one week: (11, 15) gives 4, and (11, 12) gives 1;
  - spanning a weekend: (15, 18) gives 1, and (13, 20) gives 5;
  - a == b gives 0 for the 13th and for the 16th;
  - start on a weekend: (16, 18) gives 1, and (16, 22) gives 5. End on a weekend: (15, 17) gives 0, and (14, 16) gives 1;
  - reversed: (18, 15) gives -1, (15, 11) gives -4, (16, 15) gives 0 and (18, 16) gives -1. Also check, with `subTest`, that f(a, b) == -f(b, a) for every pair of days from the 9th to the 24th;
  - a whole leap year: (2024-01-01, 2025-01-01) gives 262;
  - datetimes: (datetime(2024,3,15,23,0), datetime(2024,3,18,0,30)) gives 1, and the mix (D(2024,3,15), datetime(2024,3,18,9,0)) gives 1;
  - non-dates (`None`, a str, an int, `True`, a tuple, `datetime.time(12, 0)`) in either position raise `TypeError`, and the message contains `business_days_between` and the type name;
  - with `dates.is_weekend` patched to always return False, (11, 17) gives 6;
  - the result is an `int` (`assertIs(type(...), int)`), and `__annotations__` is `{"a": datetime.date, "b": datetime.date, "return": int}`.
  Leave the existing test classes and the `if __name__ == "__main__"` block unchanged. Do not touch `todo.py`, `README.md`, `docs/` or the other test files.
  Done when `python3 -m unittest discover tests` passes from the repo root, including the new tests.
  Builds: Weekdays after a and up to b are counted; Equal dates give zero; Reversed ranges give the negative of the forward count; Datetimes count by their date; Non-date arguments raise TypeError
