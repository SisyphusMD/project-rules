# #170 Drop the manifest's legacy host keys once every owner has removed them

- Kind: issue, state: closed, by cody, created 2026-11-28T18:51:00-08:00
- Labels: status:blocked, type:chore; milestone: none

Trigger: every owner's `.project-rules/env.json` on both git hosts has dropped `llm_url`, `package_index` and `release_mirror` (step (c) of #168).

Plan: remove the `LEGACY` tolerance from `.forgejo/scripts/manifest.py`, so those keys are unknown keys again and fail the read; drop the legacy-key branch of the visibility check and the tests and doc sentences that cover it (docs/adopting.md, the host variables bullet).

Why later: #168 moves the host addresses into owner-level Actions variables. `manifest.py` accepts and ignores the old keys meanwhile, because every job fetches it from main and rejects unknown keys, so dropping them in the same change would fail every gate between that merge and the manifest PRs.

Cody's words (on #168): "a fix that allows sisyphusmd to stay fully public and humblepixels to be an owner with that one exception".
