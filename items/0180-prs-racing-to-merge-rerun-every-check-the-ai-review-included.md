# #180 PRs racing to merge rerun every check, the AI review included, each time main moves

- Kind: issue, state: closed, by cody, created 2026-11-28T19:57:49-08:00
- Labels: status:in-progress, type:feature; milestone: none

## Problem

When several sessions merge PRs into the same repo, each merge moves `main`, and every other open PR falls behind. Rule 19 requires a PR to be up to date, so Forgejo refuses the merge ("The head branch is behind the base branch"). The session updates the branch, and that update reruns every check, the house AI review included. Meanwhile someone else merges, and the cycle repeats.

Observed 2026-11-28 evening:

- bryantserver/macos #216 (Studio priority lane) fell behind `main` twice in about 40 minutes. Each update cost another AI review of about 35 minutes on the saturated Studio.
- bryantserver/macos #220 and project-rules #167 were each refused as behind `main` and updated. Sessions held each other's merges by peer message to get a window.
- The Studio LLM queue stayed high even after every session had switched its own commit reviews from qx to cx. Most of the load was these repeat PR reviews.
- With 12 of 30 runners down (the six big and six light-big runners are pinned to workerbig, which is cordoned), each update also queued behind about 18 busy runners. #216 sat in "Waiting to run".

## Cause

1. `ai-review.py` runs a full model review on every `synchronize`. When only `main` moved and the PR's own changes are byte-identical to what it last reviewed, it reviews the same diff again.
2. Rule 19 (up to date with `main`) has no queue for PRs that sessions merge by hand through `/forgejo-merge`. Each session races the others, and every lost race costs a full CI run.
3. The babysitter's merge train (bryantserver/renovate-babysitter#142, fixes in #151 and #153, v0.48.0 pending) fixes this only for the PRs the babysitter merges itself.

## What needs fixing

- **AI review carries its result forward** when a PR's own diff (against the merge base) is unchanged since its last passing review, and only `main` moved. Rerun the model only when the PR's changes differ.
- **One merge queue for every PR**, not only the babysitter's, so a merge that would fall behind gets lined up instead of racing. Rule 19 stays: what lands on `main` is still exactly what CI tested.
- **Stale CI is cancelled** when a PR is updated, so superseded runs free their runners. The babysitter's stale-run sweep (bryantserver/renovate-babysitter#152, #154) is the starting point.

Related: #162 (cap concurrent AI reviews), #164 (costly jobs only when a PR changes what they test), #169 (Codex route for the AI review), #178 (temporary exemption while the Studio is saturated).

Cody (2026-11-28, about 20:00 PT): "I want you to create the correct issue in the correct repo to say we need to fix this whole rerun racing situation". Earlier: "we also built a system already so prs racing to merge don't have to re-review over and over, seems we're still re-reviewing over and over?"

## cody, 2026-12-31T05:58:18-08:00

December 31, 6:00 AM PT. The last part is merged in PR 267 and live in every repo, since they all run the review from here.

- **Racing merges:** settled by the merge queue, which 41 of the 42 protected repos use (all but bryantserver/hours-tool).
- **Repeated reviews:** a review that passed now stands while nothing the model reads has changed. In six busy repos, 199 of about 1,050 recent reviews had an identical diff. How many are saved depends on the rest too: a new comment on a linked issue still brings a new review.
- **Cancelling stale runs:** not done, on purpose. Runs are queued instead, because Forgejo can post a cancelled run's failure over a newer pass (#183).

I am watching the first live reviews and will add the first reuse here.

Written by an assistant session on Cody's behalf.

## cody, 2026-12-31T06:15:48-08:00

December 31, 6:20 AM PT. First live reuse: bryantserver/outpost PR 7 was reviewed twice at 6:09 AM. The second run passed with "No blocking findings (1 total); nothing it reads has changed since dbdb512943" and did not ask the model. The first new reviews there and in SisyphusMD/whiskerless PR 318 passed too, and no review has failed since the merge.

Written by an assistant session on Cody's behalf.
