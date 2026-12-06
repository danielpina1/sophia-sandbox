# Design

## Context

`todo.py` is a single-file, standard-library CLI for Python 3.8 or later. `main()` builds an argparse parser with the subcommands `add`, `list`, `done` and `remove`, then calls `args.run(load(), args)`. A `TodoError` from `load()` prints `error: <message>` to stderr and returns 1. argparse usage errors exit with 2 inside `parse_args`, before `load()` runs, so they never touch the file.

`load()` parses the JSON and calls `_check_shape(data, path)`, which raises `TodoError("<path>: unexpected file contents: <reason>")` for a wrong shape. It checks `next_id`, `items`, and each item's `id`, `text` and `done`, and ignores other keys. `save()` writes the whole dict back atomically, so any key an item holds is kept on `done` and `remove`.

`cmd_list` prints `No todos.` for an empty list, or `<id> [ ] <text>` / `<id> [x] <text>` for each item in ID order, with the text passed through `display_text()`.

The tests run the real CLI in a subprocess with `TODO_FILE` pointing into a temporary directory. `tests/test_commands.py` has a `CommandTestCase` base with `run_todo`, `run_ok`, `add`, `read_data`, `read_bytes` and `list_lines`. `tests/test_storage.py` has `StorageTests` with its own `run_todo`, and it already does `import todo` to test `save()` directly.

The specs in `openspec/specs/` are updated from this change's deltas when it is archived, so no task edits them by hand.

## Goals / Non-Goals

Goals:
- `add --due YYYY-MM-DD` with a strict date check and exit code 2 for a bad value.
- An optional `"due"` key that old files can leave out or set to null, and that makes the file invalid when it holds anything else.
- Due dates and the OVERDUE mark in `list`, and a `list --overdue` filter.
- Tests that cannot fail because of the time of day they run at.
- README and docstring updates.

Non-Goals:
- Changing or clearing a due date after `add`.
- Sorting by due date (D7), times of day, time zones, or relative dates such as `tomorrow`.
- A test hook or environment variable to fake today's date (D6).

## Decisions

### One strict date parser, `parse_due(text)`

Add `import datetime` and `import re`, and a module-level `_DUE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")`. `parse_due(text)` returns a `datetime.date` when `text` is a `str`, `_DUE_RE.fullmatch(text)` matches and `datetime.date.fromisoformat(text)` succeeds. It returns `None` for anything else, including a non-string. Using `fullmatch` and `[0-9]` (not `\d` or `$`) rejects non-ASCII digits and a trailing newline. On Python 3.8 to 3.10, `fromisoformat` is strict once the regex has passed, and on 3.11 or later the regex stops the forms it would wrongly accept, such as `20261206`. `fromisoformat` raises `ValueError` for `2026-02-30` and for year `0000`, which become `None`.

Both the `--due` argument and `_check_shape` use this one function, so the CLI and the file accept exactly the same values.

Rejected: `datetime.date.fromisoformat` alone. It accepts `20261206` and other forms on Python 3.11 or later, so the app would behave differently by version (D3). `datetime.strptime(text, "%Y-%m-%d")` was also rejected: it accepts `2026-1-5`.

### `--due` as an argparse `type`

`add.add_argument("--due", type=_due_arg, default=None, metavar="YYYY-MM-DD")`, where `_due_arg(value)` returns `value` when `parse_due(value)` is not `None` and otherwise raises `argparse.ArgumentTypeError("invalid due date {!r}: use YYYY-MM-DD".format(value))`. argparse then prints usage and the message to stderr and exits with code 2 before `load()` runs, so the file is not read or written (D3). `cmd_add` adds `"due": args.due` to the new item only when `args.due` is not `None` (D4). The option can come before or after the text words.

Rejected: checking the value in `cmd_add` and returning 1. That would give a bad argument the same exit code as a bad file, while exit code 2 is already the app's usage-error code.

### Checking the stored `"due"` key

In `_check_shape`, after the `done` check: if the item has a `"due"` key whose value is not `None` and `parse_due(value)` is `None`, raise `bad("item {} has an invalid 'due' date".format(index))`. A missing key or `null` is fine. The existing `main()` handler turns this into `error: <path>: unexpected file contents: ...` on stderr, exit code 1, and the file is not written (D4).

`load()` keeps the data as it was read: a `"due": null` is not removed, and `save()` writes it back unchanged after `done`. New items never get a null `"due"`.

Rejected: ignoring or dropping a bad stored value. That would lose data silently on the next save, and the app already refuses any other bad field.

### The overdue helper, `is_overdue(item, today)`

`is_overdue(item, today)` returns `True` when `item["done"]` is false, `item.get("due")` is not `None` and `parse_due(item["due"]) < today`. `today` is a `datetime.date` and is a required parameter. `cmd_list` calls `datetime.date.today()` once and passes it in for every item. An item due today is not overdue, and a done item never is (D2). Because `today` is a parameter, the tests check the boundary by calling `todo.is_overdue` with an explicit date (D6).

Rejected: a `TODO_TODAY` environment variable. It would be a hidden test-only switch in the app (D6).

### List output and `--overdue`

Add `_item_line(item, today)`, which returns `<id> [<mark>] <display_text(text)>` followed by:
- nothing when the item has no due date (missing key or `null`),
- ` (due YYYY-MM-DD, OVERDUE)` when `is_overdue(item, today)`,
- ` (due YYYY-MM-DD)` otherwise.

The stored string is printed as it is; it is already strict ASCII. Items without a due date print exactly as before (D1).

The `list` parser gets `add_argument("--overdue", action="store_true", help="show only overdue items")`. `cmd_list` sorts the items by ID (D7). Without `--overdue` it prints every item, or `No todos.` when there are none. With `--overdue` it keeps only the items where `is_overdue` is true and prints them, or `No overdue todos.` when none match, including on an empty list (D5). Both exit with 0 and never write the file.

Rejected: a date column before the text, or a `[!]` state mark. Both would change the output of items without a due date and break the current spec and tests (D1).

### Tests

The CLI tests use `2000-01-01` as a past date and `2999-12-31` as a future date, so their results do not depend on the day or time they run (D6). The due-today rule, the day before and the day after are tested by importing `todo` and calling `todo.is_overdue` with `datetime.date(2026, 12, 6)` and items due `2026-12-05`, `2026-12-06` and `2026-12-07`. `parse_due` is tested the same way.

The CLI tests go into `tests/test_commands.py` and the file-format and helper tests into `tests/test_storage.py`. Each task claims one file, so the two can run in parallel.

## Risks / Trade-offs

- `date.today()` uses the local time zone, so an item becomes overdue at local midnight. That is the rule the user chose (D2). The CLI tests avoid the boundary with far dates.
- A file with a bad `"due"` value makes every command fail until the user fixes it by hand, as for any other bad field. The error names the item index, which makes it easy to find.
- A `"due": null` loaded from a file is written back as null, not removed. This keeps `done` and `remove` from changing items they don't touch, at the cost of two ways to say "no due date" in a file.
- argparse puts optional arguments anywhere, so a text word that starts with `--due` is read as the option. Before this change it was an unknown-option usage error anyway, so no working command changes.
- There is no way to change or clear a due date after `add`. That is left for a later item.
