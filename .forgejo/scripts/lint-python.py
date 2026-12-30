#!/usr/bin/env python3
"""Run ruff over the pull request's head, by its own rules and by the ones on main.

    lint-python.py <ruff> <base sha> <head sha>      (in the checkout of the head)
Env: GITHUB_EVENT_PATH (or PR_BODY).

A pull request that changes ruff's rules is judged by the old ones too, so it does not loosen them for
its own code unnoticed. "Old" is the commit it started from, so that one behind main is not judged by
rules it has not seen. That second run is in a tree of its own: the head's files, with the rules files
of that commit in place of the head's. The checkout is not changed.

Old and new rules can contradict each other, after a Python upgrade for one. `Lint rules: <reason>` in
the description lets a pull request through; the AI review judges the reason.

The rules files are ruff's config files and what they `extend` by a relative path. An `extend` through a
variable, a link or a path out of the repository is not followed, nor one in TOML too new for Python.
"""

import json
import os
import posixpath
import re
import subprocess
import sys
import tempfile
import tomllib

CONFIGS = {"ruff.toml", ".ruff.toml", "pyproject.toml"}


def git(*args, env=None, data=None):
    """Its output as text; a path that is not UTF-8 survives the round trip."""
    result = subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE, env={**os.environ, **(env or {})},
                            input=None if data is None else os.fsencode(data))
    return os.fsdecode(result.stdout)


def tree(commit):
    """{path: "mode type sha"} of every file in the commit."""
    records = git("ls-tree", "-r", "-z", commit).split("\0")
    return {path: entry for entry, _, path in (record.partition("\t") for record in records if record)}


def rules_files(files):
    """The paths in a tree that ruff takes its rules from: its config files, and what those extend."""
    found, queue = set(), [path for path in files if posixpath.basename(path) in CONFIGS]
    while queue:
        path = queue.pop()
        if path in found or path not in files:
            continue
        found.add(path)
        try:
            settings = tomllib.loads(git("cat-file", "blob", files[path].split()[2]))
        except tomllib.TOMLDecodeError:  # a test's fixture, a link, or newer TOML than Python reads
            continue
        if posixpath.basename(path) == "pyproject.toml":
            tool = settings.get("tool")
            settings = tool.get("ruff") if isinstance(tool, dict) else None
        extend = settings.get("extend") if isinstance(settings, dict) else None
        if isinstance(extend, str):
            queue.append(posixpath.normpath(posixpath.join(posixpath.dirname(path), extend)))
    return found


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


def check(ruff, where):
    # The rules must not repair the code before it is judged. And ruff skips what .gitignore names,
    # tracked or not, and that file is the pull request's.
    return subprocess.run([ruff, "check", "--no-fix", "--no-fix-only", "--no-cache", "--no-respect-gitignore", "."],
                          cwd=where, check=False).returncode


def main(ruff, base, head):
    code = check(ruff, ".")
    if code:
        return code
    old, new = tree(git("merge-base", base, head).strip()), tree(head)
    trusted = rules_files(old)
    replaced = trusted | rules_files(new)
    changed = {path for path in old.keys() | new.keys() if old.get(path) != new.get(path)}
    if not changed & replaced or changed <= replaced:
        # The same rules as on main; or rules alone, which is how a rule is loosened or repaired.
        return 0
    reason = re.search(r"(?im)^[ \t]*Lint rules:[ \t]*(\S.*)$", pr_body())
    if reason:
        print(f"Not judged by main's rules, by the description: {reason.group(1).strip()}")
        return 0
    # Not the config of a folder that is gone: ruff would take the folder for a package of this repository.
    folders = {"/".join(path.split("/")[:n]) for path in new for n in range(path.count("/") + 1)}
    restored = {path for path in trusted
                if posixpath.basename(path) not in CONFIGS or posixpath.dirname(path) in folders}
    with tempfile.TemporaryDirectory() as work:
        env = {"GIT_INDEX_FILE": os.path.join(work, "index")}
        entries = {**{path: entry for path, entry in new.items() if path not in replaced},
                   **{path: old[path] for path in restored}}
        # Not submodules, which have no files here.
        data = "".join(f"{entry}\t{path}\0" for path, entry in entries.items() if not entry.startswith("160"))
        git("update-index", "-z", "--index-info", env=env, data=data)
        # ruff takes the folder's name for the package's when the repository itself is one.
        copy = os.path.join(work, "tree", os.path.basename(os.getcwd()))
        os.makedirs(copy)
        git("checkout-index", "--all", f"--prefix={copy}/", env=env)
        print("This pull request changes a file that holds ruff's rules, so main's version judges its code too:", flush=True)
        code = check(ruff, copy)
    if code:
        print("The code does not pass the rules on main. Fix it, merge the change to the rules first, on its own, or "
              "say `Lint rules: <reason>` in the PR description.", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
