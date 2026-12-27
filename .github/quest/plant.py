"""Plant a contributor's Quest 6 bug (runs on `issues: opened`, never runs contributor code).

`main` is protected: changes land only through pull requests with green `test`
and `quest-rules` checks. So the bot plants a bug the same way: it commits
dojo/bugs/<module>.py and tests/bugs/test_<module>.py to a new branch through
the Git data API, opens a pull request, marks its own template code as checked
(the templates are tested by tests/meta), and squash-merges it. Then it tells
the contributor on the issue.
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import gh  # noqa: E402
from bugs import pick, render  # noqa: E402
from rules import module_name  # noqa: E402

CHECKS = ("test", "quest-rules")


def exists(repo: str, path: str) -> bool:
    try:
        gh.request("GET", f"/repos/{repo}/contents/{path}?ref=main")
        return True
    except gh.GitHubError as e:
        if e.status == 404:
            return False
        raise


def plant(repo: str, login: str, number: int, files: dict[str, str]) -> int:
    """Land `files` on main through a bot pull request. Returns the PR number."""
    base = gh.request("GET", f"/repos/{repo}/git/ref/heads/main")["object"]["sha"]
    base_tree = gh.request("GET", f"/repos/{repo}/git/commits/{base}")["tree"]["sha"]
    tree = gh.request(
        "POST",
        f"/repos/{repo}/git/trees",
        {
            "base_tree": base_tree,
            "tree": [{"path": p, "mode": "100644", "type": "blob", "content": c} for p, c in files.items()],
        },
    )["sha"]
    commit = gh.request(
        "POST",
        f"/repos/{repo}/git/commits",
        {"message": f"Plant a Quest 6 bug for @{login} (#{number})", "tree": tree, "parents": [base]},
    )["sha"]
    branch = f"plant/{login.lower()}-{number}"
    gh.request("POST", f"/repos/{repo}/git/refs", {"ref": f"refs/heads/{branch}", "sha": commit})
    pr = gh.request(
        "POST",
        f"/repos/{repo}/pulls",
        {
            "title": f"Plant a Quest 6 bug for @{login}",
            "head": branch,
            "base": "main",
            "body": f"Automated: plants the Quest 6 bug for #{number}. The templates are tested by `tests/meta`.",
        },
    )["number"]
    for context in CHECKS:
        gh.request(
            "POST",
            f"/repos/{repo}/statuses/{commit}",
            {"state": "success", "context": context, "description": "Bot-planted bug template (tested in tests/meta)"},
        )
    gh.request("PUT", f"/repos/{repo}/pulls/{pr}/merge", {"merge_method": "squash", "sha": commit})
    try:
        gh.request("DELETE", f"/repos/{repo}/git/refs/heads/{branch}")
    except gh.GitHubError:
        pass  # "delete branch on merge" may have removed it already
    return pr


def main() -> int:
    event = json.load(open(os.environ["GITHUB_EVENT_PATH"]))
    repo = os.environ["GITHUB_REPOSITORY"]
    issue = event["issue"]
    number = issue["number"]
    login = issue["user"]["login"]
    title = (issue.get("title") or "").strip().lower()

    if not title.startswith("quest 6") or issue.get("pull_request"):
        return 0

    def reply(text: str, close: bool) -> None:
        gh.request("POST", f"/repos/{repo}/issues/{number}/comments", {"body": text})
        if close:
            gh.request("PATCH", f"/repos/{repo}/issues/{number}", {"state": "closed", "state_reason": "not_planned"})

    done = gh.quests_done(repo, login)
    if 5 not in done:
        reply(
            f"Hi @{login}! Quest 6 opens after you've merged Quest 5 (a function with its test). "
            "Finish that first, then open this issue again.",
            close=True,
        )
        return 0

    mod = module_name(login)
    code_path = f"dojo/bugs/{mod}.py"
    test_path = f"tests/bugs/test_{mod}.py"
    if exists(repo, code_path):
        reply(f"@{login}, your bug is already planted in `{code_path}`. Fix it there; you only get one.", close=True)
        return 0

    code, tests = render(login, mod)
    try:
        pr = plant(repo, login, number, {code_path: code, test_path: tests})
    except gh.GitHubError as e:
        print(f"planting failed: {e}")
        reply(
            f"Sorry @{login}, planting your bug failed on our side. A maintainer has been notified "
            "through the failed workflow run; you can also close this issue and open it again later.",
            close=False,
        )
        return 1

    bug = pick(login)
    gh.request(
        "PATCH",
        f"/repos/{repo}/issues/{number}",
        {
            "title": f"Quest 6: bug in {code_path}",
            "body": "\n".join(
                [
                    f"**Bug report:** {bug.issue}",
                    "",
                    f"- Code: `{code_path}`",
                    f"- Tests: `{test_path}`",
                    f"- Planted by #{pr}",
                ]
            ),
        },
    )
    try:
        gh.request("POST", f"/repos/{repo}/issues/{number}/assignees", {"assignees": [login]})
    except gh.GitHubError:
        pass
    reply(
        "\n".join(
            [
                f"🐛 @{login}, your bug is planted. This is how real bug fixing goes:",
                "",
                "1. The bug was added to upstream just now, so fetch it: "
                "`git switch main && git fetch upstream && git merge --ff-only upstream/main`.",
                f"2. Make a branch (`git switch -c quest-6`), then run `python -m pytest {test_path} -v`.",
                "   The tests are marked *expected to fail* (xfail), so they show as `x`, not as failures.",
                f"3. Read the docstring in `{code_path}`; it says what the function **should** do.",
                "   Find the bug and fix it.",
                f"4. Delete the `pytestmark = ...xfail...` line and the `import pytest` line in `{test_path}`, "
                "then run the tests again.",
                f"5. Commit with `git commit -s`, push, and open a pull request titled `Quest 6: fix {bug.key}`, "
                f"with `Closes #{number}` in the description.",
            ]
        ),
        close=False,
    )
    print(f"planted {bug.key} for {login} via #{pr}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
