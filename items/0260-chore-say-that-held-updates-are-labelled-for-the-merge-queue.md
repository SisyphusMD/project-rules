# #260 chore: say that held updates are labelled for the merge queue (a direct merge is refused here, #216)

- Kind: pull, state: closed, by cody, created 2026-12-30T14:31:03-08:00
- Labels: merge-queue; milestone: none
- refs/pull/260/head -> main, merged: True

Closes #216.

A direct merge is refused here since the repo joined the merge queue, but the notes on held ShellCheck and gitleaks updates still told a person to merge them. They now say to add the `merge-queue` label once the check in the note is done.
The guide's sentence that a held update is "never queued" now says that Renovate never queues it and a person labels it.


## forgejo-actions, 2026-12-30T14:37:22-08:00

<!-- ai-review -->
**AI review** of `e5ac8b5425`: The wording changes align the held Renovate pins and adoption guide with the merge-queue flow, and the touched test comment matches the new instruction. I found no correctness, security, data-loss, or rule violations in the diff.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
