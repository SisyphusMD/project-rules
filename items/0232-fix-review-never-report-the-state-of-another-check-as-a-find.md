# #232 fix(review): never report the state of another check as a finding

- Kind: pull, state: closed, by cody, created 2026-12-21T18:07:35-08:00
- Labels: merge-queue; milestone: none
- fix/231-review-other-checks -> main, merged: True

Closes #231

The AI review could turn a comment about a failed check into a blocking finding. No commit can clear that, and the review's own failed check then counted against the PR as well. It now judges only the change, and withdraws an earlier finding of that kind. A fault in the code that a failed check points to is still a finding.

Checked by replaying a stuck one-line version bump on the review model:
- With the old instructions the finding stays open and blocking. With the new ones it is withdrawn.
- With the same bump changed to an unsafe major version, the new instructions still block it, for the right reason.


## forgejo-actions, 2026-12-21T18:10:08-08:00

<!-- ai-review -->
**AI review** of `0ae17ef2b3`: The PR adds clear instructions to the AI review system prompt that the state of CI, required checks, merge queues, or the review itself is never a finding, and that earlier findings of that kind should be withdrawn. The change is small, focused on issue #231, includes a CHANGELOG entry, and ships a test verifying the prompt contains the new guidance.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
