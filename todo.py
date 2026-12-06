"""A small command-line todo app with JSON storage.

Run as ``python todo.py <command>``. Uses only the Python standard library
and supports Python 3.8 or later.

Items are stored in ``todos.json`` in the current directory, or in the file
named by the ``TODO_FILE`` environment variable when it is set and not empty.
The file holds an object such as::

    {"next_id": 4, "items": [
        {"id": 1, "text": "buy milk", "done": false, "due": "2026-12-31"}
    ]}

``next_id`` is the ID the next new item gets. It never goes down, so IDs are
never reused. An item added without a due date omits the ``due`` key.
A stored ``null`` also means the item has no due date.

``list`` shows each item's due date when present. It marks an open item
OVERDUE when its due date is strictly before today's local date. Items due
today and completed items are never overdue. Use ``list --overdue`` to
show only overdue items.
"""

import argparse
import datetime
import json
import math
import os
import re
import sys
import tempfile
import unicodedata

DEFAULT_FILE = "todos.json"

# Exactly YYYY-MM-DD with ASCII digits. Used with fullmatch, so a trailing
# newline or other extra text does not match.
_DUE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


class TodoError(Exception):
    """A problem with the items file that stops the command."""


# ---------------------------------------------------------------------------
# Storage
# ---------------------------------------------------------------------------


def todo_path():
    """Return the path of the items file.

    This is the value of ``TODO_FILE`` when it is set and not empty, and
    ``todos.json`` in the current working directory otherwise.
    """
    env = os.environ.get("TODO_FILE")
    if env:
        return env
    return os.path.join(os.getcwd(), DEFAULT_FILE)


def empty_data():
    """Return the structure for a list with no items."""
    return {"next_id": 1, "items": []}


def parse_due(text):
    """Return the ``datetime.date`` for a strict ``YYYY-MM-DD`` string.

    Returns None for anything else: a value that is not a string, a string
    not exactly of the form ``YYYY-MM-DD`` with ASCII digits, or a date that
    does not exist such as ``2026-02-30``. The regular expression is checked
    first because ``date.fromisoformat`` accepts other forms, such as
    ``20261206``, on Python 3.11 and later.
    """
    if not isinstance(text, str) or not _DUE_RE.fullmatch(text):
        return None
    try:
        return datetime.date.fromisoformat(text)
    except ValueError:
        return None


def is_overdue(item, today):
    """Return True when ``item`` is open and due before ``today``.

    ``today`` is a ``datetime.date``. An item due on ``today`` is not
    overdue, and a done item or one without a due date never is.
    """
    if item["done"]:
        return False
    due = parse_due(item.get("due"))
    return due is not None and due < today


def _is_int(value):
    # bool is a subclass of int, but true/false are not valid IDs.
    return isinstance(value, int) and not isinstance(value, bool)


def _check_shape(data, path):
    """Raise TodoError unless ``data`` has the expected file shape."""

    def bad(reason):
        return TodoError("{}: unexpected file contents: {}".format(path, reason))

    if not isinstance(data, dict):
        raise bad("expected a JSON object")
    next_id = data.get("next_id")
    if not _is_int(next_id) or next_id < 1:
        raise bad("'next_id' must be a positive integer")
    items = data.get("items")
    if not isinstance(items, list):
        raise bad("'items' must be a list")
    seen = set()
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            raise bad("item {} is not an object".format(index))
        item_id = item.get("id")
        if not _is_int(item_id) or item_id < 1:
            raise bad("item {} has no positive integer 'id'".format(index))
        if item_id in seen:
            raise bad("item {} repeats id {}".format(index, item_id))
        seen.add(item_id)
        if item_id >= next_id:
            # next_id is the highest ID ever given plus one, so it must be
            # above every stored ID, or the next add would reuse an ID.
            raise bad(
                "item {} has id {}, but 'next_id' is {}".format(index, item_id, next_id)
            )
        if not isinstance(item.get("text"), str):
            raise bad("item {} has no string 'text'".format(index))
        if not isinstance(item.get("done"), bool):
            raise bad("item {} has no boolean 'done'".format(index))
        # "due" is optional: a missing key or null means no due date.
        due = item.get("due")
        if due is not None and parse_due(due) is None:
            raise bad("item {} has an invalid 'due' date".format(index))


def _reject_constant(name):
    """Refuse ``NaN``, ``Infinity`` and ``-Infinity``, which are not JSON."""
    raise ValueError("{} is not a valid JSON value".format(name))


def _parse_float(text):
    """Parse a JSON number as a float, refusing ones too large for a float.

    ``float("1e400")`` gives infinity, which ``save()`` could not write back
    as JSON, so such a number is treated as invalid.
    """
    value = float(text)
    if math.isinf(value):
        raise ValueError("number {} is too large".format(text))
    return value


def load(path=None):
    """Load and return the items data.

    A missing file gives an empty list. A file that cannot be read, is not
    UTF-8, is not valid JSON or does not have the expected shape raises
    TodoError with a message that names the file. The file is never changed.
    """
    if path is None:
        path = todo_path()
    try:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        return empty_data()
    except UnicodeDecodeError as exc:
        raise TodoError("{}: file is not valid UTF-8: {}".format(path, exc))
    except OSError as exc:
        raise TodoError("{}: cannot read file: {}".format(path, exc.strerror or exc))
    try:
        data = json.loads(
            text, parse_constant=_reject_constant, parse_float=_parse_float
        )
    except (ValueError, RecursionError) as exc:
        # ValueError covers json.JSONDecodeError, _reject_constant (NaN,
        # Infinity), _parse_float (numbers that overflow a float) and
        # over-long integers. RecursionError comes from very deeply nested
        # input.
        raise TodoError("{}: file is not valid JSON: {}".format(path, exc))
    _check_shape(data, path)
    return data


def _new_file_mode():
    """Return the mode a newly created file would get under the umask."""
    umask = os.umask(0)
    os.umask(umask)
    return 0o666 & ~umask


def save(data, path=None):
    """Write ``data`` to the items file atomically.

    The JSON is written to a temporary file in the same directory, flushed
    and synced, and then moved over the real file with ``os.replace``. A
    crash mid-write therefore cannot leave half a file. On any error the
    temporary file is removed and the error is re-raised.
    """
    if path is None:
        path = todo_path()
    directory = os.path.dirname(os.path.abspath(path))
    # Only a missing target means "new file". Any other stat failure is
    # raised before the temporary file exists, so an existing file is never
    # replaced with default permissions by mistake.
    try:
        mode = os.stat(path).st_mode & 0o777
    except FileNotFoundError:
        mode = _new_file_mode()

    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".todos-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            # Default ASCII escaping, so any string load() accepts (even a
            # lone surrogate such as "\\ud800") can be written back.
            # allow_nan=False makes NaN or infinity an error before the real
            # file is replaced, rather than writing invalid JSON.
            json.dump(data, f, indent=2, allow_nan=False)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        # mkstemp creates the file as 0600; give it the usual permissions.
        # A failure here is a failed save like any other.
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------


def parse_id(value):
    """Return a positive decimal ID, or None for an invalid ID."""
    if not value.isdecimal():
        return None
    try:
        return int(value) or None
    except ValueError:
        # Python can limit the number of digits accepted by int().
        return None


def _due_arg(value):
    """argparse ``type`` for ``--due``: return ``value`` if it is a valid date."""
    if parse_due(value) is None:
        raise argparse.ArgumentTypeError(
            "invalid due date {!r}: use YYYY-MM-DD".format(value)
        )
    return value


def cmd_add(data, args):
    item_id = data["next_id"]
    item = {"id": item_id, "text": " ".join(args.text), "done": False}
    if args.due is not None:
        item["due"] = args.due
    data["items"].append(item)
    data["next_id"] += 1
    save(data)
    print(item_id)


def display_text(text, encoding=None):
    """Return ``text`` made safe to print as one line of ``list`` output.

    Line breaks and other control characters (such as a newline in a quoted
    argument, or a terminal escape) are shown as visible escapes like
    ``\\n``, so each item stays on one line. Characters the output encoding
    cannot represent, such as a lone surrogate ``\\ud800``, are shown as
    escapes too, instead of failing with UnicodeEncodeError.
    """
    if encoding is None:
        encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
    parts = []
    for ch in text:
        if unicodedata.category(ch) in ("Cc", "Zl", "Zp"):
            parts.append(ch.encode("unicode_escape").decode("ascii"))
        else:
            parts.append(ch)
    line = "".join(parts)
    try:
        return line.encode(encoding, "backslashreplace").decode(encoding)
    except LookupError:
        # An encoding name Python does not know: fall back to plain ASCII.
        return line.encode("ascii", "backslashreplace").decode("ascii")


def _item_line(item, today):
    mark = "x" if item["done"] else " "
    line = f"{item['id']} [{mark}] {display_text(item['text'])}"
    due = item.get("due")
    if due is None:
        return line
    status = ", OVERDUE" if is_overdue(item, today) else ""
    return f"{line} (due {due}{status})"


def cmd_list(data, args):
    today = datetime.date.today()
    items = data["items"]
    if args.overdue:
        items = [item for item in items if is_overdue(item, today)]
    if not items:
        print("No overdue todos." if args.overdue else "No todos.")
        return
    for item in sorted(items, key=lambda item: item["id"]):
        print(_item_line(item, today))


def find_item(data, value):
    item_id = parse_id(value)
    return next((item for item in data["items"] if item["id"] == item_id), None)


def cmd_done(data, args):
    item = find_item(data, args.id)
    if item is None:
        return
    if not item["done"]:
        item["done"] = True
        save(data)
    print(f"Marked {item['id']} done.")


def cmd_remove(data, args):
    item = find_item(data, args.id)
    if item is None:
        return
    data["items"].remove(item)
    save(data)
    print(f"Removed {item['id']}.")


def main(argv=None):
    """Run the command line and return the exit code."""
    parser = argparse.ArgumentParser(description="Manage todo items.")
    commands = parser.add_subparsers(dest="command")
    add = commands.add_parser("add", help="add a todo item")
    add.add_argument("text", nargs="+")
    add.add_argument(
        "--due",
        type=_due_arg,
        default=None,
        metavar="YYYY-MM-DD",
        help="due date of the item, as YYYY-MM-DD",
    )
    add.set_defaults(run=cmd_add)
    list_parser = commands.add_parser("list", help="show todo items")
    list_parser.add_argument("--overdue", action="store_true", help="show only overdue items")
    list_parser.set_defaults(run=cmd_list)
    done = commands.add_parser("done", help="mark an item done")
    done.add_argument("id")
    done.set_defaults(run=cmd_done)
    remove = commands.add_parser("remove", help="remove an item")
    remove.add_argument("id")
    remove.set_defaults(run=cmd_remove)

    args = parser.parse_args(argv)
    if args.command is None:
        parser.error("a command is required")
    try:
        args.run(load(), args)
    except (TodoError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
