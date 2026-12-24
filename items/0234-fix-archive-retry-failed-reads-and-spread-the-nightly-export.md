# #234 fix(archive): retry failed reads and spread the nightly exports

- Kind: pull, state: closed, by cody, created 2026-12-23T05:21:05-08:00
- Labels: merge-queue; milestone: none
- refs/pull/234/head -> main, merged: True

Closes #233

One server error lost a repo's whole night of issue archive: `get()` made a single attempt per read.

- `get()` now retries a 5xx, a 429, a timeout or a dropped connection three times, after about 5, 15 and 45 seconds (plus jitter), then raises with the path it was reading. Any other 4xx raises at once.
- Each run waits a fixed per-repo share of 10 minutes before exporting. All repos were starting in the same minute, and on the failing nights Forgejo ran out of ports to its database during that burst (evidence on the issue). The offset is in the shared `archive.yml`, so no repo's caller changes. A manual dispatch waits too: a called workflow reads `workflow_call` as its event name. The job limit goes from 15 to 30 minutes.

The new tests fail against the old script and workflow: a transient failure is raised after one call, and there is no delay step.

Cost: each waiting job holds a light runner slot for up to 10 minutes.


## forgejo-actions, 2026-12-23T05:22:50-08:00

<!-- ai-review -->
**AI review** of `eda0f319c0`: The PR correctly adds retry logic to `get()` for transient failures (5xx, 429, timeouts, dropped connections) with growing waits and jitter, and spreads nightly archive starts via a deterministic per-repo delay. Tests cover each retry class, the persistent-failure path, the 4xx fast-fail, and the workflow step ordering. No issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
