# Tasks

## 1. weekday_name

- [ ] 1.1 Add weekday_name to dates.py with unittest tests `grep -q def.weekday_name dates.py` `grep -q def.humanize_date dates.py` `grep -q WeekdayNameTests tests/test_dates.py` `grep -q HumanizeDateTests tests/test_dates.py` `git diff --exit-code -- todo.py README.md tests/test_storage.py tests/test_commands.py`
  <!-- sophia: files=dates.py,tests/test_dates.py role=implementer est=20 -->
  In `dates.py`, add one pure function `weekday_name(d)` after `humanize_date`. `d` is a `datetime.date`; return its English weekday name: `"Monday"`, `"Tuesday"`, `"Wednesday"`, `"Thursday"`, `"Friday"`, `"Saturday"` or `"Sunday"`.
  - Index a fixed tuple of the seven English names with `d.weekday()` (Monday is 0). Do not use `strftime("%A")` or `calendar.day_name`: both follow the process locale.
  - Keep it under 10 lines in total (the names tuple, the `def`, a one-line docstring and the `return`). No clock reads, no printing, standard library only, Python 3.8 compatible.
  - Do not change `humanize_date` or the module docstring beyond what is needed.
  In `tests/test_dates.py`, add a `WeekdayNameTests(unittest.TestCase)` class next to `HumanizeDateTests`, reusing the existing `D` helper. Cover at least:
  - all seven names over one known week: 2024-03-11 is a Monday, through 2024-03-17, a Sunday;
  - a leap day: 2024-02-29 is a Thursday;
  - a year end: 2024-12-31 is a Tuesday;
  - the range ends: `datetime.date.min` (0001-01-01) is a Monday and `datetime.date.max` (9999-12-31) is a Friday.
  Leave the existing `HumanizeDateTests` and the `if __name__ == "__main__"` block unchanged. Do not touch `todo.py`, `README.md` or the other test files.
  Done when `python3 -m unittest discover tests` passes from the repo root, including the new tests.
