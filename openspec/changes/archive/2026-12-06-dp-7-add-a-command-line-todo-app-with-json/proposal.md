# Proposal

## Why

The repository is a scratch sandbox with only a two-line README.md and no code. The user wants a small Python todo app they can run from the command line. It should keep its items in a JSON file, come with unittest tests and have a README section on how to use it. The app must use only the standard library and run on Python 3.8 or later, with nothing to install.

## Decisions

- **D1** How are items identified for done and remove?
  Options: IDs that never change | Position in the list
  Choice: IDs that never change
  Why: With list positions, removing one item renumbers the others, so a later command can hit the wrong item. An ID that never changes avoids that.
- **D2** What happens with an unknown or invalid ID?
  Options: Error to stderr, exit 1 | Silently ignore
  Choice: Silently ignore
  Why: Chosen by the user at the spec approval.
- **D3** What happens when `done` is run on an item that is already done?
  Options: Succeed, no change | Error
  Choice: Succeed, no change
  Why: Running it twice is harmless, and treating it as an error would only get in the way.
- **D4** Does `list` show items that are done?
  Options: Show all, with done marked [x] | Hide done items | Add a flag to choose
  Choice: Show all, with done marked [x]
  Why: It's the simplest choice that fits a small app, and nothing is hidden.
- **D5** What happens if todos.json holds invalid JSON?
  Options: Error and leave the file alone | Treat it as empty and overwrite it
  Choice: Error and leave the file alone
  Why: Overwriting would destroy the user's data without warning.
- **D6** How should the app parse its arguments?
  Options: argparse with subcommands | Hand-written parsing of sys.argv
  Choice: argparse with subcommands
  Why: It's in the standard library and gives help text and usage errors for free.
- **D7** How are the tests run?
  Options: python -m unittest discover tests | pytest
  Choice: python -m unittest discover tests
  Why: The request asks for unittest, and running it this way needs nothing installed.

## What Changes

- Add `todo.py` at the repo root. It is a single-file CLI using only the standard library. It parses arguments with argparse subcommands and runs as `python todo.py <command>`.
- Add the commands `add <text...>`, `list`, `done <id>` and `remove <id>`.
- Give each item an ID that never changes. A new ID is the highest ID ever given plus one, kept in a counter in the file.
- `done` or `remove` with an unknown or non-numeric ID is silently ignored: it prints nothing, changes nothing and exits with code 0 (D2). This replaces the item's original "error to stderr, exit 1" rule. `done` on an item that is already done succeeds and changes nothing.
- Store items in `todos.json` in the current directory, or in the file named by `TODO_FILE` when that is set. A missing file reads as an empty list. A file with invalid content is reported, exits with code 1 and is never overwritten. Every save writes a temporary file and then replaces the real one.
- Add unittest tests in `tests/` that run with `python -m unittest discover tests` from the repo root.
- Add a usage section to `README.md` and keep its existing lines.

## Capabilities

### New Capabilities

- `todo-commands`: the `add`, `list`, `done` and `remove` commands, the ID rules, how unknown or invalid IDs are ignored, and the exit codes.
- `todo-storage`: where the items file lives, how a missing or invalid file is handled, and atomic saves.
- `todo-tests-and-docs`: the unittest suite in `tests/` and the README usage section.

### Modified Capabilities

- None.

## Impact

- New files: `todo.py`, `tests/test_commands.py`, `tests/test_storage.py`.
- Changed file: `README.md` (a section is appended and the existing two lines stay).
- No dependencies, no packaging and no build step. It needs Python 3.8 or later.
- Running the app creates `todos.json` in the current directory unless `TODO_FILE` is set. The tests always set `TODO_FILE` to a temporary directory, so they never touch the repo.
