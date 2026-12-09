# #216 Renovate held-ShellCheck rule: say label merge-queue, not merge

- Kind: issue, state: open, by cody, created 2026-12-08T11:24:42-08:00
- Labels: none; milestone: none

Found 12/8 during merge-queue batch 2 (cody/agents#826). This repo now merges through gitea-mq: a direct merge is refused until the `gitea-mq` check passes. The held ShellCheck rule in `.renovaterc.json` still says "a person merges it after reading that job". On a queued repo a person labels it `merge-queue` instead. Update the wording.
