# Tasks

## 1. Changelog

- [ ] 1.1 Add CHANGELOG.md with an Unreleased section `test -f CHANGELOG.md` `grep -x ##.Unreleased CHANGELOG.md` `grep -n editorconfig CHANGELOG.md` `grep -n License CHANGELOG.md` `grep -n Contributing CHANGELOG.md`
  <!-- sophia: files=CHANGELOG.md role=writer est=10 -->
  Create `CHANGELOG.md` at the repository root. Start with a `# Changelog`
  title, a blank line, then a line exactly `## Unreleased`, a blank line, and a
  bullet list with one entry per change made so far: (a) added `.editorconfig`
  with UTF-8 charset, LF line endings, a final newline and per-type indentation
  (4 spaces for Python, 2 for Markdown and JSON); (b) added a License section to
  `README.md` stating the MIT License; (c) added a Contributing section to
  `README.md`.
  Optionally group the bullets under a `### Added` subheading (Keep a Changelog
  style). Use UTF-8, LF line endings and end the file with a newline, per
  `.editorconfig`. Do not change `README.md` or any other file.
  Done when CHANGELOG.md exists, has a line exactly `## Unreleased`, and that
  section mentions the .editorconfig, License and Contributing changes.
