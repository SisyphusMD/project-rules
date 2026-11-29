# #164 Workflows run costly jobs only when a pull request changes what they test

- Kind: issue, state: closed, by cody, created 2026-11-28T16:36:00-08:00
- Labels: status:in-progress, type:feature; milestone: none

On 2026-11-28 six web-only Renovate PRs in bryantserver/progress each ran the whole iPhone workflow on the Mac Studio (about 35 minutes apiece, roughly 3.5 hours of runner time) and pushed the queue to about an hour per run. The workflow had a `paths:` filter, but Forgejo diffs a pull request against the merge base recorded in the event, which goes stale once main moves, so the filter matched iPhone commits already on main (bryantserver/progress#443, fixed in bryantserver/progress#445).

Cody (2026-11-28): "yes please fix those tests running when they shouldn't. That should honestly be a shared rule for all repos".

Proposed convention in `conventions/shell-and-workflows.md`: a pull request runs a costly or scarce-runner job only when it changes the files that job tests. A `paths:` filter alone is not enough on Forgejo; a cheap first job recomputes the merge base and the costly jobs depend on its answer. Pushes to the default branch run everything. The gate gets its own test, and a gated job is never a required check (a skipped required check blocks the merge).

## cody, 2026-11-28T20:18:41-08:00

Done: merged in #165 (main 414dff7), verified on main. The convention is in `conventions/shell-and-workflows.md`: a PR runs a costly or scarce-runner job only when it changes what that job tests, via a first job that recomputes the merge base; pushes to the default branch skip the gate; the gate has its own test; gated jobs are never required; the persistent-runner trust check still applies. Reference: bryantserver/progress#445.
