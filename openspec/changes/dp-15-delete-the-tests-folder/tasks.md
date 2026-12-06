# Tasks

## 1. Remove the tests

- [ ] 1.1 Delete the tests/ folder `test ! -e tests` `git status --short`
  <!-- sophia: files=tests/ role=implementer est=5 -->
  Delete `tests/test_commands.py`, `tests/test_storage.py` and the `tests/` folder itself (`git rm -r tests`).
  Change no other file; leave `todo.py` as it is.
  Done when no `tests/` folder exists in the working tree and the two test files show as deleted.
- [ ] 1.2 Remove the Tests section from README.md `grep -L unittest README.md` `grep -n -w Contributing README.md` `grep -n -w License README.md`
  <!-- sophia: files=README.md role=writer est=10 -->
  Remove the `### Tests` heading, the "From the repo root:" line, the code block holding `python -m unittest discover tests`, and the blank lines that belong to that section, so `### Where items are stored` and its last paragraph are followed by one blank line and then `## License`.
  Keep every other line unchanged, including the description line "Scratch repo for Sophia deployment tests (G8)" (it is about the repo, not the test suite), the License and Contributing sections, and the single newline at the end of the file.
  Done when README.md no longer mentions `unittest` or the `tests` folder and every other section reads as before.
