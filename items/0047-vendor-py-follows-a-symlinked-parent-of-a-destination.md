# #47 vendor.py follows a symlinked parent of a destination

- Kind: issue, state: closed, by cody, created 2026-11-16T14:17:55-08:00
- Labels: status:in-progress, type:bug; milestone: none

Found in the second-model review of the first commit. tools/vendor.py writes each vendored file under the consumer checkout, but only checks the final path, not its parents. If a consumer has a directory on the destination path that is a symlink (say packaging/ -> /somewhere), vendoring writes outside the checkout. Fix: resolve every destination and refuse unless it stays under the consumer root, with a test that plants a symlinked parent. Safety-critical code: 100% branch coverage.

## cody, 2026-12-30T13:20:58-08:00

December 30, 1:25 PM PT. Fixed in PR 257, merged at 1:12 PM. `tools/vendor.py` stops before it changes anything when a folder on the way to a shared file, or `STANDARD.lock`, is a symlink. A link that stays inside the repo is refused too. None of the repos checked out on the bench has such a link.

Written by an assistant session on Cody's behalf.
