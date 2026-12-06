# Tasks

## 1. Contributing guide

- [ ] 1.1 Add CONTRIBUTING.md with three rules `test -f CONTRIBUTING.md` `grep -F Contributing CONTRIBUTING.md` `grep -F unittest CONTRIBUTING.md` `grep -F todo.py CONTRIBUTING.md` `grep -F standard CONTRIBUTING.md` `grep -iF bug CONTRIBUTING.md`
  <!-- sophia: files=CONTRIBUTING.md role=writer est=10 -->
  Create `CONTRIBUTING.md` at the repo root: a `# Contributing` heading, one short intro line, then a list of exactly three short rules:
  1. Run the tests before opening a pull request: from the repo root, `python -m unittest discover tests` (use this exact command), and make sure they pass.
  2. Keep `todo.py` standard-library only: use only the Python standard library, no third-party packages (use the words "standard library").
  3. Write a test for every bug fix (use the words "bug fix"), so the bug cannot come back.
  Keep it short, end the file with a newline, use LF line endings. Do not change any other file (not README.md).
  Done when `CONTRIBUTING.md` exists at the repo root with those three rules and nothing else changed.
