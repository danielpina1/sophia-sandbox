# Tasks

## 1. Gitignore

- [ ] 1.1 Add the root .gitignore for Python bytecode `test -f .gitignore` `grep -qxF __pycache__/ .gitignore` `git check-ignore -q tests/__pycache__/test_storage.cpython-312.pyc` `git check-ignore -q todo.pyc` `git check-ignore -q __pycache__/`
  <!-- sophia: files=.gitignore role=implementer est=5 -->
  Create `.gitignore` at the repository root, UTF-8 with LF line endings and a final newline, with exactly these lines:

      __pycache__/
      *.pyc

  Done when the file exists with these two patterns, `git check-ignore` reports bytecode paths as ignored, and no other file changes.
