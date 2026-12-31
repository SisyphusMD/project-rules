# #248 fix(gate): never follow a redirect on a git command that sends a token (git would send it to the new host, #246)

- Kind: pull, state: closed, by cody, created 2026-12-30T05:01:02-08:00
- Labels: merge-queue; milestone: none
- refs/pull/248/head -> main, merged: True

Closes #246

The shared jobs send a token when they fetch the gate scripts, the owner's manifest and the base commit. Git keeps that token when it follows a redirect, so a redirect from the git host to another host would have taken it along. All 18 commands now refuse redirects, as the archive's export step already does.

**Checked first**, because these commands run in every repo's checks: none of the addresses they use redirects today, on both git hosts.

A new test fails if a workflow sends a token without this setting.


## forgejo-actions, 2026-12-30T05:01:47-08:00

<!-- ai-review -->
**AI review** of `8cc60b4bd7`: Clean, focused security fix: adds `-c http.followRedirects=false` to all 18 git commands that send a token via `http.extraHeader`, preventing token leakage on redirects. The new test correctly guards against regressions by scanning every workflow for `extraHeader` usage and asserting the redirect guard is present. CHANGELOG updated, diff is small and single-concern.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
