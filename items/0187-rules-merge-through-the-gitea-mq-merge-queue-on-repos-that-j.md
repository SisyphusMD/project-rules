# #187 Rules: merge through the gitea-mq merge queue on repos that join it

- Kind: issue, state: closed, by cody, created 2026-12-06T14:59:14-08:00
- Labels: status:in-progress, type:feature; milestone: none

Merges into a protected `main` race today: every merge puts every other open PR behind, rule 19 refuses a PR that is behind, and the update reruns every check (#180, second bullet). Forgejo's async merge can also silently drop a merge while reporting `merged: true`.

The house now runs a merge queue on forgejo.bryantserver.com: the house build of gitea-mq (bryantserver/gitea-mq, deployed by bryantserver/k8s#3565), tracked as cody/agents#720. A PR labelled `merge-queue` is tested merged onto the current `main` on a `gitea-mq/<n>` branch, and the queue merges it once its checks pass there, one PR at a time. The PR-only gates (`* (pull_request_target)`, `AI review`) are still enforced on the PR itself; the repo's own `(pull_request)` tests must report as `(push)` on the merge branch.

## What changes in the rules

- Rule 15: a repo on the queue also requires the `gitea-mq` check.
- Rule 18: on a queued repo, merging is adding the `merge-queue` label; the queue keeps merges one at a time.
- Rule 19: on a queued repo, "block outdated branch" is off, because the queue tests the exact merge result instead. Repos not on the queue keep "up to date".
- Rule 20: break-glass covers the queue being down.
- `docs/adopting.md`: how a repo joins the queue (bot as write collaborator and on the merge whitelist, the PR webhook, `GITEA_MQ_REPOS`, the repo's tests also running on `push` to `gitea-mq/**` without skipping).
- `docs/releasing.md`: a release PR is queued only once it is up to date, so the landed tree is the qualified one.

The copied callers (`ci.yml`, `ai-review.yml`) do not change, so no re-copy is needed.

Related: #180 (this covers its merge-queue bullet only).

## cody, 2026-12-06T14:59:19-08:00

Decision: Adopt the merge queue (gitea-mq) everywhere the house runs Forgejo, and change the rules to fit it. Cody, 2026-12-05 on cody/agents#720: "Yes, and I believe it should be adopted everywhere we have forgejo". Why: Merges stop racing each other and stop depending on sessions agreeing not to overlap; what lands is still exactly what CI tested.

Decided by: Cody, 2026-12-05, 2026-12-06.

## cody, 2026-12-06T14:59:20-08:00

Technical call: Break-glass for the queue: when gitea-mq is down, the maintainer drops only the `gitea-mq` check from the required list and turns "block outdated branch" back on for that window, merges what is urgent directly, then restores both and comments what merged without the queue. Why: Without "up to date" back on, a direct merge during the outage could land a tree no CI run tested.

Decided by: Claude, 2026-12-06.

## cody, 2026-12-06T14:59:20-08:00

Taken by the orchestrator session "Forgejo merge queue" (cody/agents#720). Drafting the rules PR now.

## cody, 2026-12-06T15:48:37-08:00

Merged via #189 (main 58c0107). Rules 15, 18, 19 and 20 and `docs/adopting.md` "The merge queue" now cover queued repos. The pre-existing contradiction about skipped required checks is #188. The first repo to join is bryantserver/gitea-mq (cody/agents#720).
