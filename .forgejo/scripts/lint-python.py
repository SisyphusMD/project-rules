#!/usr/bin/env python3
"""Run ruff over the pull request's head, by its own rules and by the ones on main.

    lint-python.py <ruff> <base sha> <head sha>      (in the checkout of the head)

A pull request that loosens the rules is judged by the old ones too, so it cannot pass its own code
with them. "Old" is the commit it started from, so that one behind main is not judged by rules it has
not seen. That second run is in a tree of its own: the head's files, with the rules files of that
commit in place of the head's. The checkout is not changed.
"""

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


def above(path):
    """The directories a path is in."""
    parts = path.split("/")
    return ["/".join(parts[:n]) for n in range(1, len(parts))]


def rules_files(files):
    """The paths in a tree that ruff takes its rules from (its config files, and what those extend),
    and the ones among them that this cannot follow as ruff would."""
    found, unclear = set(), set()
    queue = [path for path in files if posixpath.basename(path) in CONFIGS]
    while queue:
        path = queue.pop()
        if path in found:
            continue
        found.add(path)
        mode, _, sha = files[path].split()
        if not mode.startswith("100"):
            unclear.add(path)
            continue
        text = git("cat-file", "blob", sha)
        try:
            settings = tomllib.loads(text)
        except tomllib.TOMLDecodeError:
            # ruff reads some newer TOML that Python does not. Or it never reads this one: a test's fixture.
            # Without an `extend`, no other file matters.
            if re.search(r"""\bextend["']?\s*=""", text):
                unclear.add(path)
            continue
        if posixpath.basename(path) == "pyproject.toml":
            tool = settings.get("tool")
            settings = tool.get("ruff") if isinstance(tool, dict) else None
        extend = settings.get("extend") if isinstance(settings, dict) else None
        if extend is None:
            continue
        # ruff also takes an absolute path, `~` and environment variables, and follows links.
        extend = str(extend)
        target = posixpath.normpath(posixpath.join(posixpath.dirname(path), extend))
        if target in files:
            queue.append(target)
        elif "$" in extend or extend.startswith("~") or target.startswith(("/", "../")) or any(
                parent in files for parent in above(target)):
            unclear.add(path)
        # Else there is no such file. ruff fails on that, so it never reads this config: a test's fixture.
    return found, unclear


def refuse_unclear(whose, unclear):
    print(f"Cannot tell which rules {whose}: {', '.join(map(repr, sorted(unclear)))}. Each has to be a regular file "
          "of TOML 1.0, and `extend` a relative path to a file in this repository. Correct that in a pull request "
          "that changes only rules files.", file=sys.stderr)
    return 1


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
    trusted, unclear = rules_files(old)
    trusted_new, unclear_new = rules_files(new)
    if unclear_new:
        # Before they reach main, where they would stop every later pull request.
        return refuse_unclear("this pull request has", unclear_new)
    replaced = trusted | trusted_new
    changed = {path for path in old.keys() | new.keys() if old.get(path) != new.get(path)}
    former = changed & (trusted - trusted_new) & new.keys()
    if former:
        print(f"Main's rules use {', '.join(map(repr, sorted(former)))}, and here it is an ordinary file with other "
              "content. First take it out of the rules, in a pull request of its own.", file=sys.stderr)
        return 1
    if changed <= replaced:
        return 0  # rules alone, which is how a rule is loosened or repaired
    if unclear:
        return refuse_unclear("main has", unclear)
    if not changed & replaced:
        return 0  # the same rules as on main
    restored = set()
    for path in trusted:
        blocked = [new[parent] for parent in above(path) if parent in new.keys() - replaced]
        if not blocked:
            restored.add(path)
        elif posixpath.basename(path) not in CONFIGS or not blocked[0].startswith("100"):
            print(f"{path!r} holds rules on main, and its directory is something else here. Change that in a pull "
                  "request of its own.", file=sys.stderr)
            return 1
        # Else its directory is now a file, so a config file has nothing left to judge.
    for path in new:
        if not restored.isdisjoint(above(path)):
            print(f"{path!r} is under what main has as a rules file. Change that in a pull request of its own.",
                  file=sys.stderr)
            return 1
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
        print("The code breaks the rules on main. To loosen a rule, merge that change first, on its own.",
              file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
