# Tasks

## 1. is_weekend

- [ ] 1.1 Add is_weekend to dates.py with unittest tests `grep -q def.is_weekend dates.py` `grep -q def.humanize_date dates.py` `grep -q def.weekday_name dates.py` `grep -q def.days_until dates.py` `grep -q IsWeekendTests tests/test_dates.py` `grep -q HumanizeDateTests tests/test_dates.py` `grep -q WeekdayNameTests tests/test_dates.py` `grep -q DaysUntilTests tests/test_dates.py` `git diff --exit-code -- todo.py README.md tests/test_storage.py tests/test_commands.py`
  <!-- sophia: files=dates.py,tests/test_dates.py role=implementer est=15 -->
  In `dates.py`, add one pure function `is_weekend(d)` after `days_until`. `d` is a `datetime.date`. Return `True` if `d` is a Saturday or a Sunday, otherwise `False`.
  - Use `d.weekday() >= 5` (Monday is `0`, Saturday `5`, Sunday `6`). Do not use `strftime` or `isoweekday`, because locale and numbering vary between them. Return a real `bool`.
  - Keep the whole function (the `def`, a one-line docstring and the `return`) under 6 lines. Add type hints in the style of `weekday_name`: `d: datetime.date` and `-> bool`.
  - No clock reads, no printing, standard library only, Python 3.8 compatible.
  - Do not change `humanize_date`, `weekday_name`, `days_until`, `_WEEKDAYS` or the module docstring.
  In `tests/test_dates.py`, add an `IsWeekendTests(unittest.TestCase)` class after `DaysUntilTests` and reuse the existing `D` helper. Cover at least these cases:
  - every day of one week, using `subTest`: 2024-03-11 to 2024-03-15 (Monday to Friday) give `False`, and 2024-03-16 and 2024-03-17 (Saturday, Sunday) give `True`;
  - month and year ends: 2024-08-31 (Saturday) and 2023-12-31 (Sunday) give `True`, 2024-12-31 (Tuesday) gives `False`;
  - leap day: 2024-02-29 (Thursday) gives `False`, and 2020-02-29 (Saturday) gives `True`;
  - range ends: `datetime.date.min` (Monday) and `datetime.date.max` (Friday) give `False`;
  - the result is a `bool`: use `assertIs(..., True)` and `assertIs(..., False)`, not only `assertTrue`.
  Leave the existing test classes and the `if __name__ == "__main__"` block unchanged. Do not touch `todo.py`, `README.md` or the other test files.
  Done when `python3 -m unittest discover tests` passes from the repo root, including the new tests.
