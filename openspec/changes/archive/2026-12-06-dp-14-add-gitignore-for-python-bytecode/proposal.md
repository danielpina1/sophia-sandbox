# Proposal

## Why

The repository holds a Python todo app (`todo.py`) and its tests (`tests/`). Running the app or the tests makes Python write bytecode caches (`__pycache__/` folders and `*.pyc` files). The repository has no `.gitignore`, so these generated files show up in `git status` and can be committed by mistake.

## What Changes

- Add a `.gitignore` at the repository root that ignores `__pycache__/` folders at any depth.
- Ignore `*.pyc` files anywhere in the tree.
- No other files change.

## Impact

- Affected files: `.gitignore` (new).
- No code, test or behaviour changes. Bytecode caches are no longer tracked by Git. None are tracked today, so nothing needs removing from the index.
