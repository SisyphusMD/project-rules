# #202 fix(ci): queue a PR's CI runs instead of cancelling them

- Kind: pull, state: closed, by cody, created 2026-12-07T11:40:32-08:00
- Labels: none; milestone: none
- refs/pull/202/head -> main, merged: True

Closes #183

## Root cause (Forgejo 17.0.2)

- A `pull_request_target` job's status goes to `payload.PullRequest.Head.Sha` of the run's stored event payload (`services/actions/commit_status.go:71-80`). That sha is fixed when the run is created: it is the head branch tip when the notifier builds the payload (`services/convert/pull.go:221-229`). Edited and label events do not pin it (`services/actions/notifier.go:88-98`), so on bryantserver/gitea-mq#24 the label event read the tip after Renovate's push. Run 75 posted every status on 6851b18 from its first "Waiting to run". It was not posting to a moving head.
- A cancelled job posts `failure` "Has been cancelled" at cancellation (`services/actions/run.go:128-147`, `commit_status.go:95-96,159`). It then posts the same failure again on every later `UpdateTask` from its runner: `UpdateTaskByState` returns a finished task unchanged (`services/actions/task.go:332-335`), but the handler still calls `CreateCommitStatus` (`routers/api/actions/runner/runner.go:317-320`).
- The duplicate check compares only against the latest status for that context (`commit_status.go:115-126`). Once the newer run has posted anything, each report from the old runner writes a fresh failure. The newer run's own reports write back, so the two runs alternate every second. Whichever reports last owns the context.

## Change

`cancel-in-progress: false`, same per-PR group. Forgejo turns that into `QueueBehind` (`services/actions/workflows.go:292-299`): a run waits until every older run in the group has finished, oldest first (`models/actions/task.go:265-300`). The queue is on by default (`CONCURRENCY_GROUP_QUEUE_ENABLED`, `modules/setting/actions.go:38`), and the house config does not override it. Nothing is cancelled, so nothing posts "Has been cancelled", and the newest run finishes last.

Rejected:
- Adding the head sha to the group does not fix the case in this issue. Two edits on one head share a group and still cancel.
- Dropping `edited` loses the issue-link re-check.
- Removing `cancel-in-progress` falls into Forgejo's legacy branch, which still cancels on synchronize and runs edits in parallel.

Cost: a superseded run finishes instead of stopping. These jobs take seconds.

`ai-review.yml` already uses `false` with a group, so it was never exposed. `tests.yml` and `owners.yml` cancel, but on `pull_request` / `pull_request_target` without `edited`, so their overlaps are almost always across different heads.

## Proof on cody/mq-spike

The runs used a throwaway side base branch carrying this caller with `branches:` widened. `main` and its protection were untouched.

- Before, with `cancel-in-progress: true` (PR 36):
  - Two edits, then a push: runs 117, 118 and 119. The Lint context alternated between cancelled run 117 and running run 118 once a second (status ids 44-87).
  - Two more edits 1.5 s apart on the head: runs 120 and 121. Run 121 posted Lint success (ids 95, 98), then cancelled run 120 posted failure after it (id 99). The last word on Lint is the cancelled run.
- After, with `cancel-in-progress: false` (PR 37):
  - Opened, two edits, then a push: runs 122-124 on 6f830f1 and 125 on 1531895.
  - Two more edits 1.5 s apart: runs 126 and 127.
  - No run was cancelled and no "Has been cancelled" was posted (0, against 20 and 34 before). The last word for every context is the newest run on that head: 124 and 127.

`Copies match` failed on the canary only because its caller differs from canonical, as expected.

## Known limits

- While a newer run is queued, the older run's results replace the newer run's "Waiting to run" until the newer run starts. A same-head PR can briefly show the older description's verdict, typically for seconds. The AI review caller already behaves this way.
- If an older run's job is never picked up (for example, a retired runner label), newer runs for that PR wait behind it. Cancel the stuck run by hand. The house abandoned-job timeout is 720h.

## Tests

`tests/test_shared_workflows.py` asserts `cancel-in-progress` is false and pins the per-PR group without a sha. It fails against main's `ci.yml` and passes with this one (`pytest tests/test_shared_workflows.py`: 27 passed).

## Rollout

Every repo re-copies `ci.yml` (`Copies match`). The merge-queue orchestrator holds the merge for a window with the bench orchestrator.


## forgejo-actions, 2026-12-07T11:42:01-08:00

<!-- ai-review -->
**AI review** of `a450bbc44a`: Clean, well-analyzed fix: `cancel-in-progress: false` prevents Forgejo from re-posting cancelled-run failure statuses that overwrite the newer green run's statuses (#183). The test pins both the flag and the group format, the CHANGELOG is updated, and the diff is minimal and focused.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
