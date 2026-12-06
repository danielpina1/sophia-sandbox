# Proposal

## Why

The repository has an `.editorconfig` that asks editors for LF line endings, but Git itself does not enforce them. Contributors on Windows (or with `core.autocrlf` set) can still commit CRLF line endings, which creates noisy diffs and inconsistent files. A `.gitattributes` file makes Git normalize line endings in the repository regardless of each contributor's local settings, and makes sure JSON data files (such as the todo app's storage) are always treated as text.

## What Changes

- Add a `.gitattributes` file at the repository root.
- Its first rule is `* text=auto eol=lf`: Git detects text files automatically, normalizes them, and checks them out with LF line endings.
- A second rule `*.json text` marks every JSON file as text explicitly, so it is never mistaken for binary and is normalized to LF too.
- No other files change. Re-normalizing existing files is out of scope (the tracked files are expected to already use LF, as `.editorconfig` requires).

## Impact

- New file: `.gitattributes` (repository root).
- No code, test or behaviour change for the todo app; only how Git stores and checks out line endings.
- Contributors with CRLF working copies may see files re-checked out with LF after pulling.
