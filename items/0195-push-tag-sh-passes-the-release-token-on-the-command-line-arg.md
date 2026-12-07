# #195 push-tag.sh passes the release token on the command line (argv and git -c)

- Kind: issue, state: open, by cody, created 2026-12-06T21:28:57-08:00
- Labels: none; milestone: none

`packaging/push-tag.sh` takes the release token as a positional argument (`push-tag.sh <tag> <token> …`) and passes it to git through `git -c "http.extraheader=Authorization: Basic …"`. Both put the secret on a process command line, where any process on the runner that can read `/proc/*/cmdline` sees it for the life of the call. It also uses the token in curl's `-H` at line 106.

Found by the cx review of bryantserver/amnezia-runtime's release workflow (bryantserver/k8s#3398). The helper is vendored verbatim into every consuming repo (amnezia-runtime, sure-sync, dnsmasq, unifi-backup, gpu-dra-driver, studio-status, …), so the fix belongs here and then propagates via the "Release helpers in sync" check.

Suggested fix: read the token from an environment variable or stdin instead of argv. Hand it to git with `GIT_CONFIG_COUNT`/`GIT_CONFIG_KEY_0`/`GIT_CONFIG_VALUE_0` (git ≥ 2.31) or a credential helper that reads the env, and to curl with `-H @file` or `--config` from a 0600 temp file. Keep the usage message and callers' workflow `env:` in step.

Severity: low. Runners are ephemeral and single-job, and the token is repo-scoped. But it is a needless exposure in a helper every repo copies.
