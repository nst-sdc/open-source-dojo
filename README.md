# Open Source Dojo 🥋

A practice repository for your first open source contributions. You make six real
pull requests here, one quest at a time. A bot checks each one within a minute, tells
you exactly what to fix, and **merges it by itself** when it's right.

Everything you do here is what you'll do on a real project: fork, clone, branch,
commit, push, open a pull request, fix review comments, keep your fork in sync. The
difference is that here, mistakes cost nobody anything. Make them on purpose if you
want to see what happens.

Your progress shows on the [NST Open Source Tracker roadmap](https://os.nstsdc.org/roadmap)
under your GitHub username, a few minutes after each quest is merged.

**Contents**

1. [The six quests](#1-the-six-quests)
2. [How the pieces fit: repository, fork, clone, origin, upstream](#2-how-the-pieces-fit)
3. [One-time setup](#3-one-time-setup)
4. [Get your copy: fork, clone, add upstream](#4-get-your-copy)
5. [The quest loop (every quest, every time)](#5-the-quest-loop)
6. [Quest 1, fully worked](#6-quest-1-fully-worked)
7. [When the bot asks for changes](#7-when-the-bot-asks-for-changes)
8. [After a quest is merged: clean up and sync](#8-after-a-quest-is-merged)
9. [Running the checks yourself (Quests 4 to 6)](#9-running-the-checks-yourself)
10. [Quest 6: issues and keeping up with upstream](#10-quest-6)
11. [Fixing common mistakes](#11-fixing-common-mistakes)
12. [Cheat sheet](#12-cheat-sheet)

---

## 1. The six quests

Do them in order. Each one adds a skill the previous one didn't need. The exact rules
for each are in [CONTRIBUTING.md](CONTRIBUTING.md).

| Quest | You add | You learn |
|---|---|---|
| 1. Add your name | `contributors/<username>.md` | the whole fork → branch → commit → push → pull request loop |
| 2. Write a glossary entry | `docs/glossary/<term>.md` | docs contributions, citing a source, **signing off commits** |
| 3. Draw your avatar | `avatars/<username>.svg` | non-code contributions under a project's rules |
| 4. Test existing code | `tests/community/test_<module>.py` | running tests and lint locally, reading code you didn't write |
| 5. Add a function with its test | `dojo/contrib/<module>.py` and `tests/contrib/test_<module>.py` | a full code contribution: type hints, docstrings, tests |
| 6. Fix your planted bug | `dojo/bugs/<module>.py` and its test | issues, `Closes #N`, syncing with upstream |

**Your names in file paths:**

- `<username>` is your GitHub username in **lowercase**. `Ada-Dev` → `ada-dev`.
- `<module>` is the same, with `-` turned into `_`, and a `u` in front if it starts with
  a digit, because Python module names can't contain `-` or start with a digit.
  `Ada-Dev` → `ada_dev`, `1coder` → `u1coder`.

Because every file is named after you, hundreds of people can do the same quest at the
same time without ever editing the same file.

---

## 2. How the pieces fit

Four words cause most of the confusion at the start. Here they are in one picture.

```
                    GitHub
  ┌──────────────────────────┐   fork    ┌──────────────────────────┐
  │ nst-sdc/open-source-dojo │ ────────▶ │ <you>/open-source-dojo   │
  │        "upstream"        │           │         "origin"         │
  │   the original project   │ ◀──────── │      your own copy       │
  └──────────────────────────┘   pull    └──────────────────────────┘
              ▲                 request            ▲        │
              │ git fetch upstream                 │ push   │ clone
              │                                    │        ▼
              │                    ┌──────────────────────────┐
              └─────────────────── │  open-source-dojo/       │
                                   │  on your laptop          │
                                   │  "local"                 │
                                   └──────────────────────────┘
```

- **Repository (repo):** a project's files plus their full history.
- **Fork:** your own copy of someone else's repository, on GitHub, under your account.
  You can't push to `nst-sdc/open-source-dojo`; you can push to your fork as much as
  you like.
- **Clone:** a copy of a repository on your laptop. You clone *your fork*.
- **Remote:** a name your local repository uses for a repository on GitHub. You'll have
  two:
  - **`origin`** is **your fork**. `git clone` creates this name automatically. You
    **push** here.
  - **`upstream`** is **the original project**. You add this name yourself. You
    **fetch** from here to stay up to date, and never push to it.
- **Branch:** a separate line of work. `main` is the project's main line. You never
  work on `main` directly; every quest gets its own branch.
- **Pull request (PR):** a request, opened on GitHub, asking upstream to take the
  commits on a branch of your fork. Reviewers (here, the bot) comment on it, you push
  fixes to the same branch, and a maintainer (here, GitHub's auto-merge) merges it.

The flow in one sentence: **fetch from upstream, branch, commit, push to origin, open a
pull request into upstream.**

---

## 3. One-time setup

### 3.1 Install Git

| System | How |
|---|---|
| Windows | Install [Git for Windows](https://git-scm.com/download/win). Use **Git Bash** for every command in this guide. |
| macOS | Run `git --version` in Terminal. If Git isn't installed, macOS offers to install it. |
| Linux | `sudo apt install git` (Ubuntu/Debian) or your distribution's package manager. |

Check it worked:

```bash
git --version
```

You should see something like `git version 2.47.0`.

### 3.2 Tell Git who you are

Every commit records a name and an email. Use the **same email as your GitHub
account** (or GitHub's private `noreply` address from
[github.com/settings/emails](https://github.com/settings/emails)), so GitHub links the
commits to you and the tracker counts them.

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

Two more settings that save trouble later:

```bash
git config --global init.defaultBranch main   # new repositories start on "main"
git config --global pull.ff only              # "git pull" never makes surprise merge commits
```

Check everything:

```bash
git config --global --list
```

### 3.3 Let Git push to GitHub

GitHub doesn't accept your account password for `git push`. The easiest way is the
GitHub CLI:

1. Install it from [cli.github.com](https://cli.github.com).
2. Run:
   ```bash
   gh auth login
   ```
   Choose **GitHub.com → HTTPS → Yes (authenticate Git) → Login with a web browser**,
   and follow the steps.

That's it: `git push` now works without asking for a password.

<details>
<summary>Prefer SSH keys instead?</summary>

```bash
ssh-keygen -t ed25519 -C "you@example.com"   # press Enter to accept the defaults
cat ~/.ssh/id_ed25519.pub                    # copy what this prints
```

Paste it at [github.com/settings/keys](https://github.com/settings/keys) → **New SSH
key**, then check with `ssh -T git@github.com`. When cloning, use the `git@github.com:`
URLs instead of `https://github.com/` ones.

</details>

### 3.4 Python (only for Quests 4 to 6)

Install Python 3.10 or newer from [python.org](https://www.python.org/downloads/)
(on Windows, tick **Add python.exe to PATH**). Check: `python --version` (or
`python3 --version` on macOS and Linux).

---

## 4. Get your copy

You do this **once**, not once per quest.

### 4.1 Fork

Open [github.com/nst-sdc/open-source-dojo](https://github.com/nst-sdc/open-source-dojo)
and click **Fork** (top right) → **Create fork**. You now have
`github.com/<your-username>/open-source-dojo`.

### 4.2 Clone your fork

Clone **your fork**, not the original. Replace `<your-username>`:

```bash
cd ~                       # or wherever you keep projects
git clone https://github.com/<your-username>/open-source-dojo.git
cd open-source-dojo
```

### 4.3 Add upstream

`git clone` already created `origin` (your fork). Add `upstream` (the original):

```bash
git remote add upstream https://github.com/nst-sdc/open-source-dojo.git
```

Check both are there:

```bash
git remote -v
```

You should see four lines:

```
origin    https://github.com/<your-username>/open-source-dojo.git (fetch)
origin    https://github.com/<your-username>/open-source-dojo.git (push)
upstream  https://github.com/nst-sdc/open-source-dojo.git (fetch)
upstream  https://github.com/nst-sdc/open-source-dojo.git (push)
```

If `origin` points at `nst-sdc`, you cloned the original instead of your fork. Fix it:

```bash
git remote rename origin upstream
git remote add origin https://github.com/<your-username>/open-source-dojo.git
```

---

## 5. The quest loop

Every quest, and every contribution you'll ever make to a real project, follows the
same loop. Learn it once.

```
 ┌─▶ A. go back to main
 │   B. bring main up to date from upstream
 │   C. make a new branch for this quest
 │   D. make the change
 │   E. look at what you changed
 │   F. commit (with sign-off)
 │   G. push the branch to origin
 │   H. open a pull request
 │   I. fix what the bot says, push again (repeat until green)
 └── J. after the merge: clean up, then start the next quest at A
```

### A. Go back to main

New work always starts from `main`, never from your previous quest's branch. (A
branch made from another branch carries that branch's commits with it, and the bot
will say your PR touches files that aren't part of the quest.)

```bash
git switch main
```

### B. Bring main up to date

Other people's quests get merged all the time, so upstream's `main` moves ahead of
yours. Catch up before branching:

```bash
git fetch upstream                 # download upstream's latest history (changes nothing yet)
git merge --ff-only upstream/main  # move your main forward to match upstream's main
git push origin main               # update your fork's main on GitHub too (optional, but tidy)
```

- `git fetch` only downloads. It never changes your files.
- `--ff-only` ("fast-forward only") moves `main` forward without creating a merge
  commit. If it refuses with *Not possible to fast-forward*, your `main` has commits of
  its own: you committed to `main` by mistake. See
  [section 11](#11-fixing-common-mistakes).

Quick check that your `main` holds nothing of its own (it should print nothing):

```bash
git log --oneline upstream/main..main
```

### C. Make a branch

Name it after what you're doing:

```bash
git switch -c quest-1
```

`-c` creates the branch and switches to it. Check where you are at any time:

```bash
git branch          # the current branch has a * next to it
git status          # also says "On branch quest-1"
```

### D. Make the change

Edit or create the quest's files in your editor. Only those files.

### E. Look before you commit

```bash
git status          # which files changed, and which are new ("untracked")
git diff            # the exact lines changed in files Git already knows
```

If `git status` lists a file you didn't mean to touch, undo it before going on:

```bash
git restore path/to/file     # throw away your changes to that file
```

### F. Commit, with a sign-off

```bash
git add contributors/ada-dev.md          # stage exactly the files for this quest
git commit -s -m "Add ada-dev to contributors"
```

- `git add <file>` chooses what goes into the next commit. Prefer naming files over
  `git add .`, which also picks up things you didn't mean to add.
- `-m` is the commit message: a short line saying what the commit does.
- `-s` adds a `Signed-off-by: Your Name <email>` line. It states you have the right to
  submit the change (the [Developer Certificate of Origin](https://developercertificate.org/)).
  Many real projects (Linux, Kubernetes and others) refuse commits without it. **From
  Quest 2 on, the bot does too.**

See your commit:

```bash
git log --oneline -3
```

### G. Push the branch to your fork

```bash
git push -u origin quest-1
```

- `origin` is where it goes (your fork), `quest-1` is the branch.
- `-u` remembers that link, so next time on this branch a plain `git push` is enough.

### H. Open the pull request

1. Open your fork on GitHub. A yellow bar says **quest-1 had recent pushes** with a
   **Compare & pull request** button. Click it.
   (No bar? Go to the **Pull requests** tab → **New pull request** → **compare across
   forks**.)
2. Check the arrow at the top reads
   **base repository: `nst-sdc/open-source-dojo`, base: `main`** ← **head repository:
   `<you>/open-source-dojo`, compare: `quest-1`**.
3. Title it exactly `Quest 1: add my name` (every quest's title starts `Quest N: `).
4. Fill in the description template, then **Create pull request**.

### I. Wait for the bot

Within a minute you'll see two checks at the bottom of the PR:

- **`test`** runs lint, formatting and the tests on your code.
- **`quest-rules`** checks that the PR follows the quest's rules, and the bot leaves a
  comment.

Green on both, and GitHub merges it by itself. If anything is red, read
[section 7](#7-when-the-bot-asks-for-changes).

### J. After the merge

See [section 8](#8-after-a-quest-is-merged). Then go back to step A for the next quest.

---

## 6. Quest 1, fully worked

Here's everything from section 5 in one go, for a user called `Ada-Dev`:

```bash
# A + B: start from an up-to-date main
git switch main
git fetch upstream
git merge --ff-only upstream/main

# C: a branch for this quest
git switch -c quest-1

# D: create the file (or make it in your editor)
cat > contributors/ada-dev.md <<'EOF'
# Ada Dev

First-year student at NST. I like Python and robotics.
EOF

# E: look
git status

# F: commit with sign-off
git add contributors/ada-dev.md
git commit -s -m "Add ada-dev to contributors"

# G: push to your fork
git push -u origin quest-1
```

Then open the pull request (step H) titled `Quest 1: add my name`.

---

## 7. When the bot asks for changes

This is the most important skill in the dojo: responding to review. The bot's comment
lists exactly what's wrong. You fix it **on the same branch** and push again. **Don't
close the pull request and don't open a new one**: the PR updates itself with every
push, and the bot checks again.

```bash
git switch quest-1          # make sure you're on the quest's branch
# ... fix the files ...
git add <the files you fixed>
git commit -s -m "Fix the file name"
git push                    # -u from before means no arguments needed
```

**A check is red and you don't know why?** Click **Details** next to it. Read the log
from the bottom up: the real error is usually in the last 20 lines.

**Typical replies from the bot, and the fix:**

| The bot says | Fix |
|---|---|
| Start the title with the quest number | Edit the PR title on GitHub (pencil icon next to it). No push needed; the bot re-checks. |
| Create `contributors/<you>.md` (the name must match your username) | `git mv contributors/wrong.md contributors/<you>.md`, commit, push. |
| Quest N only touches its own files | `git restore --source=upstream/main <file>` for each extra file (or `git rm <file>` if it's new), commit, push. |
| Every commit needs a sign-off line | See [missing sign-off](#missing-sign-off) below. |
| Quests are done in order | Finish the earlier quest first; leave this PR open and come back. |

---

## 8. After a quest is merged

Your branch's job is done. Delete it, then bring `main` up to date so the next branch
starts from the newest code (which now includes your merged quest):

```bash
git switch main
git fetch upstream
git merge --ff-only upstream/main
git push origin main

git branch -D quest-1              # delete the local branch
git push origin --delete quest-1   # delete it on your fork (GitHub may have done it already)
```

Only delete a branch once GitHub shows its PR as **Merged**. Quest PRs are
squash-merged (all your commits become one new commit on `main`), so Git can't always
tell your branch was merged; that's why this uses `-D` (delete anyway) rather than
`-d` (delete only if merged), which may warn or refuse. If the last line says the
branch doesn't exist, GitHub already deleted it for you; that's fine.

---

## 9. Running the checks yourself

From Quest 4 on, your PR must pass lint, formatting and tests. Run the same checks on
your laptop first; it's faster than waiting for the bot.

**Once**, make a virtual environment (a private Python install for this project) and
install the tools:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows (Git Bash): source .venv/Scripts/activate
pip install pytest ruff
```

**Every time** you open a new terminal for this project, activate it again with the
`source` line above. Then:

```bash
ruff check .            # lint: likely bugs and style problems
ruff format .           # formatting: fixes it for you
python -m pytest        # the tests
```

All three quiet, or `passed` in green? Commit and push. (`.venv/` is in `.gitignore`,
so it never ends up in a commit.)

Run one test file only:

```bash
python -m pytest tests/community/test_ada_dev.py -v
```

---

## 10. Quest 6

Quest 6 is how real bug fixing works: there's an issue, it's assigned to you, and your
pull request closes it.

1. Open an issue with the **Quest 6: give me a bug** template
   ([Issues](https://github.com/nst-sdc/open-source-dojo/issues) → **New issue**). The
   bot plants a bug just for you in `dojo/bugs/<module>.py`, adds tests that are marked
   as *expected to fail*, renames the issue and assigns it to you.
2. **The bug was added to upstream after you forked**, so your local `main` doesn't have
   it yet. Fetching is how you get it:
   ```bash
   git switch main
   git fetch upstream
   git merge --ff-only upstream/main
   ls dojo/bugs/                      # your file is there now
   git switch -c quest-6
   ```
3. Run the tests. They show as `x` (expected failure), not as errors:
   ```bash
   python -m pytest tests/bugs/test_<module>.py -v
   ```
4. Read the function's docstring: it says what the function **should** do. Find the bug
   and fix it.
5. Delete the `pytestmark = pytest.mark.xfail(...)` line in the test file. Run the tests
   again; they must pass for real now.
6. Commit with `-s`, push, and open a PR titled `Quest 6: fix <function name>`. In the
   description write `Closes #<issue number>`. When the PR merges, GitHub closes the
   issue for you.

---

## 11. Fixing common mistakes

Everyone makes these. Here's how to get out of each.

### "I committed on main instead of a branch"

You'll notice when `git merge --ff-only upstream/main` says *Not possible to
fast-forward*, or `git log --oneline upstream/main..main` prints commits. Move the
commits to a new branch, then put `main` back where upstream is:

```bash
git switch -c quest-2              # a new branch, keeping your commits
git switch main
git reset --hard upstream/main     # main goes back to match upstream (your commits are safe on quest-2)
git switch quest-2
```

### "I started the new quest on my old quest's branch"

Your new branch carries the old quest's commit. Start a fresh branch from an
up-to-date `main` and bring over only the new commit:

```bash
git log --oneline -3               # copy the hash of the commit you want to keep, e.g. a1b2c3d
git switch main
git fetch upstream && git merge --ff-only upstream/main
git switch -c quest-2-fresh
git cherry-pick a1b2c3d
git push -u origin quest-2-fresh
```

Then close the old PR and open a new one from `quest-2-fresh`.

### Missing sign-off

For the last commit:

```bash
git commit --amend -s --no-edit
git push --force-with-lease
```

For every commit on the branch:

```bash
git fetch upstream
git rebase --signoff upstream/main
git push --force-with-lease
```

`--amend` and `rebase` rewrite your commits, so a normal push is refused.
`--force-with-lease` overwrites your branch on your fork, but only if nobody else
pushed to it in the meantime. Only ever force-push **your own branch**, never `main`.

### "Updates were rejected because the tip of your current branch is behind"

Your fork has commits your laptop doesn't, usually because you edited a file on the
GitHub website. Bring them down first:

```bash
git pull --rebase
git push
```

### "Permission denied" or "403" when pushing

You're pushing to `upstream` instead of your fork. Push to `origin`:

```bash
git push -u origin <branch>
```

### Merge conflict

You'll see `CONFLICT` after a `merge`, `rebase` or `cherry-pick`. Git has marked the
clashing lines in the file:

```
<<<<<<< HEAD
the line as it is on main
=======
the line as you changed it
>>>>>>> your-branch
```

Edit the file so it reads the way it should, delete the three marker lines, then:

```bash
git add <file>
git rebase --continue      # or: git merge --continue / git cherry-pick --continue
```

Changed your mind? `git rebase --abort` (or `merge --abort`) puts everything back.

### "I'm in 'detached HEAD' state"

You checked out a commit instead of a branch. Go back to a branch:

```bash
git switch main
```

(If you made commits there you want to keep, first run `git switch -c rescue` to put
them on a branch.)

### "I want to throw everything away and start this quest again"

```bash
git switch main
git branch -D quest-3                # delete the local branch
git push origin --delete quest-3     # and the one on your fork (this closes the PR)
```

---

## 12. Cheat sheet

| I want to… | Command |
|---|---|
| See where I am and what changed | `git status` |
| See my branches | `git branch` |
| See my remotes | `git remote -v` |
| Go back to main | `git switch main` |
| Update main from upstream | `git fetch upstream && git merge --ff-only upstream/main` |
| Update my fork's main on GitHub | `git push origin main` |
| Start a quest | `git switch -c quest-N` |
| See exactly what I changed | `git diff` |
| Undo my changes to a file | `git restore <file>` |
| Commit with sign-off | `git add <files> && git commit -s -m "message"` |
| Push a new branch | `git push -u origin quest-N` |
| Push again after fixes | `git push` |
| Add a missing sign-off to the last commit | `git commit --amend -s --no-edit && git push --force-with-lease` |
| See recent commits | `git log --oneline -5` |
| Delete a finished branch | `git branch -D quest-N && git push origin --delete quest-N` |
| Run all checks (Quests 4 to 6) | `ruff check . && ruff format . && python -m pytest` |

**Stuck for more than 30 minutes?** Ask in the NST open source group. Say which quest,
what you ran, and paste the exact error. That's also how you'll ask for help on real
projects, so it's worth practising.
