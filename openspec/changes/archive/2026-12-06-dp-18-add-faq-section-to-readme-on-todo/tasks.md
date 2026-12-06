# Tasks

## 1. README

- [ ] 1.1 Add the FAQ section to README.md `grep -n -x -E ##.FAQ README.md` `grep -n -F todos.json README.md` `grep -n -F unittest README.md`
  <!-- sophia: files=README.md role=writer est=10 -->
  Insert a `## FAQ` heading (blank line before and after) directly before the `## License` heading, so it follows the `### Tests` subsection of `## Todo app`.
  Under it, write exactly two questions, each as a bold line followed by a one- or two-sentence answer paragraph:
  - `**Where are my todos stored?**`: in `todos.json` in the current directory; set the `TODO_FILE` environment variable to use another file.
  - `**How do I run the tests?**`: from the repo root, run `python -m unittest discover tests` (may be shown in a fenced code block like the rest of the README).
  The answers must match the existing README text and `todo.py` behaviour; do not invent options.
  Leave every other line of README.md unchanged (title, Todo app section, License, Contributing). Keep a single trailing newline.
  Done when README.md has exactly one `## FAQ` heading placed before `## License`, holding the two questions and answers above and nothing else.
