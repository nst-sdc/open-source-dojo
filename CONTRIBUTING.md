# Contributing to the Dojo

Read this the way you'd read any project's contributing guide: before your first
pull request. Every rule here is checked by the bot.

## Quest 1: add your name

- A merged sample to read first: [#6](https://github.com/nst-sdc/open-source-dojo/pull/6).
- Add one new file: `contributors/<username>.md`.
- Start with a heading (`# Your Name`) and write at least one line about yourself.
- Keep it under 2 KB. No sign-off needed yet.

## Quest 2: write a glossary entry

- A merged sample to read first: [#8](https://github.com/nst-sdc/open-source-dojo/pull/8).
- Add one new file: `docs/glossary/<term>.md`, named in lowercase words joined by
  hyphens (`merge-conflict.md`). Pick a term nobody has written yet; check the folder.
- Heading first, then explain it in at least 25 words, the way you'd explain it to a
  friend. Include a link to where you learned it.
- From now on, sign off each commit (`git commit -s`), and fill in the pull request
  description: what it changes, why, and how you checked it, in a few sentences of your
  own. README section 7 explains why both matter.

## Quest 3: draw your avatar

- A merged sample to read first: [#9](https://github.com/nst-sdc/open-source-dojo/pull/9).
- Add `avatars/<username>.svg`, a small drawing made of plain shapes.
- It must start with `<svg`, have a `viewBox` (for example `viewBox="0 0 64 64"`) and
  stay under 10 KB.
- Not allowed: scripts, embedded images, links to other sites, event handlers.
  Projects set rules like this to keep users safe; this is one.

## Quest 4: test existing code

- A merged sample to read first: [#10](https://github.com/nst-sdc/open-source-dojo/pull/10).
- Add `tests/community/test_<module>.py` with tests for a function in
  `dojo/text.py` or `dojo/numbers.py` that isn't well tested yet (look at `tests/`).
- Import what you test (`from dojo.numbers import lcm`); every `test_` function needs
  an `assert` or `pytest.raises`.
- Lint, format and tests must pass: `ruff check . && ruff format --check . && python -m pytest`.

## Quest 5: add a function with its test

- A merged sample to read first: [#11](https://github.com/nst-sdc/open-source-dojo/pull/11).
- Add `dojo/contrib/<module>.py` with at least one function, and
  `tests/contrib/test_<module>.py` that tests every function in it.
- Each function needs type hints and a docstring. Only standard maths and text
  modules may be imported (`math`, `statistics`, `fractions`, `itertools`, `re` …).
- Ideas: `is_armstrong(n)`, `nth_fibonacci(n)`, `to_roman(n)`, `count_words(text)`,
  `celsius_to_kelvin(c)`. Test the edge cases too: zero, negatives, empty input.

## Quest 6: fix a bug

- A merged sample to read first: [#16](https://github.com/nst-sdc/open-source-dojo/pull/16).
  It was made under the earlier version of this quest, so it edits a file in place; yours adds a new file.
- Pick one broken function in `dojo/bugs/broken/`, find what it gets wrong, and report
  it with the **Quest 6: report a bug** issue template.
- Copy that file to `dojo/bugs/<module>.py` and fix your copy so it does what its
  docstring says. Do not edit the file in `broken/`, and do not write tests:
  `tests/bugs/test_fixes.py` checks your copy.
- Open a pull request titled `Quest 6: fix <function>` with `Closes #<issue>` in the
  description.

## When the bot says no

That's the point of the dojo. Read the comment, fix it on the same branch, push. If a
check fails, click **Details** next to it and read the log from the bottom up: the
error is usually in the last 20 lines. Ask in the NST open source group if you're stuck
for more than 30 minutes; say what you tried.
