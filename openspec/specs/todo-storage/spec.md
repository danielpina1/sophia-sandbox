# todo-storage Specification

## Purpose

The todo app keeps its items in a JSON file. By default this is `todos.json` in the current directory, and the `TODO_FILE` environment variable can name another file. Storage must never lose the user's data. A missing file means an empty list. A file the app cannot read is reported and left alone. Every save replaces the file atomically, so a crash cannot leave half a file.

## Requirements

### Requirement: Items are stored in todos.json or the TODO_FILE path
The app SHALL read and write its items in the file named by the `TODO_FILE` environment variable when that variable is set and not empty. Otherwise it SHALL use `todos.json` in the current working directory.

#### Scenario: Default location
- **WHEN** `TODO_FILE` is not set and the user runs `python todo.py add test` in directory D
- **THEN** the item is saved in `D/todos.json`

#### Scenario: TODO_FILE override
- **WHEN** `TODO_FILE` is set to `/tmp/x/my.json` and the user runs `python todo.py add test`
- **THEN** the item is saved in `/tmp/x/my.json`, and no `todos.json` is created in the current directory

### Requirement: A missing file is an empty list
When the items file does not exist, the app SHALL treat the list as empty, and it SHALL create the file on the first command that writes.

#### Scenario: Listing with no file
- **WHEN** the items file does not exist and the user runs `python todo.py list`
- **THEN** stdout is `No todos.` and the exit code is 0

#### Scenario: First add creates the file
- **WHEN** the items file does not exist and the user runs `python todo.py add first`
- **THEN** the file exists afterwards and holds the new item with ID 1

### Requirement: An invalid file is reported and left unchanged
When the items file holds invalid JSON or JSON that is not the app's expected structure, every command SHALL print an error naming the file to stderr and MUST exit with code 1. The app MUST NOT write to or replace the file.

#### Scenario: Corrupt file on add
- **WHEN** the items file holds `{not json` and the user runs `python todo.py add something`
- **THEN** an error is printed to stderr, the exit code is 1 and the file still holds exactly `{not json`

#### Scenario: Corrupt file on list
- **WHEN** the items file holds `{not json` and the user runs `python todo.py list`
- **THEN** an error is printed to stderr and the exit code is 1

### Requirement: Saves replace the file atomically
Each save SHALL write the full contents to a temporary file in the same directory as the items file, and it SHALL then replace the items file with it in one `os.replace` call. A crash mid-write MUST NOT leave a partly written items file. A successful save MUST NOT leave the temporary file behind.

#### Scenario: Successful save leaves one file
- **WHEN** the user runs `python todo.py add one` with `TODO_FILE` pointing into an empty directory
- **THEN** that directory holds only the items file afterwards, with no temporary file left over

#### Scenario: Interrupted save
- **WHEN** writing the temporary file fails before the replace
- **THEN** the original items file is unchanged

### Requirement: Items store an optional due date
An item with a due date SHALL be stored with a `"due"` key holding the date as a `"YYYY-MM-DD"` string. When the app adds an item without a due date, it MUST leave the `"due"` key out. A file whose items have no `"due"` key, as earlier versions of the app write them, SHALL load and work unchanged. An item whose `"due"` is `null` SHALL count as having no due date. Saves MUST keep every stored item's `"due"` value as it was loaded.

#### Scenario: Stored JSON with and without a due date
- **WHEN** the user runs `python todo.py add pay rent --due 2999-12-31` and then `python todo.py add buy milk` on an empty list
- **THEN** the stored items are `{"id": 1, "text": "pay rent", "done": false, "due": "2999-12-31"}` and `{"id": 2, "text": "buy milk", "done": false}`

#### Scenario: A file from the earlier app
- **WHEN** the items file holds `{"next_id": 3, "items": [{"id": 1, "text": "a", "done": false}, {"id": 2, "text": "b", "done": true}]}` and the user runs `python todo.py list`, then `python todo.py add c`
- **THEN** `list` prints `1 [ ] a` and `2 [x] b` with exit code 0, and `add` prints `3` with exit code 0

#### Scenario: A null due date
- **WHEN** the items file holds an open item 1 `a` with `"due": null` and the user runs `python todo.py list` and `python todo.py list --overdue`
- **THEN** `list` prints `1 [ ] a`, `list --overdue` prints `No overdue todos.`, and both exit with code 0

### Requirement: A bad stored due date makes the file invalid
When an item's `"due"` value is present but is neither `null` nor a string in the exact `YYYY-MM-DD` form naming a real calendar date, the file SHALL count as invalid. Every command SHALL then print an error naming the file to stderr and MUST exit with code 1, and the app MUST NOT write to or replace the file.

#### Scenario: Invalid due values
- **WHEN** an item's `"due"` is `"2026-02-30"`, `"2026-1-5"`, `"20261206"`, `"tomorrow"`, `20261206` or `true`, and the user runs `add`, `list`, `done 1` or `remove 1`
- **THEN** stderr names the items file, the exit code is 1 and the file is byte-for-byte unchanged
