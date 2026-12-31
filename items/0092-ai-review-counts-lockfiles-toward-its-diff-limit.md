# #92 AI review counts lockfiles toward its diff limit

- Kind: issue, state: closed, by cody, created 2026-11-17T13:17:11-08:00
- Labels: status:in-progress, type:bug; milestone: none

`diff-size.py` leaves lockfiles out (its `LOCKFILES` set), but `ai-review.py` sends the whole diff and fails any PR over `MAX_DIFF_CHARS` (120000) with "split the PR". A PR that adds a `uv.lock` (~94k characters) fails the AI review although Diff size passes it (a private repo, where the lockfile had to land in its own PR).

Fix: drop lockfile hunks from the diff the AI review sends, using the same set as `diff-size.py` (shared, not a second copy that can drift), and tell the model they were omitted. Test: a diff whose only oversize part is a lockfile is reviewed, not refused.

## cody, 2026-12-30T06:02:18-08:00

Written by an assistant session on Cody's behalf.

Merged in #249 on December 30. The new review script has reviewed an ordinary pull request since (#251). It has not met a lockfile over the limit yet; the test covers that case, and I tried it on real git output for a 30,000-line lockfile. Unlike the plan above, a lockfile that fits is still read.
