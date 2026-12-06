# Proposal

## Why

README.md does not have a section that lists what the project needs to run. The only mention is one sentence inside "## Todo app" ("It needs Python 3.8 or later and nothing to install."), which is easy to miss. A top-level "## Requirements" section makes the Python version and the lack of dependencies easy to find.

## What Changes

- Add a top-level `## Requirements` section to README.md, between the project description (line 2) and `## Todo app`.
- The section says the project needs Python 3.8 or newer and uses no third-party packages (only the Python standard library), so there is nothing to install with pip.
- Leave the rest of README.md as it is, including the existing sentence in "## Todo app".

## Impact

- Affected files: `README.md` only.
- Documentation only: no code, tests or behaviour change.
