# #197 fix(gate-lint): pick the gitleaks tarball by architecture (Go amd64 crashes under qemu on arm64 runners)

- Kind: pull, state: closed, by cody, created 2026-12-07T00:34:12-08:00
- Labels: none; milestone: none
- refs/pull/197/head -> main, merged: True

Closes #196

The `Secrets` job in `gate-lint.yml` downloaded only the linux x64 gitleaks tarball. Go amd64 binaries crash under qemu-user on arm64 runners (`fatal error: lfstack.push`), so the shared CI / Secrets and shared-lint gates failed on ubuntu-arm64.

- The step now picks the tarball by `uname -m` (x86_64 -> x64, aarch64 -> arm64, anything else fails with a clear message) and pins one SHA256 per architecture (`GITLEAKS_SHA256_X64`, `GITLEAKS_SHA256_ARM64`), based on Humble Pixels' proposed patch.
- Both hashes were checked against the published `gitleaks_8.28.0_checksums.txt` for v8.28.0: x64 `a65b5253...a840eb` and arm64 `eff65261...128356` both match.
- Renovate only ever bumped `GITLEAKS_VERSION` (the regex manager matches the `# renovate:` line); the checksum was always a manual step, and the version line is unchanged, so the bump still works. Renovate cannot compute two hashes either, so that gap is known and is not new: the bump PR's note now names both variables and says the job proves only the architecture it ran on, so both must be checked against the release's checksums file.
- `gate-lint.yml` is a called workflow, not a vendored copy, so no copy or lock changes. Tests: 513 passed locally, plus the shell tests.
- Note: the `Secrets` job on this PR runs main's copy of `gate-lint.yml`, so this PR's CI does not exercise the new step; its first run is after merge.


## forgejo-actions, 2026-12-07T00:36:15-08:00

<!-- ai-review -->
**AI review** of `835604b330`: The PR correctly fixes the arm64 gitleaks download by selecting the tarball and checksum via `uname -m`, updates the Renovate notes to reference both checksum variables, and adds a changelog entry. The architecture mapping, checksum pinning, error handling, and Renovate regex-manager interaction are all correct; the diff is minimal and scoped to the issue.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
