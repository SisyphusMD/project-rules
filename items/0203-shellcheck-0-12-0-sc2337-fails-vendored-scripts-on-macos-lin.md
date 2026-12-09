# #203 ShellCheck 0.12.0 SC2337 fails vendored scripts on macOS; Linux gate pins 0.11.0

- Kind: issue, state: closed, by cody, created 2026-12-07T14:22:07-08:00
- Labels: type:bug; milestone: none

ShellCheck 0.12.0 adds SC2337: under `pipefail`, `cmd | grep -q ...` can report failure when grep exits early and the upstream command dies of SIGPIPE. The macOS jobs in the consumers install the latest ShellCheck from Homebrew and now fail on 10 vendored lines in `shared/packaging` (`build-bottles.sh`, `check-rc-install-matrix.sh`, `prune-rcs.sh`, `publish-registry.sh`, `wait-for-release.sh`) and on 5 lines in this repo's own `tests/*.sh`.

The Linux gate (`shared/packaging/shellcheck-all.sh`) pins ShellCheck 0.11.0, which does not have the check, so the two sides disagree and the drift went unnoticed.

Plan:
- Fix every flagged line with a here-string or process substitution instead of a pipe into `grep -q`, without disabling the check.
- Bump the pin in `shellcheck-all.sh` to 0.12.0 so the Linux gate enforces the same check the macOS runners get.
- Revendor into each consumer afterwards.
