# Running the Dojo (maintainers)

The dojo runs itself: the bot judges every pull request and GitHub merges it once
both required checks pass. This is the one-time setup.

## How it works

| Workflow | Trigger | Token | Runs contributor code? |
|---|---|---|---|
| `test.yml` | `pull_request` | read-only | **Yes**: lint, format, pytest |
| `quest.yml` | `workflow_run` after `test`, plus a sweep every 5 min | write | **No**: runs `main`'s code, reads the PR through the API, parses Python with `ast` |
| `plant-bug.yml` | `issues: opened` | write | **No**: lands our own bug templates through a bot pull request |

`quest.yml` sets a `quest-rules` commit status on the PR head, labels the PR
`quest-N`, keeps one bot comment up to date, and turns auto-merge on or off.
GitHub merges the PR (squash) once `test` and `quest-rules` are both green for the
same commit.

nst-sdc blocks `pull_request_target`, so the judge runs when `test` finishes for a
pull request (`workflow_run`), and a sweep every five minutes re-judges PRs whose
title, description or labels changed. Each verdict's status ends in a short
fingerprint like `[3fa2c91b0d]`, so the sweep skips PRs that haven't changed.
Scheduled runs can be a few minutes late, and GitHub pauses them after 60 days
with no activity in the repo. Run **Actions → quest → Run workflow** to judge
everything now.

The NST tracker reads merged PRs with `quest-N` labels to tick the
roadmap.

Never add a step to `quest.yml` that checks out or runs the pull request's code:
that workflow holds a write token.

## One-time setup

1. **Create** the public repository `nst-sdc/open-source-dojo` and push `main`.
2. **Settings → General → Pull Requests:** allow squash merging only, tick
   **Allow auto-merge** and **Automatically delete head branches**.
3. **Settings → Actions → General → Fork pull request workflows:** choose
   **Require approval for first-time contributors who are new to GitHub**. A stricter
   choice makes every student's first `test` run wait for a maintainer to click
   *Approve and run*, and auto-merge waits with it.
4. **Settings → Rules → Rulesets → New branch ruleset** for `main`; only the repository admin may bypass, and only through a pull request:
   - Require a pull request before merging (0 approvals, squash only).
   - Require status checks to pass: **`test`** and **`quest-rules`**.
   - Block force pushes and deletion.
5. Open a test PR from a second account (or ask a student) and watch the bot.

No secrets or deploy keys are needed (nst-sdc has deploy keys turned off). Quest 6
bugs land through a bot pull request: `plant.py` commits the two files to a
`plant/<login>-<issue>` branch with the Git data API, opens a PR, sets `test` and
`quest-rules` to success on that commit (the bug templates are covered by
`tests/meta`), and squash-merges it. Pull requests opened with the workflow token
don't trigger other workflows, so the quest bot never judges these.

The `quest-1` … `quest-6` labels create themselves on the first judged PR.

## Maintainer changes

`main` has no direct pushes, for maintainers too. Open a pull request as usual and
add the **`maintenance`** label (only people with triage access or more can add
labels). The quest bot then marks `quest-rules` as passed without judging it as a
quest and without auto-merging; merge it yourself once `test` is green and someone
has looked at it. Repository admins can also merge a pull request past the checks
(the ruleset allows admin bypass for pull requests only), which is meant for
emergencies, such as a change to `quest.yml` itself.

## Changing the quests

The rules live in `.github/quest/rules.py` and are tested by
`tests/meta/test_quest_rules.py`. Bug templates are in `.github/quest/bugs.py`;
the meta tests check that every planted bug really breaks its tests. Keep quest
numbers stable once students have merged them: the tracker counts by label.
