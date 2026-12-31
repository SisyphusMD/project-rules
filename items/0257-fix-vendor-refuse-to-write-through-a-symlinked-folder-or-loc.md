# #257 fix(vendor): refuse to write through a symlinked folder or lock (it could put the shared files outside the repo, #47)

- Kind: pull, state: closed, by cody, created 2026-12-30T13:09:34-08:00
- Labels: merge-queue; milestone: none
- refs/pull/257/head -> main, merged: True

Closes #47.

`tools/vendor.py` followed a symlinked folder in the consumer and wrote the shared files wherever it pointed. It now stops before it changes anything, and names the links.

This is a little stricter than the issue asks: a link that stays inside the repo is refused too. The step that removes retired files already refuses those, so such files could never be cleaned up. A `STANDARD.lock` that is itself a symlink is refused for the same reason.

The test plants a linked folder, a linked nested folder and a linked lock, and fails without the fix.


## forgejo-actions, 2026-12-30T13:10:27-08:00

<!-- ai-review -->
**AI review** of `d3bf1bf8ac`: Clean, focused fix for #47: `refuse_links` checks every destination folder and the lock file for symlinks before any write, and the test covers all three cases (top-level folder, nested folder, lock) with proper before/after assertions. No issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
