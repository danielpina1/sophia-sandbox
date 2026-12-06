# todo-tests-and-docs Specification

## Purpose

The todo app ships with a unittest suite that runs from the repo root without installing anything. It also ships with a README section that tells a user how to run each command, how `TODO_FILE` works and how to run the tests.

## Requirements

### Requirement: The unittest suite runs from the repo root
The repo SHALL contain unittest tests in `tests/` that use only the standard library and pass with `python -m unittest discover tests` run from the repo root.

#### Scenario: Running the suite
- **WHEN** a developer runs `python -m unittest discover tests` from the repo root with Python 3.8 or later
- **THEN** all tests pass without anything being installed

### Requirement: Tests cover the commands and the ID rules
The tests MUST cover each of `add`, `list`, `done` and `remove`, the rule that IDs never change, and unknown and non-numeric IDs being silently ignored with exit code 0.

#### Scenario: A command test
- **WHEN** the suite runs
- **THEN** it checks the output and exit code 0 of `add`, `list`, `done` and `remove`, that removing an item keeps the other IDs and never reuses one, and that `done` or `remove` with `42` or `abc` prints nothing and changes nothing

### Requirement: Tests cover the storage rules
The tests MUST cover the `TODO_FILE` override, a missing items file, and an invalid items file making every command exit with code 1 while the file stays unchanged.

#### Scenario: A storage test
- **WHEN** the suite runs
- **THEN** it checks that items land in the file `TODO_FILE` names, that a missing file lists as `No todos.`, and that `{not json` in the file gives exit code 1 and stays byte-for-byte unchanged

### Requirement: Tests never touch the repo's files
Each test MUST point `TODO_FILE` at a temporary directory, or run in a temporary working directory, so it never reads or writes an items file in the repo.

#### Scenario: No file left in the repo
- **WHEN** the suite has run from the repo root
- **THEN** no `todos.json` exists in the repo

### Requirement: README documents usage and tests
`README.md` SHALL keep its existing lines and SHALL gain a section that shows how to run each of `add`, `list`, `done` and `remove`, says that `done` and `remove` silently ignore an unknown or invalid ID, explains the default `todos.json` location and the `TODO_FILE` override, and shows how to run the tests with `python -m unittest discover tests`.

#### Scenario: Reading the README
- **WHEN** a user opens `README.md`
- **THEN** the original `# sophia-sandbox` heading and description line are still there, followed by a usage section with an example for each command, the note that unknown IDs are ignored, the `TODO_FILE` explanation and the test command

### Requirement: Tests cover due dates on the command line
The tests MUST check through the real CLI: `add` with and without `--due` and the stored JSON, each rejected `--due` form, the `list` output with due dates and the OVERDUE mark, `list --overdue`, and `done` and `remove` keeping due dates.

#### Scenario: Running the due-date command tests
- **WHEN** the suite runs
- **THEN** it checks `add` with and without `--due` and the stored JSON for both; `--due 2026-02-30`, `2026-1-5` and `20261206` each exiting with code 2 and leaving the file unchanged; `list` for an item with no due date, a future due date, a past due date on an open item (OVERDUE) and a past due date on a done item (no OVERDUE); `list --overdue` with matching items, with none and with an empty list; and `done` and `remove` keeping due dates, and all of them pass

### Requirement: Tests cover stored due dates and the overdue rule
The tests MUST cover loading a file without any `"due"` keys, loading a file with `"due": null`, and an invalid stored `"due"` value giving exit code 1 with the file unchanged. They MUST test the due-today rule by calling the overdue helper in `todo.py` directly with an explicit date: an open item due the day before is overdue, and items due that day or the day after, done items and items without a due date are not.

#### Scenario: Running the storage and helper tests
- **WHEN** the suite runs
- **THEN** it checks the old-file, null and invalid-value cases through the CLI, and the today boundary through `todo.is_overdue` with a fixed date

### Requirement: Due-date tests do not depend on the current date
CLI tests MUST use fixed far-past and far-future due dates, such as `2000-01-01` and `2999-12-31`, so their results are the same on any day and at any time. The app MUST NOT get an environment variable or other hook for faking today's date.

#### Scenario: Running the suite around midnight
- **WHEN** `python -m unittest discover tests` runs across local midnight
- **THEN** every test gives the same result as at any other time

### Requirement: README documents due dates
`README.md` SHALL document the `--due` option and its `YYYY-MM-DD` format with exit code 2 for a bad value, the `list` output with due dates and the OVERDUE mark, the rule that an open item is overdue when its due date is before today, `list --overdue` with its `No overdue todos.` message, and the optional `"due"` key in the storage format. It SHALL keep its existing sections.

#### Scenario: Reading the README
- **WHEN** a user opens `README.md`
- **THEN** it shows an `add --due` example, `list` output with `(due YYYY-MM-DD)` and `(due YYYY-MM-DD, OVERDUE)`, the overdue rule, a `list --overdue` example and the `"due"` key, and the earlier sections are still there

### Requirement: The todo.py docstring describes due dates
The docstring at the top of `todo.py` SHALL describe the optional `"due"` key in the file format and the overdue rule.

#### Scenario: Reading the docstring
- **WHEN** a developer reads the top of `todo.py`
- **THEN** the docstring's example file shows an item with a `"due"` date and says that an open item is overdue when its due date is before today
