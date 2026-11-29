# #176 chore(manifest): reject the host keys the Actions variables replaced

- Kind: pull, state: closed, by cody, created 2026-11-28T19:19:46-08:00
- Labels: none; milestone: none
- chore/drop-legacy-host-keys -> main, merged: True

Closes #170

`llm_url`, `package_index` and `release_mirror` are unknown manifest keys again, so a manifest that brings one back fails the read. Drops the tolerance from #171, its visibility branch and the tests and doc sentence that covered it.

Merge only after every owner's `.project-rules` has dropped the keys (SisyphusMD done; bryantserver, cody and humblepixels PRs open). Until then the manifests that still carry them would fail every gate under their owner.


## forgejo-actions, 2026-11-28T19:27:19-08:00

<!-- ai-review -->
**AI review** of `abce1cb98a`: Clean removal of the LEGACY tolerance from manifest.py, with tests updated to verify the keys are now rejected as unknown. The code, tests, docs, and changelog are all consistent and correctly scoped to #170.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
