# #189 docs(rules): merge through the gitea-mq queue on repos that join it

- Kind: pull, state: closed, by cody, created 2026-12-06T15:43:48-08:00
- Labels: none; milestone: none
- refs/pull/189/head -> main, merged: True

Closes #187

**Trigger.** Merges into a protected `main` race each other: every merge puts every other open PR behind, rule 19 refuses a behind PR, and the update reruns every check (the merge-queue part of #180). The house git host now runs a merge queue (gitea-mq with a house patch), and the rules have to say how a repo that joins it is merged and protected.

**What changes for a queued repo.**
- Rule 15: it also requires `gitea-mq`, the queue's own status, which is not one of the `pull_request_target` gates.
- Rule 18: merging is a maintainer adding the `merge-queue` label. The queue tests the PR merged onto the current `main` on `gitea-mq/<n>` and merges it, one at a time.
- Rule 19: "up to date" is off, because the queue tests the exact merge result and `main` moves only through it. `gitea-mq/**` is never protected.
- Rule 20: when the queue is down, break-glass removes `gitea-mq` and turns "up to date" back on until it returns, so what lands is still what CI tested.
- `docs/adopting.md` gains "The merge queue": the four ordered steps to join, each naming who does it.
  - The skipped-job trap is spelled out: gitea-mq counts `skipped` as passing on the merge branch.
  - So is the fail-closed case where nothing is left to require.
- `docs/releasing.md`: a release PR is brought up to date before it is queued, so the landed tree is the qualified one.

Repos not on the queue are unchanged. The copied callers don't change, so no re-copy is needed. Decisions are recorded on #187. The contradiction the review found about skipped required checks predates this PR and is filed as #188.

No tests: rules and docs text only. `tests/test_rules_links.py` changes only its docstring, now that RULES.md links to a heading. That test passes on the new link.


## forgejo-actions, 2026-12-06T15:46:44-08:00

<!-- ai-review -->
**AI review** of `012ce479b5`: Documentation-only PR updating rules 15, 18, 19, 20 and adding merge-queue sections to docs/adopting.md and docs/releasing.md, consistent with the decisions recorded on #187. The diff is focused, the new absolute link resolves to an existing file, and the test_rules_links.py docstring update accurately reflects that heading fragments are not validated.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
