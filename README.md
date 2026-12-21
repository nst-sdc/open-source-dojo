# Open Source Dojo 🥋

A practice repository. Make every beginner open source mistake here, where it's safe:
a failing check, a review comment, a forgotten sign-off. Then take what you learned
to a real project.

Six quests, done in order. Each one is a real pull request that a bot checks and,
when it's right, **merges by itself**. Your progress shows on the
[NST Open Source Tracker roadmap](https://os.nstsdc.org/roadmap) under your GitHub
username.

| Quest | You change | You learn |
|---|---|---|
| 1. Add your name | `contributors/<username>.md` | fork, clone, branch, commit, push, open a pull request |
| 2. Write a glossary entry | `docs/glossary/<term>.md` | docs contributions, citing a source, signing off commits |
| 3. Draw your avatar | `avatars/<username>.svg` | non-code contributions and the rules a project sets for them |
| 4. Test existing code | `tests/community/test_<module>.py` | running tests locally, reading code you didn't write |
| 5. Add a function with its test | `dojo/contrib/<module>.py` and `tests/contrib/test_<module>.py` | code with tests, lint and format checks, type hints |
| 6. Fix your planted bug | `dojo/bugs/<module>.py` and its test | bug reports, issues, `Closes #N`, keeping your fork in sync |

`<username>` is your GitHub username in lowercase. `<module>` is the same, with `-`
turned into `_` (and a `u` in front if it starts with a digit): `Ada-Dev` → `ada_dev`.

## Start: Quest 1

1. **Fork** this repository (top right), then clone *your fork*:
   ```bash
   git clone https://github.com/<username>/open-source-dojo.git
   cd open-source-dojo
   git remote add upstream https://github.com/nst-sdc/open-source-dojo.git
   ```
2. Make a branch: `git switch -c quest-1`
3. Create `contributors/<username>.md`:
   ```markdown
   # Your Name

   Second-year student at NST. I like Python and robotics.
   ```
4. Commit and push: `git add contributors && git commit -m "Add <username> to contributors" && git push -u origin quest-1`
5. Open a pull request titled **`Quest 1: add my name`**.

The bot replies within a minute. If something is off, it says exactly what; fix it on
the same branch and push again.

## The rules every quest shares

- **Title:** `Quest N: <what you did>`.
- **One quest per pull request,** in order. Only touch that quest's files.
- **From Quest 2 on, sign off every commit** with `git commit -s` (it adds a
  `Signed-off-by:` line, which many real projects require).
- **Keep your fork in sync** before each new quest:
  `git fetch upstream && git switch main && git merge upstream/main && git push`.
- Run the checks yourself before pushing (Quests 4–6):
  ```bash
  pip install pytest ruff
  ruff check . && ruff format --check . && python -m pytest
  ```

Details for each quest are in [CONTRIBUTING.md](CONTRIBUTING.md).
