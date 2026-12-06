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


# Due-date tests use only the fixed dates below, never today's date, so they
# give the same result whatever day or time they run (decision D6). The
# due-today boundary is tested through todo.is_overdue in test_storage.py.
PAST = "2000-01-01"
FUTURE = "2999-12-31"


class AddDueTests(CommandTestCase):
    def test_add_with_due_stores_the_date(self):
        result = self.run_ok("add", "pay", "rent", "--due", "2999-12-31")
        self.assertEqual(result.stdout, "1\n")
        self.assertEqual(
            self.read_data()["items"],
            [{"id": 1, "text": "pay rent", "done": False, "due": "2999-12-31"}],
        )

    def test_add_with_due_first_and_past_date_is_accepted(self):
        result = self.run_ok("add", "--due", "2000-01-01", "file", "taxes")
        self.assertEqual(result.stdout, "1\n")
        self.assertEqual(
            self.read_data()["items"],
            [{"id": 1, "text": "file taxes", "done": False, "due": "2000-01-01"}],
        )

    def test_add_without_due_has_no_due_key(self):
        self.add("buy", "milk")
        items = self.read_data()["items"]
        self.assertEqual(items, [{"id": 1, "text": "buy milk", "done": False}])
        self.assertNotIn("due", items[0])


class RejectedDueTests(CommandTestCase):
    """A --due value that is not an exact YYYY-MM-DD date is a usage error."""

    BAD_DUES = [
        "2026-02-30",
        "2026-1-5",
        "20261206",
        "2026-12-06T00:00",
        " 2026-12-06",
        "2026-12-06\n",
        "2026-13-01",
        "0000-01-01",
        "tomorrow",
        "",
    ]

    def assert_usage_error(self, value):
        result = self.run_todo("add", "pay", "rent", "--due", value)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertNotEqual(result.stderr.strip(), "")
        self.assertEqual(result.stdout, "")

    def test_bad_due_with_existing_file_leaves_it_unchanged(self):
        self.add("first", "--due", FUTURE)
        before = self.read_bytes()
        for value in self.BAD_DUES:
            with self.subTest(due=value):
                self.assert_usage_error(value)
                self.assertEqual(self.read_bytes(), before)

    def test_bad_due_with_no_file_does_not_create_it(self):
        for value in self.BAD_DUES:
            with self.subTest(due=value):
                self.assert_usage_error(value)
                self.assertFalse(os.path.exists(self.todo_file))
                self.assertEqual(os.listdir(self.tmpdir), [])


def reverse_stored_items(test):
    """Reverse the ``items`` array in the test's file, keeping every item.

    The app appends new items, so they are stored in ascending ID order.
    Reversing them shows that ``list`` sorts by ID rather than relying on
    the stored order.
    """
    data = test.read_data()
    data["items"].reverse()
    with open(test.todo_file, "w", encoding="utf-8") as f:
        json.dump(data, f)
    ids = [item["id"] for item in test.read_data()["items"]]
    test.assertEqual(ids, sorted(ids, reverse=True))


class ListDueTests(CommandTestCase):
    def test_item_without_due_prints_as_before(self):
        self.add("read")
        self.assertEqual(self.list_lines(), ["1 [ ] read"])

    def test_future_due_date(self):
        self.add("pay", "rent", "--due", FUTURE)
        self.assertEqual(self.list_lines(), ["1 [ ] pay rent (due 2999-12-31)"])

    def test_past_due_date_on_open_item_is_overdue(self):
        self.add("file", "taxes", "--due", PAST)
        self.assertEqual(
            self.list_lines(), ["1 [ ] file taxes (due 2000-01-01, OVERDUE)"]
        )

    def test_past_due_date_on_done_item_is_not_overdue(self):
        self.add("file", "taxes", "--due", PAST)
        self.run_ok("done", "1")
        self.assertEqual(self.list_lines(), ["1 [x] file taxes (due 2000-01-01)"])

    def test_mixed_items_in_id_order(self):
        self.add("read")
        self.add("pay", "rent", "--due", FUTURE)
        self.add("file", "taxes", "--due", PAST)
        self.add("old", "task", "--due", PAST)
        self.run_ok("done", "4")
        reverse_stored_items(self)
        self.assertEqual(
            self.list_lines(),
            [
                "1 [ ] read",
                "2 [ ] pay rent (due 2999-12-31)",
                "3 [ ] file taxes (due 2000-01-01, OVERDUE)",
                "4 [x] old task (due 2000-01-01)",
            ],
        )

    def test_empty_list_still_prints_no_todos(self):
        self.assertEqual(self.run_ok("list").stdout, "No todos.\n")


class ListOverdueTests(CommandTestCase):
    def assert_list_overdue_does_not_write(self, expected_stdout):
        before = self.read_bytes()
        mtime = os.stat(self.todo_file).st_mtime_ns
        result = self.run_ok("list", "--overdue")
        self.assertEqual(result.stdout, expected_stdout)
        self.assertEqual(self.read_bytes(), before)
        self.assertEqual(os.stat(self.todo_file).st_mtime_ns, mtime)

    def test_prints_only_open_past_due_items_in_id_order(self):
        self.add("first", "late", "--due", PAST)
        self.add("read")
        self.add("pay", "rent", "--due", FUTURE)
        self.add("done", "late", "--due", PAST)
        self.add("second", "late", "--due", PAST)
        self.run_ok("done", "4")
        reverse_stored_items(self)
        self.assert_list_overdue_does_not_write(
            "1 [ ] first late (due 2000-01-01, OVERDUE)\n"
            "5 [ ] second late (due 2000-01-01, OVERDUE)\n"
        )

    def test_items_but_none_overdue(self):
        self.add("read")
        self.add("pay", "rent", "--due", FUTURE)
        self.add("done", "late", "--due", PAST)
        self.run_ok("done", "3")
        self.assert_list_overdue_does_not_write("No overdue todos.\n")

    def test_empty_list_after_removing_everything(self):
        self.add("late", "--due", PAST)
        self.run_ok("remove", "1")
        self.assert_list_overdue_does_not_write("No overdue todos.\n")

    def test_no_file_prints_no_overdue_todos(self):
        result = self.run_ok("list", "--overdue")
        self.assertEqual(result.stdout, "No overdue todos.\n")
        self.assertFalse(os.path.exists(self.todo_file))
        self.assertEqual(os.listdir(self.tmpdir), [])


class DoneRemoveKeepDueTests(CommandTestCase):
    def test_done_keeps_due_date(self):
        self.add("file", "taxes", "--due", PAST)
        self.run_ok("done", "1")
        self.assertEqual(
            self.read_data()["items"],
            [{"id": 1, "text": "file taxes", "done": True, "due": "2000-01-01"}],
        )
        self.assertEqual(self.list_lines(), ["1 [x] file taxes (due 2000-01-01)"])

    def test_remove_keeps_other_items_due_dates(self):
        self.add("first", "--due", PAST)
        self.add("pay", "rent", "--due", FUTURE)
        self.add("read")
        self.run_ok("remove", "1")
        self.assertEqual(
            self.read_data()["items"],
            [
                {"id": 2, "text": "pay rent", "done": False, "due": "2999-12-31"},
                {"id": 3, "text": "read", "done": False},
            ],
        )
        self.assertEqual(
            self.list_lines(), ["2 [ ] pay rent (due 2999-12-31)", "3 [ ] read"]
        )


if __name__ == "__main__":
    unittest.main()
