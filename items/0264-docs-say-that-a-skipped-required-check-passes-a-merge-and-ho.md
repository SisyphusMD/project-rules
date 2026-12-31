# #264 docs: say that a skipped required check passes a merge, and how a gated one stays safe (the convention claimed it blocks, #188)

- Kind: pull, state: closed, by cody, created 2026-12-31T00:25:51-08:00
- Labels: merge-queue; milestone: none
- refs/pull/264/head -> main, merged: True

Closes #188.

The convention said a skipped required check blocks a merge. It does not. Tried on private throwaway repos on this Forgejo (17.0.5), since deleted:

| Required check | Merge |
| --- | --- |
| one that never reported | refused: `Not all required status checks successful` |
| a job skipped by its own `if:` | went through |
| two jobs skipped because their gate job failed | went through |

So the header of `shared/packaging/macos-scope.sh` is right and stays as it is. The third row is a hole, though: a broken gate lets required tests pass unrun. The convention now gives the form that closes it, and `docs/adopting.md` no longer hints that Forgejo treats a skip differently from the merge queue. In the same trial, jobs written that way ran although the gate had failed.

I checked the required jobs of the 42 house repos on this Forgejo that have required checks. Two have the hole, both in their macOS tests, and it is filed in each: dreame-valetudo and whiskerless.


## forgejo-actions, 2026-12-31T00:26:26-08:00

<!-- ai-review -->
**AI review** of `8b1b1f3ad5`: Focused documentation correction aligning the convention and adopting guide with empirically verified Forgejo behavior (skipped required checks pass), plus the safe `if:` pattern for required gated jobs. All changes serve #188; no code changes, so no tests are needed.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
