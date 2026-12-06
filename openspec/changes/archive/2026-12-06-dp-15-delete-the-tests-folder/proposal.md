# Proposal

## Why

The test suite is slow. Almost every test runs the CLI as a new process (`subprocess.run([sys.executable, "todo.py", ...])`), and many tests start several processes, so most of the run time goes to starting Python interpreters. The item first asked to delete the `tests/` folder, but the user then asked to keep every test and make the slow ones faster, for example by running the CLI in-process instead of through a subprocess. This change does that. The change id still says "delete the tests folder", but nothing is deleted.

`todo.main(argv)` already takes the argument list and returns the exit code, and `todo_path()` reads `TODO_FILE` and the working directory each time it is called. So the tests can call `todo.main` directly, with the environment, working directory and standard streams swapped for the duration of the call, and check the same things they check today.

## What Changes

- In `tests/test_commands.py` and `tests/test_storage.py`, the `run_todo` helper calls `todo.main(list(args))` in the test process instead of starting `python todo.py`. While the call runs, the helper:
  - sets `os.environ` to the test's environment (the `env` argument when given, otherwise `self.env`) with `mock.patch.dict(os.environ, env, clear=True)`, and restores it afterwards;
  - changes the working directory to the test's temporary directory (or the `cwd` argument when given) and changes it back afterwards, even when the call raises;
  - replaces `sys.stdout` and `sys.stderr` with text streams that encode as UTF-8 with strict errors (for example `io.TextIOWrapper(io.BytesIO(), encoding="utf-8")`), so output is encoded the way a UTF-8 terminal would encode it, and restores them afterwards;
  - turns a `SystemExit` raised by `argparse` into the exit code it carries;
  - returns an object with `returncode`, `stdout` and `stderr` (for example `subprocess.CompletedProcess(args, code, out, err)`), so the existing assertions stay unchanged.
- The two tests in `tests/test_commands.py` that call `subprocess.run` directly (`test_list_keeps_ordinary_unicode_text` and `test_list_shows_lone_surrogate_as_escape`) use the in-process helper instead and keep their assertions.
- Every existing test stays, with the same name and the same assertions. No test is removed or skipped.
- One new test in `tests/test_commands.py` still runs `python todo.py` as a subprocess, so the script entry point (`sys.exit(main())`) and its exit code stay covered.
- `todo.py`, `README.md` and every other file stay unchanged. The README's test command, `python -m unittest discover tests`, still runs the suite.

## Impact

- Affected files: `tests/test_commands.py` and `tests/test_storage.py`.
- The suite runs much faster: apart from the one entry-point test, it no longer starts a Python process per command call.
- Coverage stays the same: every test keeps its checks of stdout, stderr, exit code and file contents. The new subprocess test covers what in-process calls cannot: the `if __name__ == "__main__"` entry point.
- In-process calls share the test process, so the helper must restore the environment, working directory and standard streams after each call; otherwise one test could leak state into the next or write `todos.json` into the repo.
- The main spec `openspec/specs/todo-tests-and-docs/spec.md` still holds: the suite stays in `tests/`, uses only the standard library, runs with `python -m unittest discover tests`, and never touches the repo's files. No spec delta is needed.
