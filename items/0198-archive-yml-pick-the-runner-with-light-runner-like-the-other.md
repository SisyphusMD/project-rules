# #198 archive.yml: pick the runner with LIGHT_RUNNER like the other shared jobs

- Kind: issue, state: closed, by cody, created 2026-12-07T01:30:38-08:00
- Labels: type:chore; milestone: none

## What

`.forgejo/workflows/archive.yml`, the reusable nightly issue-archive job, hardcodes `runs-on: ubuntu-latest`. Every other shared job (`gate.yml`, `gate-lint.yml`, `review.yml`) already uses `${{ vars.LIGHT_RUNNER || 'ubuntu-latest' }}` (#160), so an owner with a light runner pool cannot move the archive job onto it.

## Plan

- `archive.yml`: `runs-on: ${{ vars.LIGHT_RUNNER || 'ubuntu-latest' }}`. Unchanged while `LIGHT_RUNNER` is unset.
- Add `archive.yml` to the test that pins the waiting jobs' runner label.
- Checked every step for architecture-specific binaries: it runs only git, base64, timeout and `python3 -I` on repo scripts, so nothing needs the per-arch handling #196 gave gate-lint.

## Not in scope: the `hygiene` job in `tests.yml`

It was requested for consistency, but `test_shared_workflows.py` records that `hygiene` deliberately stays off the light pool because its shellcheck runs in a throwaway Docker container, and the light pool is for jobs that need no Docker. Moving it would break this repo's own CI on any owner whose light pool has no Docker. Left on `ubuntu-latest` unless someone shows the pool has Docker. (The pinned shellcheck image is multi-arch, including arm64, so architecture alone would not block it.)
