# Spec Delta

## ADDED Requirements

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
