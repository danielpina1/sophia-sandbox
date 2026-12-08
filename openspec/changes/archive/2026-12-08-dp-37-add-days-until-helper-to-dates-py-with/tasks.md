# Tasks

## 1. days_until

- [ ] 1.1 Add days_until to dates.py with unittest tests `grep -q def.days_until dates.py` `grep -q def.humanize_date dates.py` `grep -q def.weekday_name dates.py` `grep -q DaysUntilTests tests/test_dates.py` `grep -q datetime.datetime dates.py` `grep -q datetime.datetime tests/test_dates.py` `grep -q HumanizeDateTests tests/test_dates.py` `grep -q WeekdayNameTests tests/test_dates.py` `git diff --exit-code -- todo.py README.md tests/test_storage.py tests/test_commands.py`
  <!-- sophia: files=dates.py,tests/test_dates.py role=implementer est=20 -->
  In `dates.py`, add one pure function `days_until(d, today)` after `weekday_name`. `today` is a `datetime.date`; `d` is a `datetime.date` or a `datetime.datetime`. Return the number of days from `today` to `d`, positive in the future, `0` on the same day, negative in the past.
  - If `d` is a `datetime.datetime`, use `d.date()` (its time of day is ignored); `datetime - date` raises a `TypeError`, so convert first. Check `isinstance(d, datetime.datetime)`, since `datetime.datetime` is a subclass of `datetime.date`. Then return `(d - today).days`.
  - Keep the whole function (the `def`, a short docstring, the conversion and the `return`) under 8 lines. Type hints are welcome, matching `weekday_name`.
  - No clock reads (`today` is always passed in), no printing, standard library only, Python 3.8 compatible.
  - Do not change `humanize_date`, `weekday_name`, `_WEEKDAYS` or the module docstring.
  In `tests/test_dates.py`, add a `DaysUntilTests(unittest.TestCase)` class after `WeekdayNameTests`, reusing the existing `D` helper. Cover at least:
  - same day gives `0`;
  - tomorrow gives `1`, yesterday gives `-1`;
  - a farther future date and a farther past date (e.g. 2024-03-25 from 2024-03-15 is `10`, 2024-03-05 is `-10`);
  - month end, year end and leap year: 2024-03-01 from 2024-02-28 is `2`, 2025-01-01 from 2024-12-31 is `1`, 2025-01-01 from 2024-01-01 is `366`;
  - the result is an `int`;
  - the range ends: `datetime.date.max` from `datetime.date.min` is `3652058`, and the reverse is `-3652058`;
  - a `datetime.datetime` for `d` uses its date: `datetime.datetime(2024, 3, 16, 23, 59)` from 2024-03-15 is `1`, `datetime.datetime(2024, 3, 15, 0, 1)` from 2024-03-15 is `0`, and `datetime.datetime(2024, 3, 14, 12, 0)` from 2024-03-15 is `-1`, each an `int`.
  Leave the existing test classes and the `if __name__ == "__main__"` block unchanged. Do not touch `todo.py`, `README.md` or the other test files.
  Done when `python3 -m unittest discover tests` passes from the repo root, including the new tests.
