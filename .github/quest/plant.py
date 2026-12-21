"""Plant a contributor's Quest 6 bug (runs on `issues: opened`, never runs contributor code).

Writes dojo/bugs/<module>.py and tests/bugs/test_<module>.py into the checkout;
the workflow then commits and pushes them with the deploy key. Prints the
outcome as JSON for the workflow, and comments on the issue.
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import gh  # noqa: E402
from bugs import pick, render  # noqa: E402
from rules import module_name  # noqa: E402


def main() -> int:
    event = json.load(open(os.environ["GITHUB_EVENT_PATH"]))
    repo = os.environ["GITHUB_REPOSITORY"]
    issue = event["issue"]
    number = issue["number"]
    login = issue["user"]["login"]
    title = (issue.get("title") or "").strip().lower()
    out = os.environ.get("GITHUB_OUTPUT")

    def finish(planted: bool) -> int:
        if out:
            with open(out, "a") as fh:
                fh.write(f"planted={'true' if planted else 'false'}\n")
        return 0

    if not title.startswith("quest 6"):
        return finish(False)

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
        return finish(False)

    mod = module_name(login)
    code_path = f"dojo/bugs/{mod}.py"
    test_path = f"tests/bugs/test_{mod}.py"
    if os.path.exists(code_path):
        reply(
            f"@{login}, your bug is already planted in `{code_path}`. Fix it there; " "you only get one.",
            close=True,
        )
        return finish(False)

    code, tests = render(login, mod)
    os.makedirs(os.path.dirname(code_path), exist_ok=True)
    os.makedirs(os.path.dirname(test_path), exist_ok=True)
    with open(code_path, "w") as fh:
        fh.write(code)
    with open(test_path, "w") as fh:
        fh.write(tests)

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
                    "",
                    "Assigned to the person who opened this issue.",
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
                "1. Sync your fork first: `git fetch upstream && git switch main && git merge upstream/main`.",
                f"2. Make a branch, then run the tests: `python -m pytest {test_path} -p no:cacheprovider`.",
                "   They're marked *expected to fail* (xfail), so they show as `x`, not as failures.",
                f"3. Read the docstring in `{code_path}`; it says what the function **should** do.",
                "   Find the bug and fix it.",
                f"4. Delete the `pytestmark = ...xfail...` line in `{test_path}` and run the tests again. All green?",
                f"5. Commit with `git commit -s`, push, and open a pull request titled `Quest 6: fix {bug.key}` "
                f"with `Closes #{number}` in the description.",
            ]
        ),
        close=False,
    )
    print(f"planted {bug.key} for {login}")
    return finish(True)


if __name__ == "__main__":
    sys.exit(main())
