# #171 feat(manifest): take the git host's addresses from owner Actions variables

- Kind: pull, state: closed, by cody, created 2026-11-28T18:54:05-08:00
- Labels: none; milestone: none
- feat/host-vars -> main, merged: True

Closes #168

The git host's addresses move out of the owner manifests into owner-level Actions variables, so a public owner's `.project-rules` names no internal host and can be public, and an owner with a recorded AI review exemption stays in `Owners`.

- The shared read step (gate-lint's Lint and Secrets, review, archive, and Owners) maps `vars.LLM_URL`, `vars.PACKAGE_INDEX` and `vars.RELEASE_MIRROR` in as `HOST_*`. `manifest.py env` checks each against the URL pattern the manifest keys had (no trailing `/` on the release mirror) and hands it on through `$GITHUB_ENV`; an unset one fails the job (`LLM_URL` only when AI review is required). Messages name the variable, never its value.
- `ai-review.py` errors on a missing `LLM_URL` instead of calling nothing.
- Drift compares only `ai_review`, skipping an owner with a recorded exemption.
- Visibility: a manifest repo may be public under a public owner, unless its `env.json` still has a host key, which enforces dropping the keys before the flip.
- `manifest.py` still accepts `llm_url`, `package_index` and `release_mirror` (pattern-checked, never emitted or compared), because every job fetches it from main and rejects unknown keys. #170 removes that once every owner's manifest has dropped them.
- RULES.md, docs/adopting.md, CONTRIBUTING.md and the callers' comments stop saying the manifest is always private. Only comments change in the callers, so `Copies match` needs no re-copy.

Rollout: the variables are already set on the house owners (SisyphusMD, bryantserver, cody). The HP host's humblepixels needs `PACKAGE_INDEX` and `RELEASE_MIRROR` before this merges, since its mirror of this repo syncs within 10 minutes. Then the `.project-rules` PRs drop the keys, and then `SisyphusMD/.project-rules` goes public.

Checks: `Owners` runs main's copy under `pull_request_target`, so it stays red on the existing drift until this merges. The changed shared jobs are called `@main`, so this PR's own Lint, Secrets and AI review run the old code; the new read step is proven by the tests against fixtures.


## forgejo-actions, 2026-11-28T19:11:22-08:00

<!-- ai-review -->
**AI review** of `e5bbe4ac5f`: The PR correctly moves host addresses from owner manifests into owner-level Actions variables, with proper validation, fail-closed behavior, backward compatibility for un-migrated manifests, and comprehensive test coverage. No correctness, security, or process issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
