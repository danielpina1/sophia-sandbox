# Tasks

## 1. format_due helper

- [ ] 1.1 Add format_due to todo.py `grep -q def.format_due todo.py` `grep -q import.datetime todo.py` `grep -q isoformat todo.py` `grep -q tomorrow todo.py`
  <!-- sophia: files=todo.py role=implementer est=15 -->
  Add `import datetime` to the imports of `todo.py` (keep them sorted) and a `format_due(date, today=None)` function in a new `# Due dates` section, laid out like the existing section banners, placed above `# Command line`.
  - `date` is a `datetime.date`. When `today` is `None`, use `datetime.date.today()`.
  - Return `"today"` when `date == today`, `"tomorrow"` when `date == today + datetime.timedelta(days=1)`, `"yesterday"` when `date == today - datetime.timedelta(days=1)`, and `date.isoformat()` otherwise, for past and future dates alike.
  - Import the module, not `from datetime import date`, so the `date` parameter does not shadow the class.
  - Give it a short docstring. The whole function, docstring included, stays under 20 lines.
  - Standard library only, Python 3.8 compatible. Do not touch the commands, storage or `main`.

  Done when `todo.format_due(datetime.date(2026, 12, 6), today=datetime.date(2026, 12, 6))` gives `today`, the 7th gives `tomorrow`, the 24th gives `2026-12-24`, and `python -m unittest discover tests` still passes.
- [ ] 1.2 Add unit tests for format_due `test -f tests/test_format_due.py` `grep -q unittest tests/test_format_due.py` `grep -q format_due tests/test_format_due.py` `grep -q tomorrow tests/test_format_due.py`
  <!-- sophia: depends=1.1 files=tests/test_format_due.py role=implementer est=20 -->
  Write `tests/test_format_due.py`, a self-contained unittest file that does `import datetime`, `import unittest` and `import todo`, like `tests/test_storage.py`. Do not add `tests/__init__.py` or change the other test files.

  Cover these cases, passing a fixed `today` such as `datetime.date(2026, 12, 6)`:
  - The same day gives `today`.
  - The next day gives `tomorrow`.
  - The day before gives `yesterday`, also across the year boundary; two days before gives its ISO date (`2026-12-04`).
  - A later date gives its ISO date (`2026-12-24`).
  - With `today` set to 31 December 2026, 1 January 2027 gives `tomorrow`; also check a month end such as 30 November to 1 December.
  - Calling without `today` uses the real current day: `format_due(datetime.date.today())` gives `today`.

  Done when `python -m unittest discover tests` passes from the repo root, including the existing tests.
