#!/usr/bin/env python3
"""Export a Forgejo repo's issues, PRs, comments, reviews, labels and milestones to files.

Usage: issue-archive.py <out-dir>
Env: FORGEJO_URL (e.g. https://git.example.com), REPO (owner/name), TOKEN.

Forgejo push mirrors carry git only, so this export, committed to an `issue-archive` branch,
is how issue history reaches the backup mirror. The output is deterministic (sorted, no fetch
timestamps) so an unchanged tracker produces no commit.
"""
import http.client
import json
import os
import random
import re
import shutil
import sys
import time
import urllib.error
import urllib.request

BASE = f"{os.environ['FORGEJO_URL'].rstrip('/')}/api/v1/repos/{os.environ['REPO']}"
HEADERS = {"Authorization": f"token {os.environ['TOKEN']}"}
PAGE = 50
# Seconds before each further attempt. Together they pass a minute, the time a git host that has
# run out of ports for database connections takes to get them back.
RETRY_WAITS = (5, 15, 45)


class Partial(Exception):
    """A 200 answer with parts missing. A git host that is short of database connections can send one."""


def require(item, **fields):
    for name, kind in fields.items():
        if not isinstance(item, dict) or not isinstance(item.get(name), kind):
            raise Partial(f"the answer has no usable {name}")


def whole_label(lb):
    require(lb, name=str, color=str)


def whole_milestone(m):
    require(m, id=int, title=str, state=str)


def whole_comment(c):
    require(c, id=int, user=dict, body=str, created_at=str)
    require(c["user"], login=str)


def whole_issue(i):
    require(i, number=int, title=str, state=str, user=dict, labels=list, body=str, created_at=str, html_url=str)
    for user in [i["user"], *(i.get("assignees") or [])]:
        require(user, login=str)
    for lb in i["labels"]:
        require(lb, name=str)
    if "/pulls/" in i["html_url"]:
        require(i, pull_request=dict)


def whole_pull(p):
    require(p, head=dict, base=dict, merged=bool)
    require(p["head"], ref=str)
    require(p["base"], ref=str)


def whole_review(r):
    require(r, id=int, state=str)
    # A review asked of a team has no user.
    if r.get("team") is None:
        require(r, user=dict)
        require(r["user"], login=str)


def every(check):
    """The check for a list. An empty one is `[]`; null means the host could not read it."""
    def check_list(data, _total=None):
        if not isinstance(data, list):
            raise Partial("the answer is not a list")
        for item in data:
            check(item)
    return check_list


def get(path, check):
    """One API read, retried on a 5xx, a 429, a timeout, a dropped connection or a partial answer."""
    req = urllib.request.Request(BASE + path, headers=HEADERS)
    waits = iter(RETRY_WAITS)
    while True:
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read())
                total = int(r.headers.get("X-Total-Count") or 0)
            check(data, total)
            return data
        # OSError covers HTTPError, URLError, timeouts and resets; a body cut short is not one.
        except (OSError, http.client.HTTPException, ValueError, Partial) as e:
            refused = isinstance(e, urllib.error.HTTPError) and e.code < 500 and e.code != 429
            wait = next(waits, None)
            if refused or wait is None:
                print(f"GET {path} failed: {e}", file=sys.stderr)
                raise
            # Jitter: the other repos' archives fail at the same moment and must not return at once.
            pause = wait * (1 + random.random() / 2)
            print(f"GET {path} failed: {e}; retrying in {pause:.0f}s", file=sys.stderr)
            time.sleep(pause)


def pages(path, check):
    # Kept in step with ai-review.py._iter_pages; walks past short filtered pages until empty or repeated.
    sep = "&" if "?" in path else "?"
    seen, prev = set(), None

    def check_page(batch, total):
        every(check)(batch)
        if not batch and len(seen) < total:
            raise Partial(f"the list ends after {len(seen)} of {total}")

    for page in range(1, 1001):
        batch = get(f"{path}{sep}limit={PAGE}&page={page}", check_page)
        if not batch or batch == prev:
            return
        fresh = []
        for item in batch:
            item_id = item.get("id") if isinstance(item, dict) else None
            if item_id is not None:
                if item_id in seen:
                    continue
                seen.add(item_id)
            fresh.append(item)
        if not fresh:
            return
        yield from fresh
        if len(batch) > PAGE:
            return
        prev = batch


def slim_user(u):
    return (u or {}).get("login")


def comment_record(c):
    return {"id": c["id"], "user": slim_user(c.get("user")), "created_at": c.get("created_at"),
            "updated_at": c.get("updated_at"), "body": c.get("body", "")}


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60] or "untitled"


def main(out):
    if os.path.isdir(out):
        for name in ("items", "json"):
            shutil.rmtree(os.path.join(out, name), ignore_errors=True)
    os.makedirs(os.path.join(out, "items"), exist_ok=True)
    os.makedirs(os.path.join(out, "json"), exist_ok=True)

    labels = sorted(({"name": lb["name"], "color": lb["color"], "description": lb.get("description", "")}
                     for lb in pages("/labels", whole_label)), key=lambda lb: lb["name"])
    milestones = sorted(({"id": m["id"], "title": m["title"], "description": m.get("description", ""),
                          "state": m["state"], "due_on": m.get("due_on")}
                         for m in pages("/milestones?state=all", whole_milestone)), key=lambda m: m["id"])

    items = []
    for i in pages("/issues?state=all&type=all", whole_issue):
        n = i["number"]
        rec = {
            "number": n, "kind": "pull" if i.get("pull_request") else "issue", "title": i["title"],
            "state": i["state"], "user": slim_user(i.get("user")), "created_at": i.get("created_at"),
            "closed_at": i.get("closed_at"), "labels": sorted(lb["name"] for lb in i["labels"]),
            "milestone": (i.get("milestone") or {}).get("title"),
            "assignees": sorted(slim_user(a) for a in (i.get("assignees") or [])),
            "body": i.get("body", ""),
            "comments": [comment_record(c) for c in pages(f"/issues/{n}/comments", whole_comment)],
        }
        if rec["kind"] == "pull":
            pr = get(f"/pulls/{n}", lambda p, _: whole_pull(p))
            rec.update({"head": pr["head"]["ref"], "base": pr["base"]["ref"], "merged": pr.get("merged"),
                        "merge_commit_sha": pr.get("merge_commit_sha")})
            rec["reviews"] = []
            for r in pages(f"/pulls/{n}/reviews", whole_review):
                review = {"id": r["id"], "user": slim_user(r.get("user")), "state": r.get("state"),
                          "submitted_at": r.get("submitted_at"), "body": r.get("body", ""),
                          "comments": [{"path": c.get("path"), "line": c.get("position"),
                                        **comment_record(c)}
                                       for c in get(f"/pulls/{n}/reviews/{r['id']}/comments", every(whole_comment))]}
                rec["reviews"].append(review)
        items.append(rec)
    items.sort(key=lambda r: r["number"])

    def dump(name, data):
        with open(os.path.join(out, "json", name), "w") as f:
            json.dump(data, f, indent=1, sort_keys=True, ensure_ascii=False)
            f.write("\n")

    dump("labels.json", labels)
    dump("milestones.json", milestones)
    dump("items.json", items)

    index = [f"# Issue and PR archive for {os.environ['REPO']}", "",
             "Generated nightly from the primary Forgejo; do not edit. `json/` holds the full records.", "",
             "| # | Kind | State | Title |", "| --- | --- | --- | --- |"]
    for r in items:
        fname = f"{r['number']:04d}-{slug(r['title'])}.md"
        index.append(f"| {r['number']} | {r['kind']} | {r['state']} | [{r['title']}](items/{fname}) |")
        lines = [f"# #{r['number']} {r['title']}", "",
                 f"- Kind: {r['kind']}, state: {r['state']}, by {r['user']}, created {r['created_at']}",
                 f"- Labels: {', '.join(r['labels']) or 'none'}; milestone: {r['milestone'] or 'none'}"]
        if r["kind"] == "pull":
            lines.append(f"- {r['head']} -> {r['base']}, merged: {r['merged']}")
        lines += ["", r["body"] or "_(no description)_", ""]
        for c in r["comments"]:
            lines += [f"## {c['user']}, {c['created_at']}", "", c["body"], ""]
        for rv in r.get("reviews", []):
            lines += [f"## Review by {rv['user']} ({rv['state']}), {rv['submitted_at']}", "", rv["body"] or "", ""]
            for c in rv["comments"]:
                lines += [f"- `{c['path']}`: {c['body']}"]
            lines.append("")
        with open(os.path.join(out, "items", fname), "w") as f:
            f.write("\n".join(lines).rstrip() + "\n")
    with open(os.path.join(out, "README.md"), "w") as f:
        f.write("\n".join(index) + "\n")
    print(f"exported {len(items)} issues and PRs")


if __name__ == "__main__":
    main(sys.argv[1])
