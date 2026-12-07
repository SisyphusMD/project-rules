# #193 Release: block the queue from merging a release PR whose merge tree is not the qualified candidate

- Kind: issue, state: open, by cody, created 2026-12-06T16:44:03-08:00
- Labels: type:feature; milestone: none

Idea from the review of bryantserver/gitea-mq#20. On a queued repo, a release PR that another PR overtook is still merged, and Publish Release then refuses to tag it (the manual rule is in docs/releasing.md). A required job on `gitea-mq/**` pushes could fail when the merge branch belongs to a `release/*` PR and its tree differs from the commit that carries `Release / Qualified candidate`, so the queue ejects it instead. Caveat: it would be required on every merge branch, so it must pass trivially for non-release heads, or a bug there stalls every queue.
