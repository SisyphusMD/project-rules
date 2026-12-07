# #196 gate-lint gitleaks download is x64-only, so the shared gates fail on arm64 runners

- Kind: issue, state: closed, by cody, created 2026-12-06T23:54:07-08:00
- Labels: status:ready, type:bug; milestone: none

gate-lint.yml (lines 169-174) pins and downloads `gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz` with one x64 SHA256. When a repo or org sets LIGHT_RUNNER to an arm64 label, the gate runs on arm64 and `CI / Secrets` plus shared-lint fail in about 3 s.

Observed 2026-12-06 about 23:40-23:50 PT: the humblepixels org set LIGHT_RUNNER=ubuntu-arm64, and its project-rules gates failed this way. HP reverted the variable; house repos are unaffected while LIGHT_RUNNER stays x64.

Fix: choose the tarball by `uname -m` (x86_64 -> x64, aarch64 -> arm64) and pin both SHA256s, keeping the Renovate comment so both hashes move together. Prove it on an arm64 runner and an x64 runner.

## cody, 2026-12-07T00:34:12-08:00

PR opened to close this: picks the gitleaks tarball by `uname -m` with a pinned hash per architecture; both hashes verified against the v8.28.0 checksums file. Renovate still bumps only the version; the two checksums stay a manual step, and the bump PR's note now says so (known gap, not new).
