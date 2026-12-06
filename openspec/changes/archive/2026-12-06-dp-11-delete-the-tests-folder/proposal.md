# Proposal

## Why

The tests are slow, and the user asked to delete the `tests/` folder. The folder
holds the todo app's whole unittest suite (`tests/test_commands.py` and
`tests/test_storage.py`). Once it is gone, the README and the living spec
`todo-tests-and-docs` would still tell people to run
`python -m unittest discover tests` and require a suite in `tests/`. That would
be wrong, so they change too.

## What Changes

- Delete the `tests/` folder and both files in it (`tests/test_commands.py`,
  `tests/test_storage.py`).
- Remove the `### Tests` section (the heading, "From the repo root:" and the
  `python -m unittest discover tests` code block) from `README.md`. All other
  README content stays as it is.
- Update `openspec/specs/todo-tests-and-docs/spec.md` so it no longer requires a
  unittest suite in `tests/` or a README test command. Its README usage
  requirement stays, without the test part.
- `todo.py` does not change.

## Impact

- Files: `tests/test_commands.py`, `tests/test_storage.py` (deleted),
  `README.md`, `openspec/specs/todo-tests-and-docs/spec.md`.
- The repo will have no automated tests for the todo app. Regressions in
  `add`, `list`, `done`, `remove`, the ID rules and the `TODO_FILE` storage
  rules will no longer be caught. If speed was the only problem, a faster suite
  could be added back later instead of having none.
- The living spec is edited directly. This change sets `skip_specs`, so it has
  no spec deltas to apply on archive.
- No runtime behaviour of the app changes.
