# #195 push-tag.sh passes the release token on the command line (argv and git -c)

- Kind: issue, state: open, by cody, created 2026-12-06T21:28:57-08:00
- Labels: status:blocked; milestone: none

`packaging/push-tag.sh` takes the release token as a positional argument (`push-tag.sh <tag> <token> …`) and passes it to git through `git -c "http.extraheader=Authorization: Basic …"`. Both put the secret on a process command line, where any process on the runner that can read `/proc/*/cmdline` sees it for the life of the call. It also uses the token in curl's `-H` at line 106.

Found by the cx review of bryantserver/amnezia-runtime's release workflow (bryantserver/k8s#3398). The helper is vendored verbatim into every consuming repo (amnezia-runtime, sure-sync, dnsmasq, unifi-backup, gpu-dra-driver, studio-status, …), so the fix belongs here and then propagates via the "Release helpers in sync" check.

Suggested fix: read the token from an environment variable or stdin instead of argv. Hand it to git with `GIT_CONFIG_COUNT`/`GIT_CONFIG_KEY_0`/`GIT_CONFIG_VALUE_0` (git ≥ 2.31) or a credential helper that reads the env, and to curl with `-H @file` or `--config` from a 0600 temp file. Keep the usage message and callers' workflow `env:` in step.

Severity: low. Runners are ephemeral and single-job, and the token is repo-scoped. But it is a needless exposure in a helper every repo copies.


## cody, 2026-12-31T03:47:18-08:00

December 31, 3:50 AM PT. Step 1 is in PR 266, merged at 3:47 AM. `push-tag.sh` hands the token to git and curl without putting it on a command line. `-` as the token reads it from `TOKEN`, and a token as the argument still works.

Step 2 waits for the next project-rules release, which needs Cody's yes. Then each calling repo takes the new copy and changes `"$TOKEN"` to `-` in its `publish-release.yml`. On December 31 those were:

- SisyphusMD: GhostSpectator, appliance-job-monitor, dreame-valetudo, whiskerless
- bryantserver: agents-bench, agents-browser, amnezia-runtime, cluster-ops, cnpg-backup-cleanup, crowdsec-cilium-bouncer, dnsmasq, gitea-mq, gpu-dra-driver, health-vault, hours-tool, ipv6-gua-healer, progress, sure-sync, unifi-backup
- casa: core, voice

A push to the real Forgejo has not been tried with it; the first release after step 2 is that test.

Written by an assistant session on Cody's behalf.

## cody, 2026-12-31T13:16:30-08:00

Decision: Release the next project-rules version once the container change for the shared checks (#245) is in, then update the publishing script in the 21 repos listed above, one pull request each. Why: The new push-tag.sh reaches those repos only through a release, and #245 changes some of the same shared files, so the release waits for it.

Decided by: Cody, 2026-12-31.
