# Tasks

## 1. Remove the tests

- [ ] 1.1 Delete the tests folder `test ! -e tests` `test -f todo.py`
  <!-- sophia: files=tests/ role=implementer est=5 -->
  Delete `tests/test_commands.py` and `tests/test_storage.py` and the `tests/`
  directory itself. Do not touch `todo.py` or any other file.
  Done when no `tests` path exists in the repo and `todo.py` is unchanged.
- [ ] 1.2 Drop test references from the README and the spec `grep -x ##.Contributing README.md` `grep -x ##.License README.md` `test -f openspec/specs/todo-tests-and-docs/spec.md`
  <!-- sophia: files=README.md,openspec/specs/todo-tests-and-docs/spec.md role=writer est=15 -->
  In `README.md`, remove the whole `### Tests` section: the heading, the line
  "From the repo root:" and the code block with
  `python -m unittest discover tests`. Keep exactly one blank line before
  `## License`. Leave every other line of the README as it is.
  In `openspec/specs/todo-tests-and-docs/spec.md`:
  - Rewrite the Purpose so it only says the app ships with a README section on
    how to run each command and how `TODO_FILE` works. No test suite.
  - Remove these requirements and their scenarios: "The unittest suite runs
    from the repo root", "Tests cover the commands and the ID rules", "Tests
    cover the storage rules" and "Tests never touch the repo's files".
  - In "README documents usage and tests", drop the part about showing how to
    run the tests and "and the test command" from its scenario. Rename it to
    "README documents usage". Keep the rest of the requirement's wording.
  Done when neither file mentions `unittest` or the `tests/` folder, the README
  still has its title, description, todo app usage, License and Contributing
  sections, and the spec still has a Purpose and at least one requirement with
  a scenario.
