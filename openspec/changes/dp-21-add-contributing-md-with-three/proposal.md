# Proposal

## Why

The repo has no CONTRIBUTING.md. Contributors need three basic rules in one obvious place: run the tests before opening a pull request, keep `todo.py` on the Python standard library only, and add a test with every bug fix.

## What Changes

- Add `CONTRIBUTING.md` at the repo root with a `# Contributing` heading and three short rules:
  - Run the tests (`python -m unittest discover tests`, from the repo root) before opening a pull request.
  - Keep `todo.py` standard-library only: no third-party packages.
  - Write a test for every bug fix.

## Impact

- New file: `CONTRIBUTING.md`. Documentation only.
- No change to `todo.py`, the tests, `README.md` or any spec.
