# Tasks

## 1. Due dates in todo.py

- [ ] 1.1 Add the due-date parser, storage check, overdue helper and add --due `grep -q parse_due todo.py` `grep -q is_overdue todo.py` `grep -q ArgumentTypeError todo.py` `grep -q -e --due todo.py` `grep -q fullmatch todo.py`
  <!-- sophia: files=todo.py role=implementer est=45 -->
  Follow the design.md sections on the strict date parser, `--due` as an argparse type, checking the stored due key and the overdue helper. Standard library only, Python 3.8 compatible.
  - Import `datetime` and `re`. Add `_DUE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")` and `parse_due(text)`: return a `datetime.date` when `text` is a `str`, `_DUE_RE.fullmatch(text)` matches and `datetime.date.fromisoformat(text)` succeeds, and `None` otherwise. Use `fullmatch` and `[0-9]`, not `\d` or `$`, so non-ASCII digits and a trailing newline are rejected.
  - Add `_due_arg(value)`, an argparse `type` that returns `value` or raises `argparse.ArgumentTypeError` with a message such as `invalid due date '2026-02-30': use YYYY-MM-DD`.
  - Give the `add` parser `--due` (`type=_due_arg`, `default=None`, `metavar="YYYY-MM-DD"`, a help text). `cmd_add` adds `"due": args.due` to the new item only when it is not `None`; without `--due` the item dict stays exactly `{"id", "text", "done"}`.
  - In `_check_shape`, after the `done` check, raise `bad("item {} has an invalid 'due' date".format(index))` when the item has a `"due"` key whose value is not `None` and `parse_due(value)` is `None`. A missing key or `null` passes. Do not strip or rewrite `"due"` values in `load()`.
  - Add `is_overdue(item, today)`: `today` is a required `datetime.date`; return `True` only when the item is not done, `item.get("due")` is not `None` and `parse_due(item["due"]) < today`.
  - `done` and `remove` need no change: `save()` writes items back with all their keys.

  Done when, with `TODO_FILE` in a temporary directory: `add pay rent --due 2999-12-31` stores `"due": "2999-12-31"`; `add buy milk` stores no `"due"` key; `add x --due 2026-02-30`, `--due 2026-1-5` and `--due 20261206` each exit with 2 with a message on stderr and leave the file unchanged; a file with `"due": "tomorrow"` makes `list` exit with 1 naming the file; a file with `"due": null` or no `"due"` keys loads; and `todo.is_overdue` gives True only for an open item due before the given date. The existing tests still pass.
  Builds: Add takes an optional due date; Due dates must be exact YYYY-MM-DD calendar dates; Open items due before today are overdue; Done and remove keep due dates; Items store an optional due date; A bad stored due date makes the file invalid
- [ ] 1.2 Show due dates in list, add list --overdue and update the docstring `grep -q OVERDUE todo.py` `grep -q -e --overdue todo.py` `grep -q No.overdue.todos todo.py` `grep -q date.today todo.py`
  <!-- sophia: depends=1.1 files=todo.py role=implementer est=35 -->
  Follow design.md "List output and `--overdue`".
  - Add `_item_line(item, today)` returning `<id> [<mark>] <display_text(text)>` plus nothing when the item has no due date (missing key or `null`), ` (due YYYY-MM-DD, OVERDUE)` when `is_overdue(item, today)`, and ` (due YYYY-MM-DD)` otherwise.
  - Keep the `list` sub-parser in a variable and add `--overdue` (`action="store_true"`, help `show only overdue items`).
  - In `cmd_list`, call `datetime.date.today()` once, sort the items by ID, and:
    - without `--overdue`: print `No todos.` when there are no items, else every item's line;
    - with `--overdue`: keep only the items where `is_overdue` is true, and print them, or `No overdue todos.` when none match (also on an empty list).
    `list` never writes the file and exits with 0.
  - Update the module docstring: the example file shows an item with `"due": "2026-12-31"`, it says the key is left out when an item has no due date and that `null` also means none, and it states the overdue rule (open and due strictly before today's local date; due today is not overdue; done items never are).

  Done when the list output matches the scenarios in specs/todo-commands (for example `2 [ ] file taxes (due 2000-01-01, OVERDUE)`, `3 [x] old task (due 2000-01-01)`), items without a due date print exactly as before, and `list --overdue` prints `No overdue todos.` on an empty list. The existing tests still pass.
  Builds: List prints every item with its state; List shows due dates and the overdue mark; List --overdue prints only overdue items; Open items due before today are overdue; The todo.py docstring describes due dates

## 2. Tests

- [ ] 2.1 Add the due-date command tests `grep -q 2999-12-31 tests/test_commands.py` `grep -q 2000-01-01 tests/test_commands.py` `grep -q 2026-02-30 tests/test_commands.py` `grep -q 20261206 tests/test_commands.py` `grep -q OVERDUE tests/test_commands.py` `grep -q No.overdue.todos tests/test_commands.py`
  <!-- sophia: depends=1.2 files=tests/test_commands.py role=implementer est=50 -->
  Extend `tests/test_commands.py` with new test classes built on `CommandTestCase`. Do not change the existing tests. Use only the fixed dates `2000-01-01` (past) and `2999-12-31` (future); never compute today in a test (D6).
  Cover:
  - `add pay rent --due 2999-12-31` prints `1` and stores `{"id": 1, "text": "pay rent", "done": false, "due": "2999-12-31"}`; `add --due 2000-01-01 file taxes` (option first, past date) is accepted; `add buy milk` stores an item with no `"due"` key.
  - Rejected `--due` values `2026-02-30`, `2026-1-5` and `20261206` (and, if you like, `2026-12-06T00:00` and `" 2026-12-06"`): exit code 2, non-empty stderr, empty stdout; with an existing file its bytes are unchanged, and with no file it is not created. Use `subTest` per value.
  - `list` output: no due date `1 [ ] read`; future `(due 2999-12-31)`; past on an open item `(due 2000-01-01, OVERDUE)`; past on a done item `(due 2000-01-01)` with no OVERDUE; all in ID order in one listing.
  - `list --overdue`: with a mix of items it prints only the open past-due items in ID order; with items but none overdue it prints `No overdue todos.`; with no file it prints `No overdue todos.`; exit code 0 each time, and the file is not written.
  - `done 1` on an item due `2000-01-01` keeps `"due"` and `list` shows `1 [x] <text> (due 2000-01-01)`; `remove 1` keeps item 2's `"due"`.

  Done when `python -m unittest discover tests` passes from the repo root and no `todos.json` appears in the repo.
  Builds: Tests cover due dates on the command line; Due-date tests do not depend on the current date; Add takes an optional due date; Due dates must be exact YYYY-MM-DD calendar dates; List shows due dates and the overdue mark; List --overdue prints only overdue items; Done and remove keep due dates
- [ ] 2.2 Add the due-date storage and helper tests `grep -q is_overdue tests/test_storage.py` `grep -q parse_due tests/test_storage.py` `grep -q 2026-02-30 tests/test_storage.py` `grep -q datetime tests/test_storage.py`
  <!-- sophia: depends=1.2 files=tests/test_storage.py role=implementer est=40 -->
  Extend `tests/test_storage.py`, which already imports `todo` and has `StorageTests.run_todo`. Add new test methods or a new class; do not change the existing tests.
  Cover:
  - A file without any `"due"` keys (write the old format by hand): `list` prints the items exactly as before, and `add c` succeeds with the next ID.
  - A file with `"due": null` on an open item: `list` prints it with no suffix, `list --overdue` prints `No overdue todos.`, `done 1` succeeds.
  - Invalid stored `"due"` values `"2026-02-30"`, `"2026-1-5"`, `"20261206"`, `"tomorrow"`, `20261206` and `true`: for each of `add walk`, `list`, `done 1` and `remove 1`, exit code 1, empty stdout, the file path in stderr and the file bytes unchanged. Follow the pattern of `test_invalid_files_are_reported_and_preserved`.
  - The today boundary through `todo.is_overdue` with `today = datetime.date(2026, 12, 6)`: an open item due `2026-12-05` is overdue; due `2026-12-06` and `2026-12-07` are not; a done item due `2026-12-05` is not; items with no `"due"` key or `"due": None` are not.
  - `todo.parse_due`: `2026-12-06` gives the date; `2026-02-30`, `2026-1-5`, `20261206`, `2026-12-06\n`, a string with non-ASCII digits and `None` give `None`.

  Done when `python -m unittest discover tests` passes from the repo root.
  Builds: Tests cover stored due dates and the overdue rule; Due-date tests do not depend on the current date; Items store an optional due date; A bad stored due date makes the file invalid; Open items due before today are overdue

## 3. Documentation

- [ ] 3.1 Document due dates in README.md `grep -q -e --due README.md` `grep -q -e --overdue README.md` `grep -q YYYY-MM-DD README.md` `grep -q OVERDUE README.md` `grep -q No.overdue.todos README.md` `grep -q sophia-sandbox README.md` `grep -q TODO_FILE README.md`
  <!-- sophia: files=README.md role=writer est=25 -->
  Update the `## Todo app` section of README.md and keep every existing section, including License and Contributing. Describe the behaviour in specs/ and design.md; this task does not need to wait for the code.
  - Under Commands, an example `python todo.py add pay rent --due 2026-12-31` printing the ID. Say `--due` takes exactly `YYYY-MM-DD` (a real date; past dates are allowed) and that a bad value is a usage error with exit code 2 that leaves the file alone.
  - Update the `list` example to show an item with `(due YYYY-MM-DD)` and one with `(due YYYY-MM-DD, OVERDUE)`, and say items without a due date print as before and the list stays in ID order.
  - The overdue rule: an item is overdue when it is not done and its due date is before today's local date; an item due today is not overdue and a done item never is.
  - A `python todo.py list --overdue` example, and that it prints `No overdue todos.` when nothing is overdue.
  - Under "Where items are stored", the file format with the optional `"due": "YYYY-MM-DD"` key, left out when an item has no due date, and that a bad stored due date makes the file invalid (exit code 1, the file is not overwritten).
  - Under Exit codes, mention a bad `--due` as a usage error (2).
  Builds: README documents due dates
