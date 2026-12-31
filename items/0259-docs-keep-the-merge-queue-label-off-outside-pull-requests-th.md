# #259 docs: keep the merge-queue label off outside pull requests (their code would run without the usual guards, #211)

- Kind: pull, state: closed, by cody, created 2026-12-30T13:57:17-08:00
- Labels: merge-queue; milestone: none
- refs/pull/259/head -> main, merged: True

Closes #211.

The merge queue tests a labelled pull request on its own branch as a push, where the guards for outside code do not apply. The guide now says that the label goes only on pull requests from a branch in the repo, and what a maintainer does with one from outside.

It names AGit pull requests as well as forks. The issue mentions both, and on this host outsiders cannot fork, so AGit is the way that matters: such a pull request names this repo as its head.


## forgejo-actions, 2026-12-30T13:58:02-08:00

<!-- ai-review -->
**AI review** of `c2b14b24fe`: Clean, minimal documentation-only PR that adds a paragraph to docs/adopting.md clarifying that the merge-queue label must only go on in-repo PR heads (not forks or AGit), matching the linked issue #211. No code changes, no tests needed, no security or correctness concerns.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
