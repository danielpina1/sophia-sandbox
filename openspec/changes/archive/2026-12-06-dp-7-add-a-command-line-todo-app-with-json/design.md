# Design

## Context

The repo holds only `README.md` (two lines: `# sophia-sandbox` and a description line). This change adds a small Python todo CLI, `todo.py`, at the repo root. It also adds unittest tests in `tests/` and a README section. The app must use only the standard library, run on Python 3.8 or later, and be invoked as `python todo.py <command>`. The settled decisions D1 to D7 in the proposal are the basis for everything below.

## Goals / Non-Goals

Goals:

- Provide four commands, `add`, `list`, `done` and `remove`, with predictable output and exit codes that a script can rely on.
- Keep IDs that never change, so `done 3` always means the same item (D1).
- Never lose or corrupt the user's data. An invalid file is left alone (D5), and saves are atomic.
- Tests that run with `python -m unittest discover tests` and need nothing installed (D7).

Non-Goals:

- Packaging, a `setup.py` or `pyproject.toml`, or an installed entry point.
- Colours, due dates, priorities, editing an item's text, or filtering `list` (D4 shows everything).
- Safety when several processes write at once. Atomic replace prevents half-written files, but two writers can still overwrite each other's changes, and no file locking is added.

## Decisions

### Single file `todo.py`, split into storage and command functions

`todo.py` holds a storage part and a command part, plus a `main(argv=None)` that returns an exit code. The storage part has `todo_path()`, `load()` and `save(data)` and a `TodoError` exception. The command part has `cmd_add`, `cmd_list`, `cmd_done` and `cmd_remove`. The script ends with `if __name__ == "__main__": sys.exit(main())`.

- Rejected: a `todo/` package with separate modules. It is more structure than four commands need, and the requirement is `python todo.py <command>`.

### File format: an object with a `next_id` counter

```json
{"next_id": 4, "items": [{"id": 1, "text": "buy milk", "done": false}]}
```

`add` uses `next_id` as the new item's ID and then increments it. `remove` deletes the item but never lowers `next_id`. So a new ID is always the highest ID ever given plus one (D1). Items stay in the order they were added, which is ID order. A missing file loads as `{"next_id": 1, "items": []}`. The file is written as UTF-8 with `indent=2`.

- Rejected: a bare list of items, with the new ID computed as the highest current ID plus one. If the newest item is removed, its ID would be given out again, which breaks "IDs never change".
- Rejected: position in the list as the identifier (D1). Removing an item renumbers the others.

### Validating the loaded file

`load()` raises `TodoError` in three cases: the file is not valid JSON (`json.JSONDecodeError`), it is not UTF-8 (`UnicodeDecodeError`), or it does not have the expected shape. The expected shape is an object with an integer `next_id` and an `items` list of objects, each with an integer `id`, a string `text` and a boolean `done`. `main()` catches `TodoError`, prints `error: <message>` naming the file to stderr and returns 1. No save happens on that path, so the file stays byte-for-byte unchanged (D5).

- Rejected: treating an unreadable file as empty and overwriting it (D5). That would destroy the user's data without warning.

### Atomic save

`save()` does the following:

1. Creates a temporary file in the same directory as the target with `tempfile.mkstemp(dir=..., prefix=".todos-", suffix=".tmp")`.
2. Writes the JSON to it, flushes it and calls `os.fsync`.
3. Calls `os.replace(tmp, path)`.

If any step fails, `save()` removes the temporary file and re-raises the error. Keeping the temporary file in the same directory keeps `os.replace` on one filesystem, where it is atomic on POSIX and Windows. The file is created on the first write, because `os.replace` creates the target if it does not exist.

- Rejected: writing to the real file directly with `open(path, "w")`. A crash in the middle of the write would leave a truncated file.

### Where the file lives

`todo_path()` returns `os.environ["TODO_FILE"]` when that is set and not empty, and `todos.json` in the current working directory otherwise. The value is read on every run, which lets tests point it at a temporary directory.

### argparse with subcommands, with IDs parsed by the app

The parser uses `add_subparsers(dest="command")` and the subcommand is required (D6). For Python 3.8, the app checks for a missing command itself and calls `parser.error`, because `required=True` on subparsers behaves inconsistently on older versions.

- `add` takes `text` with `nargs="+"`. The words are joined with single spaces.
- `done` and `remove` take `id` as a string, not `type=int`. With `type=int`, argparse would reject `abc` with a usage error and exit code 2, but D2 says an invalid ID is silently ignored. The app converts the string itself with `parse_id(s)`, which returns the number, or `None` for anything that is not a whole number of at least 1.
- Unknown and invalid IDs are silently ignored (D2). When `parse_id` returns `None`, or the ID matches no item, `done` and `remove` print nothing to stdout or stderr, do not save, and exit with 0. Because nothing is saved, the file is not created when it was missing and is byte-for-byte unchanged when it exists.
- The file is loaded before the ID is looked at. So an invalid items file still fails with exit code 1 on `done` and `remove`, whatever the ID (D5 takes precedence over D2).
- Other usage errors, such as no command, an unknown command, `add` with no words, or `done` with no ID at all, keep argparse's standard usage message and exit code 2. A missing argument is a usage error, not an invalid ID, and argparse handles it for free.

- Rejected: hand-written parsing of `sys.argv` (D6). It would mean writing help and usage handling by hand.
- Rejected: printing an error to stderr and exiting with 1 for an unknown or invalid ID (the other D2 option). The user chose to ignore such IDs at the spec approval, which replaces this rule from the original request.
- Rejected: ignoring the ID but printing a note such as `No todo 42.` on stdout. "Silently" means no output, and a note would make the outcome look like an error to a script while still exiting with 0.

### Command output

| Command | stdout on success | Exit code |
|---|---|---|
| `add <text...>` | the new ID alone, for example `3` | 0 |
| `list` | one line per item, `<id> [ ] <text>` or `<id> [x] <text>`, in ID order; `No todos.` when empty | 0 |
| `done <id>` | `Marked <id> done.` | 0 |
| `remove <id>` | `Removed <id>.` | 0 |
| `done <id>` or `remove <id>` with an unknown or invalid ID | nothing, and nothing on stderr | 0 |
| any command with an invalid items file | nothing; `error: <message>` on stderr | 1 |

`done` on an item that is already done prints the same line, exits with 0 and does not write the file again (D3). `list` never writes the file, so listing with a missing file does not create it. `add` prints only the ID, so a script can capture it.

### Tests run the real CLI in a subprocess

Each test runs `[sys.executable, TODO_PY, ...]` with `subprocess.run`. `TODO_PY` is found from the test file's `__file__`. The environment is a copy of `os.environ` with `TODO_FILE` set to a path inside a `tempfile.TemporaryDirectory()` made in `setUp`. Each test file has its own small `run_todo(*args, env=None, cwd=None)` helper, so the two test files do not share a module and can be written in parallel. The default-path test runs with `TODO_FILE` removed from the environment and `cwd` set to the temporary directory. That way it checks that `todos.json` appears there and that the repo is never touched. `tests/` gets no `__init__.py`, because `discover tests` treats `tests/` as the top-level directory.

- Rejected: pytest (D7). It would need to be installed.
- Rejected: importing `todo` and calling `main()` in-process. It is faster, but it would not check the real exit codes and stderr of `python todo.py`.

## Risks / Trade-offs

- **Concurrent writers.** Two commands running at once can each load, change and save, and the last save wins. This is acceptable for a single-user CLI and is listed as a non-goal.
- **Typos in IDs go unnoticed (D2).** `done 12` when the user meant `done 21`, or `remove l` instead of `remove 1`, prints nothing and exits with 0, so neither the user nor a script learns that nothing happened. The user accepted this at the spec approval. `list` shows the real state, and the README says that unknown IDs are ignored.
- **Exit codes.** Only an invalid items file uses exit code 1. A missing command or `add` with no text exits with 2 from argparse. Every other case, including an ignored ID, exits with 0. This is consistent with argparse conventions, and the README says so.
- **Leftover temporary file.** If the process is killed between `mkstemp` and `os.replace`, a `.todos-*.tmp` file can be left next to the real file. The real file is still whole, which is the point of the atomic save.
- **Python 3.8 floor.** The code must avoid 3.9+ syntax and APIs: no `list[int]` annotations at runtime, no `str.removeprefix` and no `match`. The checks cannot run Python, so the implementer must run the suite locally.
- **Checks cannot run Python.** Sophia's check commands do not include `python`, so the task checks only confirm that the files exist and contain key markers. Each task's brief says "done" includes `python -m unittest discover tests` passing when the implementer runs it.
