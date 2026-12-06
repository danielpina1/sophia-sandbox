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
