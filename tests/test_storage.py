import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import todo


class StorageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.path = self.directory / "items.json"
        self.env = dict(os.environ, TODO_FILE=str(self.path))

    def run_todo(self, *args, env=None):
        stdout = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", newline="\n")
        stderr = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", newline="\n")
        old_cwd = os.getcwd()
        old_out, old_err = sys.stdout, sys.stderr
        env = self.env if env is None else env
        try:
            os.chdir(self.directory)
            sys.stdout, sys.stderr = stdout, stderr
            with mock.patch.dict(os.environ, env, clear=True):
                try:
                    code = todo.main(list(args))
                except SystemExit as exit:
                    code = exit.code
                    if code is None:
                        code = 0
                    elif not isinstance(code, int):
                        print(code, file=sys.stderr)
                        code = 1
            stdout.flush()
            stderr.flush()
            out = stdout.buffer.getvalue().decode("utf-8")
            err = stderr.buffer.getvalue().decode("utf-8")
        finally:
            sys.stdout, sys.stderr = old_out, old_err
            os.chdir(old_cwd)
        return subprocess.CompletedProcess(args, code, out, err)

    def test_todo_file_override(self):
        result = self.run_todo("add", "buy", "milk")
        self.assertEqual(result.returncode, 0, result.stderr)
        stored = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(stored["items"], [{"id": 1, "text": "buy milk", "done": False}])
        self.assertFalse((self.directory / "todos.json").exists())

    def test_default_path(self):
        env = self.env.copy()
        del env["TODO_FILE"]
        result = self.run_todo("add", "walk", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.directory / "todos.json").is_file())

    def test_missing_file_created_on_first_write(self):
        result = self.run_todo("list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "No todos.\n")
        self.assertFalse(self.path.exists())

        result = self.run_todo("add", "walk")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.path.is_file())

    def test_invalid_files_are_reported_and_preserved(self):
        commands = [("add", "walk"), ("list",), ("done", "1"), ("remove", "1")]
        for content in (b"{not json", b"[]"):
            for command in commands:
                with self.subTest(content=content, command=command):
                    self.path.write_bytes(content)
                    result = self.run_todo(*command)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(str(self.path), result.stderr)
                    self.assertEqual(self.path.read_bytes(), content)

    def test_inconsistent_ids_are_reported_and_preserved(self):
        commands = [("add", "walk"), ("list",), ("done", "1"), ("remove", "1")]
        item = '{{"id": {}, "text": "walk", "done": false}}'
        contents = {
            "next_id not above stored id": '{{"next_id": 1, "items": [{}]}}'.format(
                item.format(1)
            ),
            "next_id below stored id": '{{"next_id": 2, "items": [{}]}}'.format(
                item.format(5)
            ),
            "duplicate ids": '{{"next_id": 3, "items": [{}, {}]}}'.format(
                item.format(1), item.format(1)
            ),
            "zero id": '{{"next_id": 2, "items": [{}]}}'.format(item.format(0)),
            "negative id": '{{"next_id": 2, "items": [{}]}}'.format(item.format(-1)),
            "zero next_id": '{"next_id": 0, "items": []}',
            "negative next_id": '{"next_id": -3, "items": []}',
        }
        for name, text in contents.items():
            content = text.encode("utf-8")
            json.loads(content)  # valid JSON; only the values are inconsistent
            for command in commands:
                with self.subTest(case=name, command=command):
                    self.path.write_bytes(content)
                    result = self.run_todo(*command)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(str(self.path), result.stderr)
                    self.assertEqual(self.path.read_bytes(), content)

    def test_consistent_file_with_id_gaps_is_accepted(self):
        content = (
            b'{"next_id": 9, "items": ['
            b'{"id": 2, "text": "a", "done": false}, '
            b'{"id": 5, "text": "b", "done": true}]}'
        )
        self.path.write_bytes(content)
        result = self.run_todo("add", "c")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "9\n")

    def test_successful_save_leaves_only_items_file(self):
        result = self.run_todo("add", "walk")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(self.directory.iterdir()), [self.path])

    def test_interrupted_save_preserves_original_and_removes_temp_file(self):
        original = b'{"next_id": 1, "items": []}\n'
        self.path.write_bytes(original)
        updated = {"next_id": 2, "items": [{"id": 1, "text": "walk", "done": False}]}
        with mock.patch.dict(os.environ, TODO_FILE=str(self.path)):
            with mock.patch.object(todo.os, "replace", side_effect=OSError("interrupted")):
                with self.assertRaisesRegex(OSError, "interrupted"):
                    todo.save(updated)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(list(self.directory.iterdir()), [self.path])
