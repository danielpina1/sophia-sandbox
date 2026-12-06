# Tasks

## 1. Git attributes

- [ ] 1.1 Add .gitattributes with LF and JSON text rules `test -f .gitattributes` `grep -F text=auto .gitattributes` `grep -F eol=lf .gitattributes` `grep -F .json .gitattributes`
  <!-- sophia: files=.gitattributes role=implementer est=10 -->
  Create `.gitattributes` at the repository root with exactly these two rule lines, in this order, followed by a final newline (LF line endings, as `.editorconfig` requires):

      * text=auto eol=lf
      *.json text

  An optional leading `#` comment explaining the file is fine. Do not touch any other file and do not re-normalize existing files.
  Done when `git check-attr text eol -- README.md` reports `text: auto` and `eol: lf`, and `git check-attr text -- some.json` reports `text: set`.
