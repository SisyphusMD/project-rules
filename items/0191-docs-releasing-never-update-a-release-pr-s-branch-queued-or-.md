# #191 docs(releasing): never update a release PR's branch, queued or not

- Kind: pull, state: closed, by cody, created 2026-12-06T16:30:19-08:00
- Labels: none; milestone: none
- refs/pull/191/head -> main, merged: True

Closes #190

**Trigger.** #189 told a queued repo to bring a release PR up to date before labelling it. Updating the branch gives the PR a new head. `verify-release-qualification.py` looks up `Release / Qualified candidate` on the head SHA, and `verify-release-pr.py` requires the merged tree to equal the candidate's tree, so that release could never be published. The commit review also found the older sentence ("merge it up to date") invites the same head change on repos that are not queued.

**What changes.** `docs/releasing.md`:
- a release PR merges while `main` has not moved since qualification;
- its branch is never updated;
- if `main` moved, it is closed, its release branch deleted, and it is prepared again;
- on a queued repo a maintainer labels it when nothing else is queued, and if another PR lands first, Publish Release refuses, so it is prepared again.

The unreleased #187 CHANGELOG entry loses the clause that described the wrong text.

No tests: docs only. Publish Release's verifiers already enforce this; the doc now matches them.


## forgejo-actions, 2026-12-06T16:31:07-08:00

<!-- ai-review -->
**AI review** of `e4e079663e`: Documentation-only fix correcting the release-PR guidance added in #189: a release PR's branch must never be updated (it would move the head off the qualified candidate), and on a queued repo it is labelled only when nothing else is queued. The CHANGELOG is restructured so the wrong clause leaves the #187 entry and the correction gets its own #190 entry. No code changes, no tests needed.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
