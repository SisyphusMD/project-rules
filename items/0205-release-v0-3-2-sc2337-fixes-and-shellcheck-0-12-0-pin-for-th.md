# #205 Release v0.3.2: SC2337 fixes and ShellCheck 0.12.0 pin for the consumers

- Kind: issue, state: closed, by cody, created 2026-12-07T16:14:29-08:00
- Labels: type:chore; milestone: none

Cut v0.3.2 so the consumers can revendor the fixed shared scripts and the ShellCheck 0.12.0 pin (merged in #204). Their macOS jobs fail on the old copies. The Unreleased entries also carry the CI queueing change, the Renovate queue-label docs, the archive runner variable and the gitleaks architecture fix.
