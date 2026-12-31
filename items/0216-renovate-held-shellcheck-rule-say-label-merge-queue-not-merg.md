# #216 Renovate held-ShellCheck rule: say label merge-queue, not merge

- Kind: issue, state: closed, by cody, created 2026-12-08T11:24:42-08:00
- Labels: status:in-progress; milestone: none

Found 12/8 during merge-queue batch 2 (cody/agents#826). This repo now merges through gitea-mq: a direct merge is refused until the `gitea-mq` check passes. The held ShellCheck rule in `.renovaterc.json` still says "a person merges it after reading that job". On a queued repo a person labels it `merge-queue` instead. Update the wording.

## cody, 2026-12-30T14:38:30-08:00

December 30, 2:40 PM PT. Done in PR 260. The notes on held ShellCheck and gitleaks updates now say to add the `merge-queue` label, not to merge. The guide's sentence that a held update is "never queued" now says that Renovate never queues it, and a person labels it once the check is done.

Written by an assistant session on Cody's behalf.
