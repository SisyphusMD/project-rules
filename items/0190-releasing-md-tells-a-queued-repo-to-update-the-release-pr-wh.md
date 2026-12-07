# #190 releasing.md tells a queued repo to update the release PR, which breaks its qualification

- Kind: issue, state: closed, by cody, created 2026-12-06T16:16:16-08:00
- Labels: status:in-progress, type:bug; milestone: none

#189 added to `docs/releasing.md`: "On a repo that merges through the merge queue, bring it up to date before adding the `merge-queue` label". Updating the branch gives the release PR a new head. Qualification is recorded on the old head (`Release / Qualified candidate`), and Publish Release verifies the merged tree against that candidate, so a release PR updated this way can never be published. Found in the commit review for bryantserver/gitea-mq#18.

Fix: label it while it is still up to date, never update its branch, and if `main` moved first, close it and run Prepare Release again.

## cody, 2026-12-06T16:32:34-08:00

Merged via #191 (main e009d4b). A release PR merges while `main` has not moved since qualification, and its branch is never updated. On a queued repo it is labelled only when nothing else is queued.
