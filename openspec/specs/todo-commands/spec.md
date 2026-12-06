# todo-commands Specification

## Purpose

The todo app is a single Python file, `todo.py`, run as `python todo.py <command>`. It lets a user add, list, complete and remove todo items from the command line. Items are identified by IDs that never change. `done` and `remove` silently ignore an ID that is unknown or not a valid number, and usage errors go to stderr with a non-zero exit code.

## Requirements

### Requirement: The app uses argparse and the standard library only
`todo.py` SHALL import only modules from the Python standard library and SHALL run on Python 3.8 or later. It SHALL parse its arguments with argparse subcommands `add`, `list`, `done` and `remove`, and it SHALL run as `python todo.py <command>`.

#### Scenario: Help is available
- **WHEN** the user runs `python todo.py --help`
- **THEN** argparse prints usage that names the `add`, `list`, `done` and `remove` commands and exits with code 0

#### Scenario: No command is given
- **WHEN** the user runs `python todo.py` with no arguments
- **THEN** the app prints a usage error to stderr and exits with a non-zero code

### Requirement: Add saves a new item and prints its ID
The `add <text...>` command SHALL join its words with single spaces into one item's text, save the item as not done with a new ID, print only that ID to stdout and exit with code 0.

#### Scenario: Adding a multi-word item
- **WHEN** the user runs `python todo.py add buy some milk` on an empty list
- **THEN** stdout is `1`, the exit code is 0, and the stored list holds one item with ID 1, text `buy some milk` and done false

### Requirement: List prints every item with its state
The `list` command SHALL print every item, in ID order, one per line, as `<id> [ ] <text>` for an item not done and `<id> [x] <text>` for an item done, followed by the item's due-date suffix when it has a due date. It SHALL print `No todos.` when there are no items, it SHALL exit with code 0, and it MUST NOT write the items file.

#### Scenario: Listing done and not-done items
- **WHEN** items 1 `buy milk` (done) and 2 `call mum` (not done) are stored without due dates and the user runs `python todo.py list`
- **THEN** stdout is `1 [x] buy milk` then `2 [ ] call mum`, and the exit code is 0

#### Scenario: Listing an empty list
- **WHEN** no items are stored and the user runs `python todo.py list`
- **THEN** stdout is `No todos.` and the exit code is 0

### Requirement: Done marks an item done
The `done <id>` command SHALL mark the item with that ID as done and exit with code 0. Running it on an item that is already done MUST succeed with exit code 0 and leave the item unchanged.

#### Scenario: Marking an item done
- **WHEN** item 1 is not done and the user runs `python todo.py done 1`
- **THEN** the exit code is 0 and `list` shows `1 [x] <text>`

#### Scenario: Marking an item done twice
- **WHEN** item 1 is already done and the user runs `python todo.py done 1`
- **THEN** the exit code is 0 and item 1 is still done with the same text

### Requirement: Remove deletes an item
The `remove <id>` command SHALL delete the item with that ID and exit with code 0.

#### Scenario: Removing an item
- **WHEN** items 1 and 2 are stored and the user runs `python todo.py remove 1`
- **THEN** the exit code is 0 and `list` shows only item 2

### Requirement: IDs never change
Each item's ID SHALL stay the same for the item's whole life. A new item's ID MUST be the highest ID ever given plus one, so removing an item never renumbers the others and an ID is never given out twice.

#### Scenario: Removing a middle item
- **WHEN** items 1, 2 and 3 are stored and the user removes item 2
- **THEN** `list` shows items 1 and 3 with their original IDs

#### Scenario: Removing the newest item
- **WHEN** items 1, 2 and 3 are stored, the user removes item 3 and then adds a new item
- **THEN** the new item gets ID 4

### Requirement: Unknown or non-numeric IDs are silently ignored
When `done` or `remove` gets an ID that is not a whole number of at least 1, or that matches no stored item, the app SHALL print nothing to stdout or stderr, MUST NOT write the items file and SHALL exit with code 0. A successful command SHALL exit with code 0.

#### Scenario: Unknown ID
- **WHEN** no item has ID 42 and the user runs `python todo.py done 42`
- **THEN** stdout and stderr are empty, the items file is byte-for-byte unchanged and the exit code is 0

#### Scenario: Non-numeric ID
- **WHEN** the user runs `python todo.py remove abc`
- **THEN** stdout and stderr are empty, the items file is byte-for-byte unchanged and the exit code is 0

#### Scenario: Ignored ID with no items file
- **WHEN** the items file does not exist and the user runs `python todo.py done 7`
- **THEN** stdout and stderr are empty, the exit code is 0 and the items file is still not created

### Requirement: List shows due dates and the overdue mark
An item with a due date SHALL be listed with ` (due YYYY-MM-DD)` after its text. An overdue item MUST get ` (due YYYY-MM-DD, OVERDUE)` instead. An item without a due date MUST print with no suffix, exactly as before.

#### Scenario: Listing items with due dates
- **WHEN** item 1 `pay rent` is open and due `2999-12-31`, item 2 `file taxes` is open and due `2000-01-01`, item 3 `old task` is done and due `2000-01-01`, and item 4 `read` has no due date, and the user runs `python todo.py list`
- **THEN** stdout is `1 [ ] pay rent (due 2999-12-31)`, `2 [ ] file taxes (due 2000-01-01, OVERDUE)`, `3 [x] old task (due 2000-01-01)` and `4 [ ] read`, in that order, and the exit code is 0

### Requirement: Add takes an optional due date
The `add` command SHALL accept an optional `--due YYYY-MM-DD` option, before or after the text words. The item's text MUST still be the text words joined with single spaces. With `--due`, the new item SHALL be saved with that due date. Without `--due`, the new item SHALL have no due date. `add` SHALL still print only the new ID and exit with code 0. A due date in the past MUST be accepted.

#### Scenario: Adding an item with a due date
- **WHEN** the list is empty and the user runs `python todo.py add pay rent --due 2999-12-31`
- **THEN** stdout is `1`, the exit code is 0, and the stored item has ID 1, text `pay rent`, done false and due date `2999-12-31`

#### Scenario: Adding an item with a past due date
- **WHEN** the user runs `python todo.py add --due 2000-01-01 file taxes`
- **THEN** the exit code is 0 and the stored item has text `file taxes` and due date `2000-01-01`

#### Scenario: Adding an item without a due date
- **WHEN** the user runs `python todo.py add buy milk`
- **THEN** the exit code is 0 and the stored item has no due date

### Requirement: Due dates must be exact YYYY-MM-DD calendar dates
The `--due` value MUST be exactly four ASCII digits, a hyphen, two ASCII digits, a hyphen and two ASCII digits, and MUST name a real calendar date. Any other value, including ones Python's `date.fromisoformat` accepts on some versions, SHALL be an argparse usage error: the app prints a message to stderr, exits with code 2 and MUST NOT write the items file.

#### Scenario: A date that does not exist
- **WHEN** the user runs `python todo.py add task --due 2026-02-30`
- **THEN** a message is printed to stderr, the exit code is 2 and the items file is not created or changed

#### Scenario: A date in another format
- **WHEN** the user runs `python todo.py add task --due 2026-1-5` or `python todo.py add task --due 20261206`
- **THEN** a message is printed to stderr, the exit code is 2 and the items file is byte-for-byte unchanged

### Requirement: Open items due before today are overdue
An item SHALL be overdue when it is not done and its due date is strictly before today's local date, as given by `date.today()`. An item due today MUST NOT be overdue, a done item MUST NOT be overdue, and an item without a due date MUST NOT be overdue.

#### Scenario: The today boundary
- **WHEN** today is 2026-12-06 and open items are due 2026-12-05, 2026-12-06 and 2026-12-07
- **THEN** only the item due 2026-12-05 is overdue

#### Scenario: A done item
- **WHEN** an item due 2000-01-01 is done
- **THEN** it is not overdue

### Requirement: List --overdue prints only overdue items
The `list --overdue` command SHALL print only the overdue items, in ID order, in the same format as `list`. It SHALL print `No overdue todos.` when no item is overdue, including when there are no items at all. It SHALL exit with code 0 and MUST NOT write the items file.

#### Scenario: Some items are overdue
- **WHEN** item 1 is open and due `2000-01-01`, item 2 is open and due `2999-12-31`, item 3 is done and due `2000-01-01`, item 4 has no due date and item 5 `late` is open and due `2000-01-01`, and the user runs `python todo.py list --overdue`
- **THEN** stdout holds only the lines for items 1 and 5, each ending in `(due 2000-01-01, OVERDUE)`, and the exit code is 0

#### Scenario: No item is overdue
- **WHEN** the stored items are all done, without a due date or due `2999-12-31`, and the user runs `python todo.py list --overdue`
- **THEN** stdout is `No overdue todos.` and the exit code is 0

#### Scenario: Empty list
- **WHEN** no items are stored and the user runs `python todo.py list --overdue`
- **THEN** stdout is `No overdue todos.` and the exit code is 0

### Requirement: Done and remove keep due dates
`done` and `remove` MUST keep the due date of every item they do not remove unchanged. `done` SHALL keep the due date of the item it marks done.

#### Scenario: Marking an item with a due date done
- **WHEN** item 1 is open and due `2000-01-01` and the user runs `python todo.py done 1`
- **THEN** item 1 is done, its due date is still `2000-01-01`, and `list` shows `1 [x] <text> (due 2000-01-01)`

#### Scenario: Removing another item
- **WHEN** items 1 and 2 are stored, item 2 is due `2999-12-31`, and the user runs `python todo.py remove 1`
- **THEN** item 2 is still stored with due date `2999-12-31`
