# Tasks

## 1. The todo app

- [ ] 1.1 Add the storage layer of todo.py `test -f todo.py` `grep -q os.replace todo.py` `grep -q TODO_FILE todo.py` `grep -q next_id todo.py`
  <!-- sophia: files=todo.py role=implementer est=35 -->
  Create `todo.py` at the repo root with the storage part from design.md. Use only the standard library and stay compatible with Python 3.8: no `list[int]` annotations at runtime, no `match` and no `removeprefix`.
  - Add a `TodoError` exception.
  - Add `todo_path()`, which returns `TODO_FILE` when it is set and not empty, and `todos.json` in the current directory otherwise.
  - Add `load()`. A missing file returns `{"next_id": 1, "items": []}`. Invalid JSON, a file that is not UTF-8, or a wrong shape raises `TodoError` with a message that names the file. The expected shape is an object with an integer `next_id` and an `items` list, where each item has an integer `id`, a string `text` and a boolean `done`.
  - Add `save(data)`. It calls `tempfile.mkstemp` in the target's directory, writes UTF-8 JSON with `indent=2`, flushes, calls `os.fsync` and then `os.replace`. On any error it removes the temporary file and re-raises.
  - Add a placeholder `main(argv=None)` and the `if __name__ == "__main__": sys.exit(main())` guard, which task 1.2 fills in.

  Done when a quick manual run shows the following, with `TODO_FILE` pointing into a temporary directory:
  - `load()` on a missing file gives the empty structure.
  - `save()` followed by `load()` gives the same data back.
  - `save()` leaves no `.tmp` file in the directory.
  - `load()` on `{not json` raises `TodoError` and leaves the file unchanged.
  Builds: Items are stored in todos.json or the TODO_FILE path; A missing file is an empty list; An invalid file is reported and left unchanged; Saves replace the file atomically
- [ ] 1.2 Add the commands and argparse CLI to todo.py `grep -q argparse todo.py` `grep -q add_subparsers todo.py` `grep -q No.todos todo.py` `grep -q parse_id todo.py`
  <!-- sophia: depends=1.1 files=todo.py role=implementer est=45 -->
  Fill in `main(argv=None)` so that it returns an exit code, following design.md "argparse with subcommands, with IDs parsed by the app" and "Command output".
  - Use argparse subcommands `add` (with `text` as `nargs="+"`), `list`, `done <id>` and `remove <id>`. Take `id` as a string.
  - If no command is given, call `parser.error`.
  - Load the file before looking at the ID, so an invalid items file still fails with exit code 1 on `done` and `remove`.
  - `parse_id` returns the number for a whole number of at least 1, and `None` for anything else.
  - Silently ignore an unknown or invalid ID (D2): when `parse_id` returns `None` or no item has that ID, `done` and `remove` print nothing to stdout or stderr, do not save and return 0. The file is not created when it was missing.
  - `add` prints only the new ID, uses `next_id` and increments it. `remove` never lowers `next_id`.
  - `list` prints `<id> [ ] <text>` or `<id> [x] <text>` in ID order, or `No todos.` when empty. It never writes the file.
  - `done` on an item that is already done prints `Marked <id> done.`, returns 0 and does not write the file.
  - `remove` prints `Removed <id>.`.
  - Catch `TodoError` in `main`, print `error: <message>` to stderr and return 1.

  Done when every scenario in specs/todo-commands works by hand with `TODO_FILE` pointing into a temporary directory, and `python todo.py --help` lists the four commands.
  Builds: The app uses argparse and the standard library only; Add saves a new item and prints its ID; List prints every item with its state; Done marks an item done; Remove deletes an item; IDs never change; Unknown or non-numeric IDs are silently ignored

## 2. Tests

- [ ] 2.1 Add the command tests `test -f tests/test_commands.py` `grep -q unittest tests/test_commands.py` `grep -q TODO_FILE tests/test_commands.py`
  <!-- sophia: depends=1.2 files=tests/test_commands.py role=implementer est=45 -->
  Write `tests/test_commands.py`, a self-contained unittest file. Do not add `tests/__init__.py` or a shared helper module, because task 2.2 writes the other test file in parallel.
  - In `setUp`, create a `tempfile.TemporaryDirectory()` and build an env with `TODO_FILE` pointing inside it.
  - Add a `run_todo(*args)` helper that runs `[sys.executable, <repo>/todo.py, *args]` with `subprocess.run(..., capture_output=True, text=True)`. Find the repo root from `__file__`.

  Cover these cases:
  - `add` joins words and prints the ID.
  - `list` output with both `[ ]` and `[x]` items, and `No todos.` when empty.
  - `done` marks an item done, and `done` twice succeeds and changes nothing.
  - `remove` deletes an item.
  - Removing a middle item keeps the other IDs.
  - Removing the newest item and then adding gives the next ID, not a reused one.
  - An unknown ID (`42`) and invalid IDs (`abc`, `0`) for both `done` and `remove` are silently ignored: exit code 0, empty stdout, empty stderr and file bytes unchanged.
  - `done 7` with no items file exits with 0, prints nothing and does not create the file.
  - Every successful command exits with 0.

  Done when `python -m unittest discover tests` passes from the repo root and no `todos.json` appears in the repo.
  Builds: The unittest suite runs from the repo root; Tests cover the commands and the ID rules; Tests never touch the repo's files; IDs never change; Unknown or non-numeric IDs are silently ignored
- [ ] 2.2 Add the storage tests `test -f tests/test_storage.py` `grep -q unittest tests/test_storage.py` `grep -q TODO_FILE tests/test_storage.py`
  <!-- sophia: depends=1.2 files=tests/test_storage.py role=implementer est=40 -->
  Write `tests/test_storage.py`, a self-contained unittest file with its own `run_todo` helper. Like task 2.1, it uses a temporary directory and a subprocess with `sys.executable`. Do not add `tests/__init__.py`.

  Cover these cases:
  - The `TODO_FILE` override: the item lands in the named file, and no `todos.json` appears in the working directory.
  - The default path: run with `TODO_FILE` removed from the env and `cwd` set to the temporary directory, and `todos.json` is created there.
  - A missing file: `list` prints `No todos.` with exit code 0 and does not create the file, and the first `add` creates the file.
  - An invalid file: write `{not json`, then `add`, `list`, `done 1` and `remove 1` each exit with 1 with a message on stderr, and the file bytes are unchanged. Repeat with valid JSON of the wrong shape, such as `[]`.
  - An atomic save: after `add` into an empty directory, the directory holds only the items file.
  - An interrupted save: import `todo`, patch `json.dump` or `os.replace` to raise, call `todo.save` with `unittest.mock`, and check that the original file is unchanged and no temporary file remains.

  Done when `python -m unittest discover tests` passes from the repo root.
  Builds: The unittest suite runs from the repo root; Tests cover the storage rules; Tests never touch the repo's files; Items are stored in todos.json or the TODO_FILE path; A missing file is an empty list; An invalid file is reported and left unchanged; Saves replace the file atomically

## 3. Documentation

- [ ] 3.1 Add the usage section to README.md `grep -q sophia-sandbox README.md` `grep -q Scratch.repo README.md` `grep -q TODO_FILE README.md` `grep -q unittest.discover.tests README.md` `grep -qi ignored README.md`
  <!-- sophia: files=README.md role=writer est=20 -->
  Keep the two existing lines of README.md exactly as they are and append a `## Todo app` section. The section covers:
  - The requirement of Python 3.8 or later, with nothing to install.
  - One example each for `python todo.py add buy some milk`, `list` (with sample output showing `[ ]` and `[x]`), `done 1` and `remove 1`.
  - That IDs never change and are never reused.
  - That `done` and `remove` silently ignore an unknown or invalid ID: nothing is printed, nothing changes and the exit code is 0. Use the word "ignored".
  - That an invalid items file exits with code 1, and usage errors such as a missing command exit with 2.
  - That items live in `todos.json` in the current directory unless `TODO_FILE` names another file, with an example `TODO_FILE=~/my-todos.json python todo.py list`.
  - That an invalid file is reported and never overwritten.
  - How to run the tests with `python -m unittest discover tests` from the repo root.

  The README describes behaviour from design.md, so this task does not need to wait for the code.
  Builds: README documents usage and tests
