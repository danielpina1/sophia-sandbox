# Tasks

## 1. EditorConfig

- [ ] 1.1 Add the root .editorconfig `test -f .editorconfig` `grep -q utf-8 .editorconfig` `grep -q insert_final_newline .editorconfig` `grep -q md,json .editorconfig`
  <!-- sophia: files=.editorconfig role=implementer est=10 -->
  Create `.editorconfig` at the repository root, encoded as UTF-8 with LF line endings and a final newline:

      root = true

      [*]
      charset = utf-8
      end_of_line = lf
      insert_final_newline = true

      [*.py]
      indent_style = space
      indent_size = 4

      [*.{md,json}]
      indent_style = space
      indent_size = 2

  Done when the file exists with these sections and values, and no other file changes (do not reformat existing files).
