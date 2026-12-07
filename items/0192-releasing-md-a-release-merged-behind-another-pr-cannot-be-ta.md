# #192 releasing.md: a release merged behind another PR cannot be tagged, and the doc gives no way back

- Kind: issue, state: closed, by cody, created 2026-12-06T16:44:02-08:00
- Labels: status:in-progress, type:bug; milestone: none

From the review of bryantserver/gitea-mq#20. #191 says that on a queued repo, if another PR lands first, "Publish Release refuses the merge, so prepare again". In fact the queue still merges the release. Publish Release, which runs after the merge, refuses to tag it because the merged tree differs from the candidate. The release PR cannot be closed by then, and `main` holds a VERSION and CHANGELOG heading for a release that never shipped. The doc should say: label only when no other open PR carries `merge-queue`, and if another lands first anyway, revert the merged release on `main` through a PR and prepare again.

A self-enforcing check (a merge-branch job that fails when a `release/*` head's merge tree differs from its qualified candidate) would block this before the merge. That is a separate idea, filed as its own issue.

## cody, 2026-12-06T17:28:15-08:00

Merged via #194 (main 240af1e). The self-enforcing check idea is #193 (roadmap).
