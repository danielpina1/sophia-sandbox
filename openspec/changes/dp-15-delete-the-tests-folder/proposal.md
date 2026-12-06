# Proposal

## Why

The tests are slow, and the user asked to delete the `tests/` folder. Once the folder is gone, the README's `### Tests` section would tell readers to run `python -m unittest discover tests` against a folder that no longer exists, so that section goes too.

## What Changes

- Delete the `tests/` folder: `tests/test_commands.py` and `tests/test_storage.py`.
- Remove the `### Tests` section from `README.md`: the heading, the "From the repo root:" line and the `python -m unittest discover tests` code block. Every other line of the README stays unchanged.
- `todo.py` and every other file stay unchanged.

## Impact

- Affected files: `tests/test_commands.py`, `tests/test_storage.py` (deleted) and `README.md` (one section removed).
- The repo will have no automated tests for the todo app. Nothing will check `add`, `list`, `done`, `remove`, the ID rules or the storage rules any more, so a regression in `todo.py` will go unnoticed until someone finds it by hand.
- No CI configuration or other file in the repo refers to `tests/`, so nothing else breaks.
- The main spec `openspec/specs/todo-tests-and-docs/spec.md` still requires the unittest suite in `tests/` and a README test command. This change is a small change with no spec deltas and does not edit that spec, so the spec will be out of date until a follow-up change removes or rewrites those requirements.
