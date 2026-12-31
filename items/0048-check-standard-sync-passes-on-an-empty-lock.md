# #48 check-standard-sync passes on an empty lock

- Kind: issue, state: closed, by cody, created 2026-11-16T14:17:55-08:00
- Labels: status:in-progress, type:bug; milestone: none

Found in the second-model review of the first commit. shared/packaging/check-standard-sync.py reports in sync when STANDARD.lock lists no files, so a consumer whose lock was emptied (by mistake or by a PR) passes the drift check with nothing checked. Fix: an empty or missing file list fails, with a test.

## cody, 2026-12-30T13:50:04-08:00

December 30, 1:50 PM PT. Fixed in PR 258, merged at 1:49 PM. A `STANDARD.lock` that is empty, broken or unreadable now fails the drift check. `tools/vendor.py` stops when its own checkout has no shared files, instead of emptying the repo and locking an empty list.

Repos get the new check with their next update of the shared files. Still open by design: a lock from which only some files were removed passes for the rest, since the check has nothing to compare the list with.

Written by an assistant session on Cody's behalf.
