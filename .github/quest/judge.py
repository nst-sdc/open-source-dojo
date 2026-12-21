"""Judge a quest pull request (runs from pull_request_target, never runs PR code).

Reads the PR through the API, applies rules.check, then:
  * sets the `quest-rules` commit status on the PR head (a required check),
  * labels the PR with its quest and keeps one bot comment up to date,
  * turns on auto-merge when the rules pass, so GitHub merges it once tests pass too.
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import gh  # noqa: E402
from rules import LAST_QUEST, QUESTS, ChangedFile, check, next_quest, paths_for  # noqa: E402

MARKER = "<!-- dojo-quest-bot -->"
STATUS_CONTEXT = "quest-rules"
MAINTENANCE_LABEL = "maintenance"


def main() -> int:
    event = json.load(open(os.environ["GITHUB_EVENT_PATH"]))
    repo = os.environ["GITHUB_REPOSITORY"]
    pr = event["pull_request"]
    number = pr["number"]
    login = pr["user"]["login"]
    head_sha = pr["head"]["sha"]
    head_repo = pr["head"]["repo"]["full_name"] if pr["head"].get("repo") else repo

    if pr["user"].get("type") == "Bot" or pr.get("state") != "open":
        print("Not a contributor PR; nothing to judge.")
        return 0

    if MAINTENANCE_LABEL in {lbl["name"] for lbl in pr.get("labels", [])}:
        # Only people with triage access or more can add labels, so this marks a maintainer's change.
        gh.request(
            "POST",
            f"/repos/{repo}/statuses/{head_sha}",
            {
                "state": "success",
                "context": STATUS_CONTEXT,
                "description": "Maintenance change: reviewed by a maintainer, not a quest",
            },
        )
        disable_auto_merge(pr["node_id"])
        print("maintenance PR: not judged as a quest")
        return 0

    raw_files = gh.paged(f"/repos/{repo}/pulls/{number}/files")
    files = [ChangedFile(f["filename"], f["status"], f.get("changes", 0)) for f in raw_files]
    contents: dict[str, str] = {}
    for f in files:
        if f.status in ("added", "modified") and len(contents) < 5:
            try:
                contents[f.filename] = gh.request(
                    "GET", f"/repos/{head_repo}/contents/{f.filename}?ref={head_sha}", raw=True
                )
            except gh.GitHubError as e:
                print(f"could not read {f.filename}: {e}")
    commits = [c["commit"]["message"] for c in gh.paged(f"/repos/{repo}/pulls/{number}/commits")]
    done = gh.quests_done(repo, login)

    verdict = check(
        login=login,
        title=pr.get("title") or "",
        body=pr.get("body") or "",
        files=files,
        contents=contents,
        commit_messages=commits,
        done=done,
    )

    if verdict.quest in QUESTS:
        for q, name in QUESTS.items():
            gh.ensure_label(repo, f"quest-{q}", "7057ff", f"Quest {q}: {name}")
        labels = {lbl["name"] for lbl in pr.get("labels", [])}
        stale = [lbl for lbl in labels if lbl.startswith("quest-") and lbl != f"quest-{verdict.quest}"]
        for lbl in stale:
            try:
                gh.request("DELETE", f"/repos/{repo}/issues/{number}/labels/{lbl}")
            except gh.GitHubError:
                pass
        gh.request("POST", f"/repos/{repo}/issues/{number}/labels", {"labels": [f"quest-{verdict.quest}"]})

    gh.request(
        "POST",
        f"/repos/{repo}/statuses/{head_sha}",
        {
            "state": "success" if verdict.ok else "failure",
            "context": STATUS_CONTEXT,
            "description": (
                f"Quest {verdict.quest}: rules pass"
                if verdict.ok
                else f"{len(verdict.problems)} thing(s) to fix; see the bot comment"
            )[:140],
        },
    )

    gh.upsert_comment(repo, number, MARKER, comment(login, verdict, done))

    if verdict.ok:
        enable_auto_merge(repo, number, pr["node_id"])
    else:
        disable_auto_merge(pr["node_id"])
    print(json.dumps({"quest": verdict.quest, "ok": verdict.ok, "problems": verdict.problems}, indent=1))
    return 0


def comment(login: str, verdict, done: set[int]) -> str:
    lines = [MARKER]
    if verdict.ok:
        lines += [
            f"### ✅ Quest {verdict.quest}: {QUESTS[verdict.quest]}, rules pass",
            "",
            f"Nice work, @{login}. This merges by itself as soon as the **test** check is green.",
            "If the tests fail, open the check's log, fix it on the same branch and push again.",
        ]
        after = next_quest(done | {verdict.quest})
        if after:
            lines += ["", f"**Next:** Quest {after}, {QUESTS[after]}. See the README for how."]
            if after == 6:
                lines += [
                    "For Quest 6, open an issue with the **Quest 6: give me a bug** template "
                    "and the bot plants your bug."
                ]
        else:
            lines += ["", "🏆 That's the last quest. You're ready for a real project's issue tracker."]
    else:
        title = f"Quest {verdict.quest}" if verdict.quest else "This pull request"
        lines += [f"### 🛠️ {title}: a few things to fix", ""]
        lines += [f"- {p}" for p in verdict.problems]
        if verdict.quest in QUESTS and verdict.quest != 2:
            want = paths_for(verdict.quest, login)
            if want:
                lines += ["", "Files for this quest: " + ", ".join(f"`{p}`" for p in want) + "."]
        lines += [
            "",
            "Push fixes to the same branch; I check again on every push. Edit the title or "
            "description and I re-check too. No need to open a new pull request.",
        ]
    lines += ["", f"<sub>Quests cleared so far: {len(done)}/{LAST_QUEST}</sub>"]
    return "\n".join(lines)


ENABLE = """mutation($id: ID!) {
  enablePullRequestAutoMerge(input: {pullRequestId: $id, mergeMethod: SQUASH}) { clientMutationId }
}"""
DISABLE = """mutation($id: ID!) {
  disablePullRequestAutoMerge(input: {pullRequestId: $id}) { clientMutationId }
}"""


def enable_auto_merge(repo: str, number: int, node_id: str) -> None:
    try:
        gh.graphql(ENABLE, {"id": node_id})
        print("auto-merge enabled")
    except gh.GitHubError as e:
        # "clean status" means every required check already passed: merge now.
        if "clean status" in e.body or "is in clean status" in e.body:
            gh.request("PUT", f"/repos/{repo}/pulls/{number}/merge", {"merge_method": "squash"})
            print("merged directly (checks were already green)")
        else:
            print(f"could not enable auto-merge: {e}")


def disable_auto_merge(node_id: str) -> None:
    try:
        gh.graphql(DISABLE, {"id": node_id})
    except gh.GitHubError:
        pass  # it was not enabled


if __name__ == "__main__":
    sys.exit(main())
