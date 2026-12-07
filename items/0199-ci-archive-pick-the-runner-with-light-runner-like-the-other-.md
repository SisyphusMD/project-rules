# #199 ci(archive): pick the runner with LIGHT_RUNNER like the other shared jobs

- Kind: pull, state: closed, by cody, created 2026-12-07T01:33:39-08:00
- Labels: none; milestone: none
- refs/pull/199/head -> main, merged: True

`archive.yml` now picks its runner with `${{ vars.LIGHT_RUNNER || 'ubuntu-latest' }}`, the form every other shared job uses. Unchanged while `LIGHT_RUNNER` is unset.

- Every step of `archive.yml` runs only git, base64, timeout and `python3 -I` on repo scripts: no architecture-specific binary, so no per-arch handling is needed.
- `hygiene` in `tests.yml` is deliberately left on `ubuntu-latest`: `test_shared_workflows.py` records that its shellcheck runs in a Docker container and the light pool is for jobs needing no Docker. The pinned shellcheck image is multi-arch (arm64 included), so architecture alone would not block it.
- The runner-label test now covers `archive.yml`; `docs/adopting.md` lists it.

Callers use `@main`, so this PR's CI runs main's copy of `archive.yml`; the edit is checked by the test and the full local suite (516 passed), not by a live archive run.

Closes #198


## forgejo-actions, 2026-12-07T01:33:54-08:00

<!-- ai-review -->
**AI review** of `ac201b9b97`: Clean, focused change: archive.yml now uses the LIGHT_RUNNER variable like the other shared jobs, with matching test coverage, docs, and changelog updates. No issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
