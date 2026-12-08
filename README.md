# sophia-sandbox
Scratch repo for Sophia deployment tests (G8)

## Requirements

- Python 3.8 or newer.
- No third-party packages: only the Python standard library is used, so there is nothing to install.

## Todo app

A small command-line todo app in `todo.py`. It needs Python 3.8 or later and nothing to install.

### Commands

Add an item. The words are joined into one item, and its ID is printed:

```
$ python todo.py add buy some milk
1
```

Add an item with a due date using `--due`. It takes exactly `YYYY-MM-DD` (a real calendar date; past dates are allowed):

```
$ python todo.py add pay rent --due 2026-12-31
3
```

A bad `--due` value (such as `2026-02-30`, `2026-1-5` or `20261206`) is a usage error: it exits with code 2 and the items file is left alone.

List every item (`[ ]` is open, `[x]` is done) in ID order. It prints `No todos.` when there are none. An item with a due date shows `(due YYYY-MM-DD)` after its text, and an overdue item shows `(due YYYY-MM-DD, OVERDUE)`. Items without a due date print as before:

```
$ python todo.py list
1 [ ] buy some milk
2 [x] call the bank
3 [ ] pay rent (due 2026-12-31)
4 [ ] renew passport (due 2026-01-15, OVERDUE)
```

An item is overdue when it is not done and its due date is before today's local date. An item due today is not overdue, and a done item is never overdue.

Show only overdue items, in ID order and the same format. It prints `No overdue todos.` when nothing is overdue:

```
$ python todo.py list --overdue
4 [ ] renew passport (due 2026-01-15, OVERDUE)
```

Each item stays on one line: a line break or other control character in the text is shown as an escape such as `\n`, and a character the terminal cannot show is printed as an escape such as `\ud800`.

Mark an item done. Marking a done item again succeeds and changes nothing:

```
$ python todo.py done 1
Marked 1 done.
```

Remove an item:

```
$ python todo.py remove 1
Removed 1.
```

### IDs

IDs never change and are never reused. A new ID is the highest ID ever given plus one, so removing an item does not renumber the others.

An unknown or invalid ID given to `done` or `remove` is ignored: nothing is printed, nothing changes and the exit code is 0.

### Exit codes

- `0`: success, including an ignored ID.
- `1`: the items file is invalid.
- `2`: usage errors, such as a missing command or a bad `--due` value.

### Where items are stored

Items live in `todos.json` in the current directory. Set `TODO_FILE` to use another file:

```
TODO_FILE=~/my-todos.json python todo.py list
```

The file looks like this. The `"due": "YYYY-MM-DD"` key is optional and is left out when an item has no due date (`"due": null` also means no due date):

```
{"next_id": 3, "items": [
  {"id": 1, "text": "buy some milk", "done": false},
  {"id": 2, "text": "pay rent", "done": false, "due": "2026-12-31"}
]}
```

If the file is missing, the list is empty and the file is created on the first write. If the file is invalid, including a stored `"due"` that is not null or a valid `YYYY-MM-DD` string, the app reports an error, exits with code 1 and never overwrites it.

### Tests

From the repo root:

```
python -m unittest discover tests
```

## Dates helpers

- `weekday_name(d, short=False)` in `dates.py` returns the English weekday name of a `datetime.date` (`"Monday"` … `"Sunday"`, or `"Mon"` … `"Sun"` with `short=True`), whatever the locale.
- `is_weekend(d)` in `dates.py` returns `True` if the `datetime.date` `d` (a `datetime.datetime` counts by its date) is a Saturday or a Sunday, and raises `TypeError` for anything else.

## FAQ

**Where are my todos stored?**

In `todos.json` in the current directory. Set the `TODO_FILE` environment variable to use another file.

**How do I run the tests?**

From the repo root, run:

```
python -m unittest discover tests
```

## License

This project is licensed under the MIT License.

## Contributing

- Open an issue before starting larger changes.
- Work on a branch and open a pull request against `main`.
- Keep pull requests small and describe what changed and why.
