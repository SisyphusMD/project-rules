# #258 fix(vendor): refuse an empty or unreadable lock (the drift check passed with nothing checked, #48)

- Kind: pull, state: closed, by cody, created 2026-12-30T13:46:28-08:00
- Labels: merge-queue; milestone: none
- refs/pull/258/head -> main, merged: True

Closes #48.

`check-standard-sync.py` reported "in sync" when `STANDARD.lock` lists no files, so an emptied lock passed with nothing checked. That now fails as a malformed lock. So does a lock that cannot be read at all, which used to end in a traceback with the exit code for drift.

`tools/vendor.py` could write such an empty lock itself: run from a broken checkout without shared files, it would first remove every shared file from the repo. It now stops before it changes anything.

The check had no tests of its own. The new ones cover an unchanged, an edited and a missing file, and every kind of empty or broken lock.


## forgejo-actions, 2026-12-30T13:47:09-08:00

<!-- ai-review -->
**AI review** of `eb5f632070`: The fix correctly rejects empty, non-dict, and unreadable locks in check-standard-sync.py and prevents vendor.py from emptying a consumer when its own checkout has no shared files. Tests cover the new branches well and the diff is focused on the linked issue.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
