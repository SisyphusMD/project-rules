# #230 fix(lint): make the publish guard pass its consumers' ruff rules (ten vendored copies failed TRY004)

- Kind: pull, state: closed, by cody, created 2026-12-21T16:09:56-08:00
- Labels: merge-queue; milestone: none
- refs/pull/230/head -> main, merged: True

Closes #229

`published-release.py` failed lint in all but one of the ten repos taking it, because their ruff rules include TRY004 and this repo's did not.

- The helper checks the package list's shape in a way that rule accepts. Behaviour is the same: anything but a readable list stops the job.
- This repo now enforces TRY004, so a shared file that breaks it fails here first. The CI-only gate scripts are exempt, because they are never vendored.

**Tests:** the full suite passes, including the helper's unreadable-inventory cases. The new copy lints clean in four of the consumers.


## forgejo-actions, 2026-12-21T16:21:09-08:00

<!-- ai-review -->
**AI review** of `63893416aa`: The change replaces an `isinstance(rows, list)` check with a `body.lstrip().startswith(b"[")` guard to satisfy TRY004, adds TRY004 to this repo's ruff select (exempting CI-only gate scripts), and adds a regression test for truncated JSON. The behaviour is equivalent for all practical inputs; the diff is minimal and serves #229.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
