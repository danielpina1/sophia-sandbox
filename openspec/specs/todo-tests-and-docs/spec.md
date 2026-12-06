# todo-tests-and-docs Specification

## Purpose

The todo app ships with a README section that tells a user how to run each command and how `TODO_FILE` works.

## Requirements

### Requirement: README documents usage
`README.md` SHALL keep its existing lines and SHALL gain a section that shows how to run each of `add`, `list`, `done` and `remove`, says that `done` and `remove` silently ignore an unknown or invalid ID, and explains the default `todos.json` location and the `TODO_FILE` override.

#### Scenario: Reading the README
- **WHEN** a user opens `README.md`
- **THEN** the original `# sophia-sandbox` heading and description line are still there, followed by a usage section with an example for each command, the note that unknown IDs are ignored and the `TODO_FILE` explanation
