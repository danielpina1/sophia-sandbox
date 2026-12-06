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

List every item (`[ ]` is open, `[x]` is done). It prints `No todos.` when there are none:

```
$ python todo.py list
1 [ ] buy some milk
2 [x] call the bank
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
- `2`: usage errors, such as a missing command.

### Where items are stored

Items live in `todos.json` in the current directory. Set `TODO_FILE` to use another file:

```
TODO_FILE=~/my-todos.json python todo.py list
```

If the file is missing, the list is empty and the file is created on the first write. If the file is invalid, the app reports an error and never overwrites it.

### Tests

From the repo root:

```
python -m unittest discover tests
```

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
