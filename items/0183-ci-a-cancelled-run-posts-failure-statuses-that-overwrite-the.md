# #183 CI: a cancelled run posts failure statuses that overwrite the newer green run

- Kind: issue, state: closed, by cody, created 2026-12-04T11:59:10-08:00
- Labels: type:bug; milestone: none

Seen 2026-12-04 on bryantserver/k8s PR #3293 (head ec4f44fff357). Cody asked for it to be tracked.

What happened: two PR-body edits a minute apart. ci.yml's `concurrency: cancel-in-progress: true` (group `ci-pull_request_target-<PR>`) cancelled the first run (64869). The second run (64871) finished `success`, but the cancelled run's jobs posted `failure` for the same contexts (`CI / Diff size`, `Lint`, `Secrets`, `Copies match`, `Tests with code`, `shared-gate`, `shared-lint`) after it. The commit's combined state read `failure` while the newest run was green. The job logs of the cancelled run end in `context canceled` during checkout, not a check failure. A third edit (one fresh run, no overlap) turned the PR green.

Impact: a PR edited twice in quick succession looks red. The babysitter, the merge skill and people read the commit status, so it blocks or misleads merges. It also invites "re-run until green".

Fix options to weigh:
- Make a cancelled job not post a terminal status for the shared contexts (or post nothing), so only a run that finishes reports.
- Or drop cancel-in-progress for `edited` events and let both runs finish (the later one posts last).
- Add a regression check on a throwaway repo: two quick edits must end with the newer run's status.

## cody, 2026-12-07T01:14:56-08:00

Seen again 2026-12-06 on bryantserver/gitea-mq#24, a Renovate digest PR. With the merge queue, this bug now stalls unattended merges.

Renovate rebased the PR (head a64332d, then 6851b18) and labelled it `merge-queue`. ci.yml's cancel-in-progress cancelled run 75. Its jobs then kept posting `failure` ("Has been cancelled") on the new head, interleaved with run 77's `success` for the same contexts, and a cancelled status was the last word for every `pull_request_target` CI context. Statuses 101 and 106 are run 77 success; 102 and 111 are run 75 failure, on Lint alone.

The queue correctly would not merge a red PR. It sat in `mq/waiting` for over two hours with nobody told. A PR-body edit (one fresh run) is the workaround and is running now.

Why it matters more now: on a queued repo, Renovate rebases its PRs whenever main moves, so its labelled updates will hit this race often. That undoes the point of cody/agents#769 (unattended patch and digest merges). This should be fixed before the queue rolls out to more repos (cody/agents#720).

## cody, 2026-12-07T01:18:05-08:00

Correction to my comment above: "Renovate rebases whenever main moves" was a guess, not a measurement. Measured on bryantserver/gitea-mq#24:
- 23:05:06: Renovate added `merge-queue` to the already-open PR (first run after the config change). That started runs 74 and 75 on old head a64332d.
- 23:05:07: Renovate force-pushed 6851b18, which started runs 76–78.
- ci.yml cancelled 75, and its cancelled statuses landed on the new head after 77's successes.

So this case was a label plus a push one second apart. A new Renovate PR carries the label in its create call (one event), so how often this recurs is unknown. Fixing it still matters, because any PR updated twice in quick succession hits it.

## cody, 2026-12-07T11:42:21-08:00

Status: fix in PR #202 (queue CI runs instead of cancelling them), head a450bbc. CI is green and the AI review found nothing. The PR is not merged; the merge-queue orchestrator (cody/agents#720) holds it for the re-copy window.

Cause: a cancelled job's runner keeps reporting. On each report Forgejo re-posts "Has been cancelled" to the run's fixed payload head, the same head the newer run reports on. The only duplicate check is against the latest status for that context. So the two runs alternate every second, and whichever reports last owns the context. Source references are in the PR.

Proof on cody/mq-spike:
- Before the fix, cancelled run 120 posted after run 121's Lint success.
- After the fix, runs 122-127 were all queued and none was cancelled. The last word for every context is the newest run on each head.

Correction to the gitea-mq#24 note: run 75 did not start on the old head. Its payload already held 6851b18.
