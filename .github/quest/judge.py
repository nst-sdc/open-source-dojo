"""Judge quest pull requests. Never runs a contributor's code.

nst-sdc does not allow `pull_request_target`, so this runs from `main` in two ways:

  * `workflow_run`, after the `test` workflow finishes for a pull request:
    judges the open pull requests whose head is that commit.
  * every five minutes (and on demand): a sweep that reads every open pull
    request in one GraphQL query and judges only those whose head, title,
    description or labels changed since the last verdict, or that have none
    yet. A short fingerprint of those is kept in the status description.

For each pull request it reads the PR through the API, applies rules.check, then:
  * labels the PR with its quest and keeps one bot comment up to date,
  * turns on auto-merge when the rules pass, so GitHub merges it once tests pass too,
  * sets the `quest-rules` commit status on the PR head (a required check), last.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import gh  # noqa: E402
from rules import LAST_QUEST, QUESTS, ChangedFile, check, next_quest, paths_for  # noqa: E402

MARKER = "<!-- dojo-quest-bot -->"
STATUS_CONTEXT = "quest-rules"
MAINTENANCE_LABEL = "maintenance"

OPEN_PRS = """query($owner: String!, $name: String!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    pullRequests(states: OPEN, first: 50, after: $cursor) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number title body headRefOid baseRefName
        author { __typename login }
        labels(first: 20) { nodes { name } }
        commits(last: 1) { nodes { commit { status { context(name: "quest-rules") { description } } } } }
      }
    }
  }
}"""


def fingerprint(head: str, title: str, body: str, labels: list[str], base: str = "") -> str:
    """Changes whenever anything the verdict depends on changes (quest-N labels are the bot's own)."""
    own = sorted(lbl for lbl in labels if not lbl.startswith("quest-"))
    raw = "\n".join([head, title or "", body or "", ",".join(own), base or ""])
    return hashlib.sha256(raw.encode()).hexdigest()[:10]


def open_prs(repo: str) -> list[dict]:
    owner, name = repo.split("/")
    out: list[dict] = []
    cursor = None
    for _ in range(20):
        page = gh.graphql(OPEN_PRS, {"owner": owner, "name": name, "cursor": cursor})["repository"]["pullRequests"]
        out.extend(page["nodes"])
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    return out


def needs_judging(node: dict, fp: str) -> bool:
    commits = node["commits"]["nodes"]
    status = commits[0]["commit"]["status"] if commits else None
    desc = ((status or {}).get("context") or {}).get("description") or ""
    return not desc.endswith(f"[{fp}]")


def main() -> int:
    event = json.load(open(os.environ["GITHUB_EVENT_PATH"]))
    repo = os.environ["GITHUB_REPOSITORY"]
    only_sha = None
    if os.environ.get("GITHUB_EVENT_NAME") == "workflow_run":
        run = event["workflow_run"]
        if run.get("event") != "pull_request":
            print("test ran for a push, not a pull request; nothing to judge")
            return 0
        only_sha = run["head_sha"]

    judged = 0
    for node in open_prs(repo):
        if (node.get("author") or {}).get("__typename") == "Bot":
            continue
        labels = [lbl["name"] for lbl in node["labels"]["nodes"]]
        fp = fingerprint(node["headRefOid"], node["title"], node["body"], labels, node.get("baseRefName") or "")
        if only_sha is not None and node["headRefOid"] != only_sha:
            continue
        if only_sha is None and not needs_judging(node, fp):
            continue
        try:
            judge(repo, node["number"], fp)
            judged += 1
        except gh.GitHubError as e:
            print(f"#{node['number']}: {e}")
    print(f"judged {judged} pull request(s)")
    return 0


def set_status(repo: str, sha: str, ok: bool, text: str, fp: str, url: str = "") -> None:
    """`url` is where a click on the check goes: the bot's comment, so the feedback is one click away."""
    data = {"state": "success" if ok else "failure", "context": STATUS_CONTEXT, "description": f"{text[:120]} [{fp}]"}
    if url:
        data["target_url"] = url
    gh.request("POST", f"/repos/{repo}/statuses/{sha}", data)


def judge(repo: str, number: int, fp: str) -> None:
    pr = gh.request("GET", f"/repos/{repo}/pulls/{number}")
    if pr.get("state") != "open":
        return
    login = pr["user"]["login"]
    head_sha = pr["head"]["sha"]
    head_repo = pr["head"]["repo"]["full_name"] if pr["head"].get("repo") else repo

    if MAINTENANCE_LABEL in {lbl["name"] for lbl in pr.get("labels", [])}:
        # Only people with triage access or more can add labels, so this marks a maintainer's change.
        disable_auto_merge(pr["node_id"])
        set_status(repo, head_sha, True, "Maintenance change: reviewed by a maintainer, not a quest", fp)
        print(f"#{number}: maintenance PR, not judged as a quest")
        return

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
        base=pr["base"]["ref"],
        default_branch=pr["base"]["repo"]["default_branch"],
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

    comment_url = gh.upsert_comment(repo, number, MARKER, comment(login, verdict, done))

    if verdict.ok:
        enable_auto_merge(repo, number, pr["node_id"])
    else:
        disable_auto_merge(pr["node_id"])
    summary = (
        f"Quest {verdict.quest}: rules pass"
        if verdict.ok
        else f"{len(verdict.problems)} thing(s) to fix; see the bot comment"
    )
    # Last, so a verdict is only recorded (and its fingerprint skipped by the sweep) once everything else is done.
    set_status(repo, head_sha, verdict.ok, summary, fp, comment_url)
    print(f"#{number}: " + json.dumps({"quest": verdict.quest, "ok": verdict.ok, "problems": verdict.problems}))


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
                    "For Quest 6, pick a broken function in `dojo/bugs/broken/` and report it with the "
                    "**Quest 6: report a bug** issue template."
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
            "Push fixes to the same branch; I check again once the tests finish. If you only edit the "
            "title or description, I re-check within a few minutes. No need to open a new pull request.",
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
