# Running the Dojo (maintainers)

The dojo runs itself: the bot judges every pull request and GitHub merges it once
both required checks pass. This is the one-time setup.

## How it works

| Workflow | Trigger | Token | Runs contributor code? |
|---|---|---|---|
| `test.yml` | `pull_request` | read-only | **Yes**: lint, format, pytest |
| `quest.yml` | `pull_request_target` | write | **No**: reads the PR through the API, parses Python with `ast` |
| `plant-bug.yml` | `issues: opened` | deploy key | **No**: writes our own bug templates |

`quest.yml` sets a `quest-rules` commit status on the PR head, labels the PR
`quest-N`, keeps one bot comment up to date, and turns auto-merge on or off.
GitHub merges the PR (squash) once `test` and `quest-rules` are both green for the
same commit. The NST tracker reads merged PRs with `quest-N` labels to tick the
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
4. **Deploy key** for Quest 6 (the bot pushes planted bugs to `main`):
   ```bash
   ssh-keygen -t ed25519 -N "" -C dojo-bot -f dojo-bot
   ```
   Add `dojo-bot.pub` under **Settings → Deploy keys** with *Allow write access*, and
   the private key `dojo-bot` as the Actions secret **`DOJO_DEPLOY_KEY`**. Delete
   both files afterwards.
5. **Settings → Rules → Rulesets → New branch ruleset** for `main`:
   - Require a pull request before merging (0 approvals).
   - Require status checks to pass: **`test`** and **`quest-rules`**.
   - Block force pushes.
   - Bypass list: **Deploy keys** (so the bug planter can push).
6. Open a test PR from a second account (or ask a student) and watch the bot.

The `quest-1` … `quest-6` labels create themselves on the first judged PR.

## Changing the quests

The rules live in `.github/quest/rules.py` and are tested by
`tests/meta/test_quest_rules.py`. Bug templates are in `.github/quest/bugs.py`;
the meta tests check that every planted bug really breaks its tests. Keep quest
numbers stable once students have merged them: the tracker counts by label.
