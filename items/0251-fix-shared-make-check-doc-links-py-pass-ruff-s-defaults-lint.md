# #251 fix(shared): make check-doc-links.py pass ruff's defaults (Lint failed in repos without a ruff config, #85)

- Kind: pull, state: closed, by cody, created 2026-12-30T05:27:30-08:00
- Labels: merge-queue; milestone: none
- refs/pull/251/head -> main, merged: True

Closes #85

The Lint job uses each repo's own ruff config. In a repo without one, ruff's defaults flagged files copied from here.

The gate scripts are no longer copied, so one file was left: `check-doc-links.py`, with three short `re` flag names. They are now written out.

A new test runs ruff without a config on everything in `shared/`, so the next shared script cannot bring this back. Repos get the change when they next update their copies.


## forgejo-actions, 2026-12-30T05:28:15-08:00

<!-- ai-review -->
**AI review** of `7b3f0ce3fd`: Clean, minimal fix: replaces short `re` flag aliases with their long names in `check-doc-links.py` to satisfy ruff's default FURB167 rule, and adds a regression test that runs `ruff check --isolated` over `shared/`. No issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
