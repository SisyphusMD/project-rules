# #204 fix(shell): read grep -q input from here-strings, pin ShellCheck 0.12.0

- Kind: pull, state: closed, by cody, created 2026-12-07T15:26:13-08:00
- Labels: none; milestone: none
- refs/pull/204/head -> main, merged: True

Closes #203

ShellCheck 0.12.0 reports SC2337 for `cmd | grep -q ...` under `pipefail`. The macOS jobs install the latest ShellCheck, so they failed on these lines, while the Linux gate pinned 0.11.0 and passed.

- Every flagged line in the vendored `shared/packaging` scripts and this repo's shell tests now reads from a here-string or process substitution. The check stays on. In `check-rc-install-matrix.sh` the tag listing is captured and checked first, so a listing that fails part-way still stops the preflight.
- `shellcheck-all.sh` pins 0.12.0 (digest checked against the registry), so the Linux gate fails on what macOS fails on. The macOS jobs install ShellCheck unpinned from Homebrew, so a newer release still reaches them first; the pin comment says so.
- Verified: ShellCheck 0.12.0 over every tracked script is clean, the shell tests and the full pytest suite pass.

The consumers need a standard release after this merges to pick the fixed copies up.


## forgejo-actions, 2026-12-07T15:30:35-08:00

<!-- ai-review -->
**AI review** of `36767c0c3c`: Clean, focused fix: every `cmd | grep -q` pipe is replaced with a here-string or process substitution to satisfy ShellCheck 0.12.0's SC2337, the Linux gate pin is bumped to match macOS, and the one behavioral addition in check-rc-install-matrix.sh (checking git tag's exit status) is a necessary consequence of capturing the output to eliminate the pipe. No correctness, security, or test-coverage issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
