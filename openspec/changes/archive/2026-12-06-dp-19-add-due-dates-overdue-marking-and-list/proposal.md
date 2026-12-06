# Proposal

## Why

The todo app (`todo.py`) can add, list, complete and remove items, but an item has no due date, so the user cannot see what is late. The user wants to give an item a due date when they add it, see each due date in `list` with late open items marked, and list only the late items with `list --overdue`. Files the current app writes have no due dates and must keep working unchanged. The app stays a standard-library script for Python 3.8 or later.

## Decisions

- **D1** How does list show the due date and the overdue mark?
  Options: Suffix after text: (due YYYY-MM-DD) / (due YYYY-MM-DD, OVERDUE) | Date column before the text | A [!] state mark for overdue items
  Choice: Suffix after text: (due YYYY-MM-DD) / (due YYYY-MM-DD, OVERDUE)
  Why: Items without a due date print exactly as before, so the current spec and tests still hold, and the mark is easy to read.
- **D2** When is an item overdue?
  Options: Open and due strictly before today's local date | Open and due on or before today
  Choice: Open and due strictly before today's local date
  Why: An item due today can still be done on time. Done items are never overdue, as the request says.
- **D3** What does --due accept, and how is a bad value reported?
  Options: Strict YYYY-MM-DD real date, usage error exit 2 | Anything date.fromisoformat accepts | Warn and add without a due date
  Choice: Strict YYYY-MM-DD real date, usage error exit 2
  Why: It matches the format in the request and behaves the same on every Python version. Exit code 2 is already what the app uses for usage errors.
- **D4** How is the due date stored, and what if a stored value is bad?
  Options: "due" string, key left out when none; missing/null load fine; bad value makes the file invalid | "due": null always written; bad values ignored
  Choice: "due" string, key left out when none; missing/null load fine; bad value makes the file invalid
  Why: Old files load untouched, and treating a bad value as an invalid file matches the strict checks the app already does, so data is never silently dropped.
- **D5** What does list --overdue print when nothing is overdue?
  Options: No overdue todos. | Nothing | No todos.
  Choice: No overdue todos.
  Why: It matches the existing `No todos.` style and doesn't suggest the whole list is empty.
- **D6** How is the today boundary tested with subprocess-based tests?
  Options: Fixed far-past/far-future dates in CLI tests plus a direct helper test with an explicit date | A TODO_TODAY env var to fake today | Compute today in each test
  Choice: Fixed far-past/far-future dates in CLI tests plus a direct helper test with an explicit date
  Why: The tests can't fail when run around midnight, and the app gets no hidden test-only switch.
- **D7** What order does list use?
  Options: Keep ID order | Sort by due date
  Choice: Keep ID order
  Why: The request doesn't ask for a new order, and the existing spec says ID order.

## What Changes

- `add` takes an optional `--due YYYY-MM-DD`. The item's text is still the joined words, and without `--due` the item has no due date.
- `--due` accepts only the exact `YYYY-MM-DD` form with ASCII digits and a real calendar date (D3). `2026-02-30`, `2026-1-5` and `20261206` are rejected even where Python's `date.fromisoformat` would accept them. A rejected value is an argparse usage error: exit code 2, a message on stderr, and the items file is not written. Past dates are accepted.
- A due date is stored in the item as `"due": "YYYY-MM-DD"`, and the key is left out when there is none (D4). Files without `"due"` keys load unchanged, and `"due": null` also means no due date. Any other stored `"due"` value makes the file invalid: an error naming the file on stderr, exit code 1, and the file left unchanged.
- `list` keeps ID order (D7). An item with a due date gets ` (due YYYY-MM-DD)` after its text, and an overdue item gets ` (due YYYY-MM-DD, OVERDUE)` instead (D1). Items without a due date and `No todos.` print exactly as before.
- An item is overdue when it is not done and its due date is strictly before today's local date, `date.today()` (D2). An item due today is not overdue, and a done item never is.
- `list --overdue` prints only the overdue items, in ID order and the same format. It prints `No overdue todos.` when there are none, including on an empty list, and exits with code 0 (D5).
- `done` and `remove` keep the due date of every item they don't remove.
- New unittest tests cover `--due`, the stored JSON, rejected dates, old files, `"due": null`, invalid stored dates, the list output and `list --overdue`. The due-today rule is tested by calling the overdue helper directly with an explicit date, and the CLI tests use fixed far-past and far-future dates (D6).
- The README and the docstring at the top of `todo.py` describe due dates, the overdue rule, `list --overdue` and the `"due"` key.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `todo-commands`: `add --due`, the strict date check, the overdue rule, due dates and OVERDUE in `list`, `list --overdue`, and `done`/`remove` keeping due dates.
- `todo-storage`: the optional `"due"` key, how missing and null values load, and a bad stored value making the file invalid.
- `todo-tests-and-docs`: tests for due dates and the overdue rule that cannot depend on the date they run on, and README and docstring coverage of due dates.

## Impact

- Changed files: `todo.py`, `tests/test_commands.py`, `tests/test_storage.py`, `README.md`.
- The specs in `openspec/specs/` (todo-commands, todo-storage, todo-tests-and-docs) get the deltas in this change when it is archived.
- No new dependencies. The app still needs only the standard library and Python 3.8 or later.
- Files written by the current app load and work unchanged. The current `todo.py` ignores item keys it does not know, so it can still read a file that holds due dates, but it does not show them.
- No way yet to change or clear an item's due date after it is added.
