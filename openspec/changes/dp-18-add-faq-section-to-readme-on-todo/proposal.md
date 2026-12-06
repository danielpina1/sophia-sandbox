# Proposal

## Why

New users of the todo app most often ask two things: where their todos are kept and how to run the tests. The answers are in the README but spread across the "Todo app" subsections. A short FAQ gives quick answers to both questions in one place.

## What Changes

- Add a `## FAQ` section to README.md, between the end of the `## Todo app` section (after its `### Tests` subsection) and `## License`.
- The FAQ holds exactly two short questions with answers:
  - Where are my todos stored? In `todos.json` in the current directory; set `TODO_FILE` to use another file.
  - How do I run the tests? From the repo root, run `python -m unittest discover tests`.
- No other README text and no code change.

## Impact

- Affected files: `README.md` only.
- Documentation only: no change to `todo.py`, the tests or the specs. The answers must match the behaviour already documented in README.md (`todos.json`, `TODO_FILE`, `python -m unittest discover tests`).
