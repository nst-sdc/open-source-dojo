"""A tiny GitHub API client on the standard library, for the quest workflows."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request

API = os.environ.get("GITHUB_API_URL", "https://api.github.com")


class GitHubError(Exception):
    def __init__(self, status: int, body: str):
        super().__init__(f"GitHub API {status}: {body[:300]}")
        self.status = status
        self.body = body


def request(method: str, path: str, data: object | None = None, *, raw: bool = False) -> object:
    url = path if path.startswith("http") else API + path
    headers = {
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Accept": "application/vnd.github.raw" if raw else "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "open-source-dojo-quest-bot",
    }
    body = None
    if data is not None:
        body = json.dumps(data).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            text = resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        raise GitHubError(e.code, e.read().decode("utf-8", "replace")) from None
    if raw:
        return text
    return json.loads(text) if text else None


def paged(path: str, limit: int = 1000) -> list:
    out: list = []
    page = 1
    sep = "&" if "?" in path else "?"
    while len(out) < limit:
        chunk = request("GET", f"{path}{sep}per_page=100&page={page}")
        if not chunk:
            break
        out.extend(chunk)
        if len(chunk) < 100:
            break
        page += 1
    return out


def graphql(query: str, variables: dict) -> dict:
    res = request("POST", "/graphql", {"query": query, "variables": variables})
    if res.get("errors"):
        raise GitHubError(200, json.dumps(res["errors"]))
    return res["data"]


def quests_done(repo: str, login: str) -> set[int]:
    """Quest numbers this login has merged, read from the quest-N labels on their merged PRs."""
    q = urllib.parse.quote(f"repo:{repo} is:pr is:merged author:{login}")
    items = request("GET", f"/search/issues?q={q}&per_page=100")["items"]
    done: set[int] = set()
    for item in items:
        for label in item.get("labels", []):
            name = label.get("name", "")
            if name.startswith("quest-") and name[6:].isdigit():
                done.add(int(name[6:]))
    return done


def ensure_label(repo: str, name: str, color: str, description: str) -> None:
    try:
        request("POST", f"/repos/{repo}/labels", {"name": name, "color": color, "description": description})
    except GitHubError as e:
        if e.status != 422:  # 422 = already exists
            raise


def upsert_comment(repo: str, number: int, marker: str, body: str) -> str:
    """Write the bot's one comment on a pull request and return its web address."""
    for c in paged(f"/repos/{repo}/issues/{number}/comments"):
        if marker in (c.get("body") or "") and c.get("user", {}).get("type") == "Bot":
            saved = request("PATCH", f"/repos/{repo}/issues/comments/{c['id']}", {"body": body})
            break
    else:
        saved = request("POST", f"/repos/{repo}/issues/{number}/comments", {"body": body})
    return saved.get("html_url", "") if isinstance(saved, dict) else ""
