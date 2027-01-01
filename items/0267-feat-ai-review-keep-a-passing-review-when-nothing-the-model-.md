# #267 feat(ai-review): keep a passing review when nothing the model reads has changed (one review in five read the same diff again, #180)

- Kind: pull, state: closed, by cody, created 2026-12-31T05:54:32-08:00
- Labels: merge-queue; milestone: none
- refs/pull/267/head -> main, merged: True

Closes #180.

The issue asked for three things. The merge queue, now on 41 of the 42 protected repositories, settled the racing itself: a pull request no longer has to be updated each time `main` moves. Runs are queued instead of cancelled on purpose (#183). What was left is the AI review reading the same change again.

I compared each review with the one before it on the same pull request, in six busy repositories over their recent history: about 1,050 reviews, of which 199 had an identical diff.

**A review that passed now stands** when nothing the model reads has changed: the diff, title, description, linked issues, replies, rules, instructions and model. The comment carries a hash of all that, and only when the review passed. The next run compares, names the new commit in the comment and the status, and does not ask the model.

- Any difference means a full review, also in a part the model is not shown, such as a shortened lockfile.
- Line numbers count. Only the blob ids of text files are ignored, because they change with `main`.
- The hash is read only from the end of the reviewer's own comment, so one quoted in a finding or a reply does nothing.
- The status names the model that did the reading.
- An earlier result with an open blocking finding is never reused.

**The Dependency Dashboard's text is left out of the review.** Renovate's pull requests cite it, and it changes with nearly every merge.

A reply on the pull request still brings a new review.


## forgejo-actions, 2026-12-31T05:55:49-08:00

<!-- ai-review -->
**AI review** of `efd7a5a7cb`: Well-implemented caching of AI review results keyed on a digest of everything the model reads, with thorough tests covering reuse, invalidation, binary files, stubbed deletions, the Dependency Dashboard filter, and the strong-route interaction. No correctness, security, or test-coverage gaps found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
