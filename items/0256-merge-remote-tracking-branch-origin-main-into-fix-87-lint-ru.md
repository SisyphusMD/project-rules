# #256 Merge remote-tracking branch 'origin/main' into fix/87-lint-rules (and let a stated reason skip main's old lint rules, #87)

- Kind: pull, state: closed, by cody, created 2026-12-30T10:49:48-08:00
- Labels: merge-queue; milestone: none
- refs/pull/256/head -> main, merged: True

Closes #87

A pull request could loosen the ruff rules and pass its own code with them in one go. This is the second half of #87; the first made the Secrets check trustworthy.

**Now** the Lint job runs ruff by the pull request's own rules, as before. If the pull request changes a file that holds rules, it runs ruff again by the rules of the commit it started from on main. That run happens in a separate folder, so the checkout stays as it is.

- Rules files are ruff's config files and whatever they `extend` by a relative path.
- A pull request that changes only rules files passes the second part. That is how a rule gets loosened, or a broken one repaired.
- `Lint rules: <reason>` in the description skips the second part. The AI review judges the reason, as it does for `Large diff:` and `No tests:`. This is needed because old and new rules can contradict each other: after a Python upgrade, ruff can ask for syntax that the old rules refuse.

The failure message names all three ways out: fix the code, merge the rules first, or state the reason. Stricter rules still apply at once to the pull request that brings them.

Two more ways around it are closed: ruff now also reads tracked files that `.gitignore` names, and it never repairs a file before judging it (`fix = true` in the rules did that).

**Not covered:** a `# noqa` comment in the code, which shows in the diff next to the line it excuses. Nor an `extend` through a variable, a link or a path out of the repository; no house repo has one.

**Effect on repos:** none today. I ran it on main of all 56 repos that use this job, and all pass.


## forgejo-actions, 2026-12-30T10:52:16-08:00

<!-- ai-review -->
**AI review** of `b75355fdf5`: Well-implemented and thoroughly tested change that makes the Lint gate judge a PR by main's ruff rules when the PR modifies those rules, closing the second half of #87. The logic, edge-case handling (symlinks, deleted directories, circular extends, odd filenames), and the `Lint rules:` escape hatch are all correct and covered by tests.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
