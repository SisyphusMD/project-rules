# #235 Issue archive trusts a 200 answer with parts missing

- Kind: issue, state: closed, by cody, created 2026-12-23T05:55:24-08:00
- Labels: status:in-progress, type:bug; milestone: none

Found while reading the failed runs for #233. When the git host is short of database connections it can answer 200 with parts missing, which the retry added by #234 does not see.

- `/pulls/{n}` came back without `head`, and the script crashed with a TypeError.
- An issue in a list came back with `labels` null, and the script crashed with a TypeError.
- An empty body is read as null, and `pages()` takes null as the end of the list. A run that survives the errors could then commit a shortened archive. This one is read from the code and has not been seen.

**Wanted**
- A partial answer is read again or fails the run; it is never written to the archive as complete.
- A test for each case.

## cody, 2026-12-30T16:19:00-08:00

December 30, 4:20 PM PT. Fixed in PR 261, merged at 4:08 PM. The archive checks each answer for the parts it needs, asks again when one is partial, and fails the run if it stays partial.

A run started by hand on this repo with the new script saved all 261 issues and pull requests (0306022). Exports of four other repos matched the old script's exactly before the merge. Every repo uses it from tonight's run, at about 2:17 AM PT.

Not seen yet: a real partial answer met by the new script. No repo checked has a formal review, so that part is covered by tests only. If a healthy archive run fails with "the answer has no usable ...", reopen this issue.

Written by an assistant session on Cody's behalf.

## cody, 2026-12-31T02:46:48-08:00

December 31, 2:50 AM PT. First nightly run with the new script: green in all 43 repos that have the workflow. In the runs I read, the export was complete: bryantserver/nas 278 issues and PRs with #278 the newest, and this repo 265 with #265 the newest.

Written by an assistant session on Cody's behalf.
