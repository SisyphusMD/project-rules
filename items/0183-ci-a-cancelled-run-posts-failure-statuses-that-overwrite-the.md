# #183 CI: a cancelled run posts failure statuses that overwrite the newer green run

- Kind: issue, state: open, by cody, created 2026-12-04T11:59:10-08:00
- Labels: type:bug; milestone: none

Seen 2026-12-04 on bryantserver/k8s PR #3293 (head ec4f44fff357). Cody asked for it to be tracked.

What happened: two PR-body edits a minute apart. ci.yml's `concurrency: cancel-in-progress: true` (group `ci-pull_request_target-<PR>`) cancelled the first run (64869). The second run (64871) finished `success`, but the cancelled run's jobs posted `failure` for the same contexts (`CI / Diff size`, `Lint`, `Secrets`, `Copies match`, `Tests with code`, `shared-gate`, `shared-lint`) after it. The commit's combined state read `failure` while the newest run was green. The job logs of the cancelled run end in `context canceled` during checkout, not a check failure. A third edit (one fresh run, no overlap) turned the PR green.

Impact: a PR edited twice in quick succession looks red. The babysitter, the merge skill and people read the commit status, so it blocks or misleads merges. It also invites "re-run until green".

Fix options to weigh:
- Make a cancelled job not post a terminal status for the shared contexts (or post nothing), so only a run that finishes reports.
- Or drop cancel-in-progress for `edited` events and let both runs finish (the later one posts last).
- Add a regression check on a throwaway repo: two quick edits must end with the newer run's status.
