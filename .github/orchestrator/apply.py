#!/usr/bin/env python3
"""Apply .github/orchestrator/manifest.json to GitHub issues.

The cloud agent token cannot edit issues. This script runs in GitHub Actions
with the workflow token. It is idempotent: markers in bodies and comments
are not applied twice.

Usage:
  python3 .github/orchestrator/apply.py --check
  GH_TOKEN=... REPO=owner/name python3 .github/orchestrator/apply.py
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = Path(__file__).with_name("manifest.json")
API = "https://api.github.com"
CLOSES_RE = re.compile(
    r"(?i)(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)\b"
)
BRANCH_RE = re.compile(r"^issue-(\d+)(?:-|$)")
PLACEHOLDER_RE = re.compile(r"\{\{issue:([a-z0-9-]+)\}\}")
ISSUE_KEY_RE = re.compile(r"<!-- orch:issue:([a-z0-9-]+) -->")
STATUS_TODO = "status:todo"
STATUS_PROGRESS = "status:in-progress"
STATUS_BLOCKED = "status:blocked"


class ApiError(RuntimeError):
    def __init__(self, code: int, body: str, method: str, path: str) -> None:
        super().__init__(f"HTTP {code} {method} {path}: {body[:400]}")
        self.code = code
        self.body = body
        self.fatal = code == 403 and "not accessible" in body.lower()


def parse_closes(text: str) -> set[int]:
    return {int(match.group(1)) for match in CLOSES_RE.finditer(text or "")}


def issue_no_from_branch(name: str) -> int | None:
    match = BRANCH_RE.match(name or "")
    if match is None:
        return None
    return int(match.group(1))


def parse_time(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def check_manifest(manifest: dict) -> None:
    markers: list[str] = []
    keys: set[str] = set()
    for item in manifest.get("create_issues", []):
        marker = item["marker"]
        match = re.fullmatch(r"<!-- orch:issue:([a-z0-9-]+) -->", marker)
        if match is None:
            raise SystemExit(f"bad create marker {marker}")
        if marker not in item["body"]:
            raise SystemExit(f"create body missing marker {marker}")
        found = ISSUE_KEY_RE.findall(item["body"])
        if found != [match.group(1)]:
            raise SystemExit(f"marker/key mismatch for {marker}: {found}")
        keys.add(found[0])
        markers.append(marker)
    for patch in manifest.get("body_patches", []):
        if patch["marker"] not in patch["prepend"]:
            raise SystemExit(f"patch prepend missing {patch['marker']}")
        markers.append(patch["marker"])
    for comment in manifest.get("comments", []):
        if comment["marker"] not in comment["body"]:
            raise SystemExit(f"comment missing {comment['marker']}")
        markers.append(comment["marker"])
    for item in manifest.get("close_issues", []):
        if item["marker"] not in item["comment"]:
            raise SystemExit(f"close comment missing {item['marker']}")
        markers.append(item["marker"])
    if len(markers) != len(set(markers)):
        raise SystemExit("duplicate orch markers")
    referenced = {
        match
        for text in [
            *(patch["prepend"] for patch in manifest.get("body_patches", [])),
            *(comment["body"] for comment in manifest.get("comments", [])),
        ]
        for match in PLACEHOLDER_RE.findall(text)
    }
    missing = referenced - keys
    if missing:
        raise SystemExit(f"unknown issue placeholders: {sorted(missing)}")
    for label in manifest.get("labels", []):
        if not label.get("name") or not label.get("color"):
            raise SystemExit(f"bad label {label}")
    assert parse_closes("Closes #3\nFixes #12") == {3, 12}
    assert parse_closes("이슈 #3만 언급") == set()
    assert issue_no_from_branch("issue-3-kr-mapping") == 3
    assert issue_no_from_branch("cursor/orch-roadmap-fba7") is None
    print(
        f"manifest ok: {len(manifest.get('create_issues', []))} new issues, "
        f"{len(manifest.get('body_patches', []))} patches, "
        f"{len(manifest.get('comments', []))} comments"
    )


class Client:
    def __init__(self, token: str, repo: str) -> None:
        self.token = token
        self.repo = repo
        self.fatal = False

    def request(self, method: str, path: str, body: dict | None = None, allow: set[int] | None = None):
        if self.fatal:
            raise ApiError(403, "stopped after fatal permission error", method, path)
        data = None if body is None else json.dumps(body).encode()
        last_error: ApiError | None = None
        for attempt in range(4):
            req = urllib.request.Request(
                API + path,
                data=data,
                method=method,
                headers={
                    "Authorization": f"Bearer {self.token}",
                    "Accept": "application/vnd.github+json",
                    "User-Agent": "ptcg101-orchestrator",
                    "X-GitHub-Api-Version": "2022-11-28",
                    "Content-Type": "application/json",
                },
            )
            try:
                with urllib.request.urlopen(req) as response:
                    raw = response.read().decode()
                    parsed = json.loads(raw) if raw else None
                    return response.status, parsed
            except urllib.error.HTTPError as error:
                err_body = error.read().decode()
                api_error = ApiError(error.code, err_body, method, path)
                if allow and error.code in allow:
                    return error.code, err_body
                if api_error.fatal:
                    self.fatal = True
                    raise api_error
                if error.code in {500, 502, 503, 504} or (
                    error.code == 403 and "rate limit" in err_body.lower()
                ):
                    last_error = api_error
                    time.sleep(2**attempt)
                    continue
                if error.code == 422 and "already_exists" in err_body:
                    return error.code, err_body
                raise api_error
        assert last_error is not None
        raise last_error

    def paginate(self, path: str) -> list:
        items: list = []
        page = 1
        while True:
            join = "&" if "?" in path else "?"
            _, data = self.request("GET", f"{path}{join}per_page=100&page={page}")
            if not data:
                break
            items.extend(data)
            if len(data) < 100:
                break
            page += 1
        return items


def label_names(issue: dict) -> set[str]:
    return {label["name"] for label in issue.get("labels", [])}


def issue_map(issues: list[dict]) -> dict[int, dict]:
    return {issue["number"]: issue for issue in issues if "pull_request" not in issue}


def key_index(issues: list[dict]) -> dict[str, int]:
    found: dict[str, int] = {}
    for issue in issues:
        if "pull_request" in issue:
            continue
        for key in ISSUE_KEY_RE.findall(issue.get("body") or ""):
            found[key] = issue["number"]
    return found


def resolve(text: str, keys: dict[str, int]) -> str:
    def replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in keys:
            known = ", ".join(sorted(keys)) or "(none)"
            raise SystemExit(f"missing created issue for {key}; known keys: {known}")
        return str(keys[key])

    return PLACEHOLDER_RE.sub(replace, text)


def ensure_labels(client: Client, labels: list[dict]) -> None:
    for label in labels:
        code, _ = client.request(
            "POST",
            f"/repos/{client.repo}/labels",
            {
                "name": label["name"],
                "color": label["color"],
                "description": label.get("description", ""),
            },
            allow={422},
        )
        print(f"label {label['name']}: {code}")


def create_issues(client: Client, specs: list[dict], issues: list[dict]) -> dict[str, int]:
    """Create missing issues. Returns marker keys for issues created in this run.

    A list call immediately after creation can still show the previous page,
    so callers must keep these numbers instead of reloading the list.
    """
    made: dict[str, int] = {}
    bodies = [(issue.get("body") or "") for issue in issues if "pull_request" not in issue]
    for spec in specs:
        match = ISSUE_KEY_RE.search(spec["body"])
        key = match.group(1) if match else ""
        if any(spec["marker"] in body for body in bodies):
            print(f"skip existing {spec['marker']}", flush=True)
            continue
        _, created = client.request(
            "POST",
            f"/repos/{client.repo}/issues",
            {"title": spec["title"], "body": spec["body"], "labels": spec["labels"]},
        )
        number = created["number"]
        titled = f"[{number}] {spec['title']}"
        client.request(
            "PATCH",
            f"/repos/{client.repo}/issues/{number}",
            {"title": titled},
        )
        print(f"created #{number} {titled}", flush=True)
        if key:
            made[key] = number
        bodies.append(spec["body"])
        time.sleep(0.3)
    return made


def apply_patches(client: Client, patches: list[dict], issues: dict[int, dict], keys: dict[str, int]) -> None:
    for patch in patches:
        number = patch["number"]
        issue = issues.get(number)
        if issue is None:
            print(f"skip patch, missing issue #{number}")
            continue
        body = issue.get("body") or ""
        if patch["marker"] in body:
            print(f"skip patch #{number}")
            continue
        prepend = resolve(patch["prepend"], keys).rstrip() + "\n\n"
        client.request(
            "PATCH",
            f"/repos/{client.repo}/issues/{number}",
            {"body": prepend + body},
        )
        print(f"patched #{number}")
        time.sleep(0.2)


def existing_comment_bodies(client: Client, number: int) -> list[str]:
    comments = client.paginate(f"/repos/{client.repo}/issues/{number}/comments?")
    return [comment.get("body") or "" for comment in comments]


def apply_comments(client: Client, comments: list[dict], keys: dict[str, int]) -> None:
    for comment in comments:
        number = comment["number"]
        bodies = existing_comment_bodies(client, number)
        if any(comment["marker"] in body for body in bodies):
            print(f"skip comment #{number}")
            continue
        client.request(
            "POST",
            f"/repos/{client.repo}/issues/{number}/comments",
            {"body": resolve(comment["body"], keys)},
        )
        print(f"commented #{number}")
        time.sleep(0.2)


def close_issues(client: Client, specs: list[dict], issues: dict[int, dict]) -> None:
    for spec in specs:
        number = spec["number"]
        issue = issues.get(number)
        if issue is None:
            _, fetched = client.request("GET", f"/repos/{client.repo}/issues/{number}")
            if not isinstance(fetched, dict):
                print(f"skip close, missing issue #{number}")
                continue
            issue = fetched
        marker = spec["marker"]
        bodies = existing_comment_bodies(client, number)
        if marker not in (issue.get("body") or "") and not any(marker in body for body in bodies):
            code, _ = client.request(
                "POST",
                f"/repos/{client.repo}/issues/{number}/comments",
                {"body": spec["comment"]},
                allow={403},
            )
            print(f"close comment #{number}" if code != 403 else f"close comment #{number} forbidden")
            time.sleep(0.2)
        if issue.get("state") == "closed":
            print(f"skip close #{number}")
            continue
        code, _ = client.request(
            "PATCH",
            f"/repos/{client.repo}/issues/{number}",
            {"state": "closed", "state_reason": "completed"},
            allow={403},
        )
        print(f"closed #{number}" if code != 403 else f"close #{number} forbidden")
        time.sleep(0.2)


def retitle_issues(client: Client, specs: list[dict], issues: dict[int, dict]) -> None:
    for spec in specs:
        number = spec["number"]
        issue = issues.get(number)
        if issue is None or issue.get("state") == "closed":
            print(f"skip retitle #{number}")
            continue
        title = spec["title"]
        if issue.get("title") == title:
            print(f"skip retitle #{number}")
            continue
        client.request("PATCH", f"/repos/{client.repo}/issues/{number}", {"title": title})
        print(f"retitled #{number}")
        time.sleep(0.2)


def add_labels(client: Client, number: int, labels: list[str]) -> None:
    if not labels:
        return
    client.request(
        "POST",
        f"/repos/{client.repo}/issues/{number}/labels",
        {"labels": labels},
    )


def remove_label(client: Client, number: int, label: str) -> None:
    encoded = urllib.parse.quote(label, safe="")
    client.request(
        "DELETE",
        f"/repos/{client.repo}/issues/{number}/labels/{encoded}",
        allow={404},
    )


def set_priority_labels(client: Client, ops: list[dict]) -> None:
    for op in ops:
        add_labels(client, op["number"], op["labels"])
        print(f"labels #{op['number']} += {', '.join(op['labels'])}")
        time.sleep(0.15)


def list_branches(client: Client) -> list[dict]:
    return client.paginate(f"/repos/{client.repo}/branches?")


def branch_commit_time(client: Client, name: str) -> datetime | None:
    encoded = urllib.parse.quote(name, safe="")
    _, data = client.request("GET", f"/repos/{client.repo}/branches/{encoded}")
    commit = (data or {}).get("commit", {}).get("commit", {})
    stamp = (commit.get("committer") or {}).get("date") or (commit.get("author") or {}).get("date")
    return parse_time(stamp)


def open_pr_issue_numbers(client: Client) -> set[int]:
    pulls = client.paginate(f"/repos/{client.repo}/pulls?state=open")
    found: set[int] = set()
    for pull in pulls:
        text = f"{pull.get('title') or ''}\n{pull.get('body') or ''}"
        found.update(parse_closes(text))
    return found


def commit_time(commit: dict) -> datetime | None:
    inner = commit.get("commit") or {}
    stamp = (inner.get("committer") or {}).get("date") or (inner.get("author") or {}).get("date")
    return parse_time(stamp)


def active_issue_branches(client: Client, main_sha: str) -> dict[int, datetime]:
    active: dict[int, datetime] = {}
    for branch in list_branches(client):
        number = issue_no_from_branch(branch.get("name") or "")
        if number is None:
            continue
        commit = branch.get("commit") or {}
        if commit.get("sha") == main_sha:
            continue
        when = commit_time(commit) or branch_commit_time(client, branch["name"])
        if when is None:
            continue
        previous = active.get(number)
        if previous is None or when > previous:
            active[number] = when
    return active


def latest_progress_label(client: Client, number: int) -> datetime | None:
    events = client.paginate(f"/repos/{client.repo}/issues/{number}/events?")
    latest: datetime | None = None
    for event in events:
        if event.get("event") != "labeled":
            continue
        if (event.get("label") or {}).get("name") != STATUS_PROGRESS:
            continue
        when = parse_time(event.get("created_at"))
        if when is not None and (latest is None or when > latest):
            latest = when
    return latest


def sync_status(client: Client, stale_minutes: int) -> None:
    issues = issue_map(client.paginate(f"/repos/{client.repo}/issues?state=all"))
    _, main = client.request("GET", f"/repos/{client.repo}/commits/main")
    main_sha = main["sha"]
    referenced = open_pr_issue_numbers(client)
    branches = active_issue_branches(client, main_sha)
    now = datetime.now(timezone.utc)
    stale_after = timedelta(minutes=stale_minutes)
    print(
        "health: "
        f"open PRs reference {sorted(referenced) or '-'}, "
        f"branches {sorted(branches) or '-'}"
    )
    for number, issue in sorted(issues.items()):
        labels = label_names(issue)
        if issue.get("state") == "closed":
            for label in (STATUS_TODO, STATUS_PROGRESS):
                if label in labels:
                    remove_label(client, number, label)
                    print(f"closed #{number}: removed {label}")
            continue
        if STATUS_BLOCKED in labels:
            continue
        branch_when = branches.get(number)
        branch_fresh = branch_when is not None and now - branch_when < stale_after
        if number in referenced or branch_fresh:
            if STATUS_TODO in labels:
                remove_label(client, number, STATUS_TODO)
            if STATUS_PROGRESS not in labels:
                add_labels(client, number, [STATUS_PROGRESS])
                print(f"#{number} -> {STATUS_PROGRESS}")
            continue
        if STATUS_PROGRESS not in labels:
            continue
        started = latest_progress_label(client, number)
        raw_comments = client.paginate(f"/repos/{client.repo}/issues/{number}/comments?")
        recent_human = False
        for comment in raw_comments:
            if "<!-- orch:" in (comment.get("body") or ""):
                continue
            when = parse_time(comment.get("created_at"))
            if when is not None and now - when < stale_after:
                recent_human = True
        if recent_human:
            continue
        if started is not None and now - started < stale_after:
            continue
        if started is None:
            continue
        marker = f"<!-- orch:reset-{number}-{now.strftime('%Y%m%d%H%M')} -->"
        bodies = [comment.get("body") or "" for comment in raw_comments]
        if any(marker in body for body in bodies):
            continue
        remove_label(client, number, STATUS_PROGRESS)
        add_labels(client, number, [STATUS_TODO])
        client.request(
            "POST",
            f"/repos/{client.repo}/issues/{number}/comments",
            {
                "body": (
                    f"{marker}\n"
                    f"`{STATUS_PROGRESS}`로 둔 뒤 {stale_minutes}분 동안 커밋, PR, 댓글이 없어 "
                    f"`{STATUS_TODO}`로 되돌립니다. 이어서 할 분은 다시 집어 주세요."
                )
            },
        )
        print(f"reset stale #{number}")


def main(argv: list[str]) -> int:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if "--check" in argv:
        check_manifest(manifest)
        return 0
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    repo = os.environ.get("REPO")
    if not token or not repo:
        print("GH_TOKEN and REPO are required", file=sys.stderr)
        return 2
    client = Client(token, repo)
    summary: list[str] = []
    try:
        ensure_labels(client, manifest.get("labels", []))
        raw_issues = client.paginate(f"/repos/{repo}/issues?state=all")
        keys = key_index(raw_issues)
        keys.update(create_issues(client, manifest.get("create_issues", []), raw_issues))
        issues = issue_map(raw_issues)
        apply_patches(client, manifest.get("body_patches", []), issues, keys)
        apply_comments(client, manifest.get("comments", []), keys)
        close_issues(client, manifest.get("close_issues", []), issues)
        retitle_issues(client, manifest.get("retitles", []), issues)
        set_priority_labels(client, manifest.get("add_labels", []))
        health = manifest.get("health_check") or {}
        if health.get("enabled", True):
            sync_status(client, int(health.get("stale_in_progress_minutes", 60)))
        summary.append(f"keys: {', '.join(f'{k}=#{n}' for k, n in sorted(keys.items(), key=lambda item: item[1]))}")
    except ApiError as error:
        print(error, file=sys.stderr)
        if error.fatal:
            print(
                "워크플로 토큰에 이슈 쓰기 권한이 없습니다. "
                "저장소 Actions 권한을 Read and write로 올려야 합니다.",
                file=sys.stderr,
            )
        return 1
    step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary:
        Path(step_summary).write_text("\n".join(summary) + "\n", encoding="utf-8")
    print("\n".join(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
