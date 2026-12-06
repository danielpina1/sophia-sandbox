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
