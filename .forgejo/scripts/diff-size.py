#!/usr/bin/env python3
"""Fail a PR that changes more than LIMIT lines outside tests and lockfiles.

Usage: diff-size.py <base-sha> <head-sha>
Env: GITHUB_EVENT_PATH (or PR_BODY), optional DIFF_LIMIT (default 400).
Whole-file deletions count as one summary line each. Other changes count added plus deleted lines
from `git diff --numstat base...head`; other binary changes count 0.
Test paths match tests-with-code.py. `Large diff: <reason>` in the PR description lets a PR
through; the AI review judges the reason.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

LOCKFILES = {"package-lock.json", "pnpm-lock.yaml", "yarn.lock", "poetry.lock", "uv.lock",
             "Cargo.lock", "go.sum", "flake.lock", "Package.resolved", "Gemfile.lock",
             "composer.lock", "Podfile.lock"}


def pr_body():
    # The event payload, not the environment: Linux refuses an environment string over
    # 128 KB, and Renovate bodies with many releases' notes pass that. PR_BODY overrides it.
    if "PR_BODY" in os.environ:
        return os.environ["PR_BODY"]
    path = os.environ.get("GITHUB_EVENT_PATH")
    if not path:
        sys.exit("Cannot read the PR description: GITHUB_EVENT_PATH is not set.")
    with open(path, encoding="utf-8") as f:
        event = json.load(f)
    if "pull_request" not in event:
        sys.exit("Cannot read the PR description: this event is not a pull request.")
    return event["pull_request"].get("body") or ""


def is_test(path):
    parts = path.split("/")
    name = parts[-1]
    return (any(p in ("tests", "test", "__tests__", "Tests") for p in parts[:-1])
            or name.startswith(("test_", "test-")) or re.search(r"(_test|\.test|\.spec)\.[^.]+$|Tests?\.swift$", name) is not None)


def counted(path):
    return not is_test(path) and path.split("/")[-1] not in LOCKFILES


def changed_lines(base, head):
    git_dir = subprocess.check_output(["git", "rev-parse", "--absolute-git-dir"], text=True).strip()
    # Load only the base tree's attributes. Git reads working-tree attributes for a
    # diff, so a proposed binary attribute must never be visible to this command.
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        worktree = root / "work"
        worktree.mkdir()
        env = {**os.environ, "GIT_DIR": git_dir, "GIT_WORK_TREE": str(worktree),
               "GIT_INDEX_FILE": str(root / "index"), "GIT_ATTR_NOSYSTEM": "1"}
        subprocess.run(["git", "read-tree", base], cwd=worktree, env=env, check=True)
        attributes = subprocess.check_output(
            ["git", "ls-files", "-z", "--", ":(glob)**/.gitattributes"],
            cwd=worktree, env=env,
        )
        subprocess.run(
            ["git", "checkout-index", "-z", "--stdin"], cwd=worktree, env=env,
            input=attributes, check=True,
        )
        diff = ["git", "-c", "core.attributesFile=/dev/null", "diff",
                "--no-textconv", "--no-ext-diff", "-M", "-z"]
        revisions = f"{base}...{head}"
        # Ask Git for deletion status so a kept file with only removed lines still counts in full.
        deleted_files = subprocess.check_output(
            [*diff, "--name-only", "--diff-filter=D", revisions], cwd=worktree, env=env,
        )
        out = subprocess.check_output(
            [*diff, "--numstat", "--diff-filter=d", revisions], cwd=worktree, env=env,
        )
    # -z: "added\tdeleted\tpath\0", or for a rename "added\tdeleted\t\0old\0new\0".
    fields = os.fsdecode(out).split("\0")
    total = sum(counted(path) for path in os.fsdecode(deleted_files).split("\0") if path)
    i = 0
    while i < len(fields) and fields[i]:
        added, deleted, path = fields[i].split("\t", 2)
        if path:
            paths, i = [path], i + 1
        else:
            paths, i = [fields[i + 1], fields[i + 2]], i + 3
        # A rename counts if either side is counted code, so moving code into tests/ is not free.
        if any(counted(p) for p in paths) and added != "-":
            total += int(added) + int(deleted)
    return total


def main(base, head):
    limit = int(os.environ.get("DIFF_LIMIT", "400"))
    total = changed_lines(base, head)
    if total <= limit:
        print(f"{total} changed lines outside tests and lockfiles (limit {limit}).")
        return
    m = re.search(r"(?im)^[ \t]*Large diff:[ \t]*(\S.*)$", pr_body())
    if m:
        print(f"{total} changed lines, over {limit}, by the description: {m.group(1).strip()}")
        return
    sys.exit(f"{total} changed lines outside tests and lockfiles, over the {limit} limit.\n"
             "Split the PR, or say `Large diff: <reason>` in the PR description.")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
