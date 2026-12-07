# #194 docs(releasing): say how to recover a queued release PR that another PR overtook

- Kind: pull, state: closed, by cody, created 2026-12-06T17:24:11-08:00
- Labels: none; milestone: none
- refs/pull/194/head -> main, merged: True

Closes #192

**Trigger.** #191 said that on a queued repo, if another PR lands before a release PR, "Publish Release refuses the merge, so prepare again". In fact the queue still merges the release, and Publish Release runs after the merge. It then refuses to tag (`verify-release-pr.py`: "merged tree differs from the prepared release"). By then `main` already carries the changelog promotion and version stamps, so preparing again alone has nothing left to promote.

**What changes.** `docs/releasing.md` now:
- names that error;
- gives the recovery: revert the merge on `main` through a PR (`git revert -m 1`, since the queue always writes a merge commit; expect a CHANGELOG conflict if more landed), reopen the release issue, delete the merged release branch, and prepare again;
- defines "nothing else queued" as no other open PR carrying `merge-queue`. The queue keeps that label on every PR it holds, as seen on bryantserver/gitea-mq#19 and #23.

No tests: docs only. `tests/test_rules_links.py` passes.


## forgejo-actions, 2026-12-06T17:26:55-08:00

<!-- ai-review -->
**AI review** of `ac78af7aed`: Docs-only correction to releasing.md: the old text wrongly said Publish Release refuses the merge when another PR overtakes a queued release; the new text correctly says the queue still merges and Publish Release then refuses to tag, and gives the recovery (revert the merge commit on main, reopen the issue, re-prepare). CHANGELOG entry added. Small, focused, matches issue #192.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
