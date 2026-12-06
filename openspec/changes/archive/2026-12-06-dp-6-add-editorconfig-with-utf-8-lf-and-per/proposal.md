# Proposal

## Why

The repository has no shared editor settings, so contributors' editors can use different encodings, line endings, final-newline behaviour and indentation. That causes noisy diffs and mixed formatting. An `.editorconfig` at the repo root makes editors that support EditorConfig use the same basic settings.

## What Changes

- Add `.editorconfig` at the repository root with `root = true`.
- Add a `[*]` section for all files: `charset = utf-8`, `end_of_line = lf`, `insert_final_newline = true`.
- Add a `[*.py]` section: `indent_style = space`, `indent_size = 4`.
- Add a `[*.{md,json}]` section: `indent_style = space`, `indent_size = 2`.

## Impact

- New file: `.editorconfig`. No other files change.
- Existing files are not reformatted. Editors apply the settings only to new edits.
- No effect on builds, tests or runtime behaviour.
