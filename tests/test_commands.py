"""Tests for the todo.py commands and ID rules.

Each test runs the real CLI, ``todo.main(...)``, in-process with
``TODO_FILE`` pointing at a file inside a fresh temporary directory, so the
repository's own files are never touched.
"""

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import todo

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODO_PY = os.path.join(REPO_ROOT, "todo.py")


class CommandTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmpdir = self._tmp.name
        self.todo_file = os.path.join(self.tmpdir, "todos.json")
        self.env = dict(os.environ)
        self.env["TODO_FILE"] = self.todo_file

    def run_todo(self, *args, env=None, cwd=None):
        """Run ``todo.main(args)`` in-process and return a CompletedProcess."""
        env = self.env if env is None else env
        cwd = self.tmpdir if cwd is None else cwd
        out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", newline="\n")
        err = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", newline="\n")
        old_out, old_err, old_cwd = sys.stdout, sys.stderr, os.getcwd()
        try:
            with mock.patch.dict(os.environ, env, clear=True):
                os.chdir(cwd)
                sys.stdout, sys.stderr = out, err
                try:
                    code = todo.main(list(args))
                except SystemExit as exc:
                    code = exc.code
                if code is None:
                    code = 0
                out.flush()
                err.flush()
        finally:
            sys.stdout, sys.stderr = old_out, old_err
            os.chdir(old_cwd)
        stdout = out.buffer.getvalue().decode("utf-8")
        stderr = err.buffer.getvalue().decode("utf-8")
        return subprocess.CompletedProcess(list(args), code, stdout, stderr)

    def run_ok(self, *args):
        """Run a command, check it exits with 0 and nothing on stderr."""
        result = self.run_todo(*args)
        self.assertEqual(
            result.returncode,
            0,
            "todo {} failed: stdout={!r} stderr={!r}".format(
                " ".join(args), result.stdout, result.stderr
            ),
        )
        self.assertEqual(result.stderr, "")
        return result

    def add(self, *words):
        """Add an item and return its ID as an int."""
        return int(self.run_ok("add", *words).stdout.strip())

    def read_data(self):
        with open(self.todo_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def read_bytes(self):
        with open(self.todo_file, "rb") as f:
            return f.read()

    def list_lines(self):
        return self.run_ok("list").stdout.splitlines()


class AddTests(CommandTestCase):
    def test_add_prints_only_the_new_id(self):
        result = self.run_ok("add", "buy", "milk")
        self.assertEqual(result.stdout, "1\n")

    def test_add_joins_words_with_single_spaces(self):
        self.add("buy", "milk", "and", "eggs")
        data = self.read_data()
        self.assertEqual(
            data["items"], [{"id": 1, "text": "buy milk and eggs", "done": False}]
        )

    def test_add_quoted_text_is_kept(self):
        self.add("call mum")
        self.assertEqual(self.list_lines(), ["1 [ ] call mum"])

    def test_add_gives_increasing_ids(self):
        self.assertEqual(self.add("one"), 1)
        self.assertEqual(self.add("two"), 2)
        self.assertEqual(self.add("three"), 3)

    def test_add_creates_the_file_in_todo_file(self):
        self.assertFalse(os.path.exists(self.todo_file))
        self.add("first")
        self.assertTrue(os.path.exists(self.todo_file))


class ListTests(CommandTestCase):
    def test_list_with_no_file_prints_no_todos(self):
        result = self.run_ok("list")
        self.assertEqual(result.stdout, "No todos.\n")
        self.assertFalse(os.path.exists(self.todo_file))

    def test_list_after_removing_everything_prints_no_todos(self):
        self.add("only")
        self.run_ok("remove", "1")
        self.assertEqual(self.run_ok("list").stdout, "No todos.\n")

    def test_list_shows_open_and_done_items(self):
        self.add("buy", "milk")
        self.add("walk", "dog")
        self.add("read")
        self.run_ok("done", "2")
        self.assertEqual(
            self.list_lines(),
            ["1 [ ] buy milk", "2 [x] walk dog", "3 [ ] read"],
        )

    def test_list_does_not_write_the_file(self):
        self.add("item")
        before = self.read_bytes()
        mtime = os.stat(self.todo_file).st_mtime_ns
        self.run_ok("list")
        self.assertEqual(self.read_bytes(), before)
        self.assertEqual(os.stat(self.todo_file).st_mtime_ns, mtime)

    def test_list_shows_line_breaks_in_text_as_escapes(self):
        self.add("first\nsecond line")
        self.add("tab\there", "cr\rend")
        self.add("after")
        # The text is stored as given...
        self.assertEqual(self.read_data()["items"][0]["text"], "first\nsecond line")
        # ...but each item stays on one line of output.
        self.assertEqual(
            self.list_lines(),
            [
                "1 [ ] first\\nsecond line",
                "2 [ ] tab\\there cr\\rend",
                "3 [ ] after",
            ],
        )

    def test_list_shows_unicode_line_separators_as_escapes(self):
        self.add("a b\x85c")
        self.assertEqual(self.list_lines(), ["1 [ ] a\\u2028b\\x85c"])

    def test_list_keeps_ordinary_unicode_text(self):
        env = dict(self.env, PYTHONIOENCODING="utf-8")
        self.assertEqual(self.run_todo("add", "café ☕", env=env).returncode, 0)
        result = self.run_todo("list", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "1 [ ] café ☕\n")

    def test_list_shows_lone_surrogate_as_escape(self):
        with open(self.todo_file, "w", encoding="ascii") as f:
            f.write(
                '{"next_id": 2, "items": '
                '[{"id": 1, "text": "bad \\ud800 char", "done": false}]}'
            )
        # A UTF-8 terminal cannot encode a lone surrogate.
        env = dict(self.env, PYTHONIOENCODING="utf-8")
        result = self.run_todo("list", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout, "1 [ ] bad \\ud800 char\n")


class DoneTests(CommandTestCase):
    def test_done_marks_item_done(self):
        self.add("a")
        self.add("b")
        result = self.run_ok("done", "1")
        self.assertEqual(result.stdout, "Marked 1 done.\n")
        items = {item["id"]: item["done"] for item in self.read_data()["items"]}
        self.assertEqual(items, {1: True, 2: False})

    def test_done_twice_succeeds_and_changes_nothing(self):
        self.add("a")
        self.run_ok("done", "1")
        before = self.read_bytes()
        result = self.run_ok("done", "1")
        self.assertEqual(result.stdout, "Marked 1 done.\n")
        self.assertEqual(self.read_bytes(), before)
        self.assertEqual(self.list_lines(), ["1 [x] a"])


class RemoveTests(CommandTestCase):
    def test_remove_deletes_item(self):
        self.add("a")
        self.add("b")
        result = self.run_ok("remove", "1")
        self.assertEqual(result.stdout, "Removed 1.\n")
        self.assertEqual(self.list_lines(), ["2 [ ] b"])
        self.assertEqual([item["id"] for item in self.read_data()["items"]], [2])

    def test_remove_done_item(self):
        self.add("a")
        self.run_ok("done", "1")
        self.run_ok("remove", "1")
        self.assertEqual(self.run_ok("list").stdout, "No todos.\n")


class IdRuleTests(CommandTestCase):
    def test_removing_middle_item_keeps_other_ids(self):
        self.add("one")
        self.add("two")
        self.add("three")
        self.run_ok("remove", "2")
        self.assertEqual(self.list_lines(), ["1 [ ] one", "3 [ ] three"])
        # The remaining IDs still address the same items.
        self.run_ok("done", "3")
        self.assertEqual(self.list_lines(), ["1 [ ] one", "3 [x] three"])

    def test_removing_newest_then_adding_does_not_reuse_id(self):
        self.add("one")
        self.add("two")
        self.run_ok("remove", "2")
        self.assertEqual(self.add("three"), 3)
        self.assertEqual(self.list_lines(), ["1 [ ] one", "3 [ ] three"])

    def test_removing_all_then_adding_does_not_reuse_ids(self):
        self.add("one")
        self.add("two")
        self.run_ok("remove", "1")
        self.run_ok("remove", "2")
        self.assertEqual(self.add("three"), 3)


class IgnoredIdTests(CommandTestCase):
    """Unknown or invalid IDs are silently ignored (decision D2)."""

    IGNORED_IDS = ["42", "abc", "0"]

    def assert_silently_ignored(self, *args):
        result = self.run_todo(*args)
        self.assertEqual(result.returncode, 0, args)
        self.assertEqual(result.stdout, "", args)
        self.assertEqual(result.stderr, "", args)

    def test_done_and_remove_ignore_bad_ids_with_existing_file(self):
        self.add("one")
        self.add("two")
        self.run_ok("done", "2")
        before = self.read_bytes()
        for command in ("done", "remove"):
            for bad_id in self.IGNORED_IDS:
                with self.subTest(command=command, id=bad_id):
                    self.assert_silently_ignored(command, bad_id)
                    self.assertEqual(self.read_bytes(), before)
        self.assertEqual(self.list_lines(), ["1 [ ] one", "2 [x] two"])

    def test_done_and_remove_ignore_bad_ids_with_no_file(self):
        for command in ("done", "remove"):
            for bad_id in self.IGNORED_IDS + ["7"]:
                with self.subTest(command=command, id=bad_id):
                    self.assert_silently_ignored(command, bad_id)
                    self.assertFalse(os.path.exists(self.todo_file))

    def test_done_7_with_no_file_does_not_create_it(self):
        self.assert_silently_ignored("done", "7")
        self.assertFalse(os.path.exists(self.todo_file))
        self.assertEqual(os.listdir(self.tmpdir), [])

    def test_removed_id_is_ignored_afterwards(self):
        self.add("one")
        self.run_ok("remove", "1")
        before = self.read_bytes()
        self.assert_silently_ignored("done", "1")
        self.assert_silently_ignored("remove", "1")
        self.assertEqual(self.read_bytes(), before)


class ExitCodeTests(CommandTestCase):
    def test_every_successful_command_exits_with_zero(self):
        steps = [
            ("list",),
            ("add", "first"),
            ("add", "second", "item"),
            ("list",),
            ("done", "1"),
            ("done", "1"),
            ("list",),
            ("remove", "2"),
            ("list",),
        ]
        for args in steps:
            with self.subTest(args=args):
                result = self.run_todo(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, "")

    def test_todo_file_override_is_used(self):
        other = os.path.join(self.tmpdir, "elsewhere.json")
        env = dict(self.env)
        env["TODO_FILE"] = other
        result = self.run_todo("add", "x", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(os.path.exists(other))
        self.assertFalse(os.path.exists(self.todo_file))


class EntryPointTests(CommandTestCase):
    def test_script_runs_as_a_subprocess(self):
        for args, expected in ((["add", "x"], "1\n"), (["list"], "1 [ ] x\n")):
            result = subprocess.run(
                [sys.executable, TODO_PY] + args,
                capture_output=True,
                text=True,
                env=self.env,
                cwd=self.tmpdir,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, expected)


if __name__ == "__main__":
    unittest.main()
