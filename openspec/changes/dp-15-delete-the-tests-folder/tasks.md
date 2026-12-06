# Tasks

## 1. Run the CLI in-process in the tests

- [ ] 1.1 Run the command tests in-process `grep -n todo.main tests/test_commands.py` `git diff --exit-code -- todo.py README.md`
  <!-- sophia: files=tests/test_commands.py role=implementer est=45 -->
  Rewrite `CommandTestCase.run_todo` in `tests/test_commands.py` to call `todo.main(list(args))` in the test process instead of `subprocess.run([sys.executable, TODO_PY, ...])`. Add `import todo` (the suite runs from the repo root, as `tests/test_storage.py` already relies on). While the call runs, the helper:
  - sets the environment to `env` (or `self.env` when `env` is None) with `mock.patch.dict(os.environ, env, clear=True)`;
  - changes the working directory to `cwd` (or `self.tmpdir` when `cwd` is None) and changes it back in a `finally`;
  - swaps `sys.stdout` and `sys.stderr` for `io.TextIOWrapper(io.BytesIO(), encoding="utf-8")` streams (strict errors, like a UTF-8 terminal), flushes them after the call, decodes their bytes as UTF-8, and restores the real streams in a `finally`;
  - catches `SystemExit` and uses its code as the exit code (`None` counts as 0);
  - returns `subprocess.CompletedProcess(args, returncode, stdout, stderr)`, so `run_ok`, `add`, `list_lines` and every assertion stay unchanged.
  Change `test_list_keeps_ordinary_unicode_text` and `test_list_shows_lone_surrogate_as_escape` to use `self.run_todo` instead of calling `subprocess.run` themselves; keep their assertions (the output `1 [ ] café ☕\n`, and `1 [ ] bad \\ud800 char\n` with empty stderr).
  Keep every test, its name and its assertions. Add one test, for example `EntryPointTests.test_script_runs_as_a_subprocess`, that runs `python todo.py add x` and then `python todo.py list` with `subprocess.run`, `sys.executable` and `TODO_FILE` in the temporary directory, and checks exit code 0 and the outputs `1\n` and `1 [ ] x\n`. This is the only test that may start a subprocess.
  Do not change `todo.py` or `README.md`.
  Done when `python3 -m unittest discover tests` passes from the repo root with at least one more test than before, no `todos.json` is left in the repo, and the command tests take well under a second.
- [ ] 1.2 Run the storage tests in-process `grep -n todo.main tests/test_storage.py` `git diff --exit-code -- todo.py README.md`
  <!-- sophia: files=tests/test_storage.py role=implementer est=30 -->
  Rewrite `StorageTests.run_todo` in `tests/test_storage.py` the same way as task 1.1: call `todo.main(list(args))` in the test process with `os.environ` set to `env` (or `self.env`) via `mock.patch.dict(os.environ, env, clear=True)`, the working directory changed to `self.directory` and restored in a `finally`, `sys.stdout` and `sys.stderr` swapped for `io.TextIOWrapper(io.BytesIO(), encoding="utf-8")` streams and restored in a `finally`, `SystemExit` turned into its exit code, and a `subprocess.CompletedProcess(args, returncode, stdout, stderr)` returned. Keep the helper in this file; do not import it from `tests/test_commands.py` (the two tasks run at the same time).
  `test_default_path` removes `TODO_FILE` from the environment it passes, so with `clear=True` `todo_path()` must fall back to `todos.json` in the temporary working directory; the test must still find `todos.json` there and none must appear in the repo.
  The invalid-file and inconsistent-ID tests must still see exit code 1, empty stdout, the file path in stderr and the file left byte-for-byte unchanged.
  Keep every test, its name and its assertions; `test_interrupted_save_preserves_original_and_removes_temp_file` already runs in-process and stays as it is. Remove the `TODO_PY` constant or the `sys` import only if nothing uses them any more. This file starts no subprocess afterwards.
  Do not change `todo.py` or `README.md`.
  Done when `python3 -m unittest discover tests` passes from the repo root with the same storage tests as before and no `todos.json` is left in the repo.
