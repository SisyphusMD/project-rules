# #265 Four repos run checks that branch protection does not require

- Kind: issue, state: open, by cody, created 2026-12-31T01:52:27-08:00
- Labels: status:ready, type:chore; milestone: none

These checks run on every pull request, but branch protection does not require them, so a pull request can merge with one red. The repos' CONTRIBUTING files do not say why. Found on December 31 by comparing each house repo's required checks with what its last four merged pull requests reported.

| Repo | Check |
| --- | --- |
| bryantserver/unifi-backup | `CI / Build / Publish / Release helpers in sync and tested (pull_request)` |
| bryantserver/ipv6-gua-healer | `CI / Build / Publish / Release helpers in sync and tested (pull_request)` |
| SisyphusMD/archiver | `CI / Build / Publish / Check pull-request job trust gates (pull_request)` |
| SisyphusMD/whiskerless | `CI / HACS (repository validation) (pull_request)` and `CI / hassfest (HA manifest validation) (pull_request)` |

Fifteen other repos already require the release helpers check. All of them were green in the pull requests I read, so nothing is known to have slipped through.

Plan:

1. For the first three: prove a passing and a failing run on a real pull request, confirm the job also runs on `gitea-mq/**`, then require it and add it to that repo's CONTRIBUTING.
2. For whiskerless: decide whether the two outside validators should be able to stop a merge when their service is down. If not, say so in its CONTRIBUTING.

Not gaps: the `shared-gate` and `shared-lint` calling jobs, which `docs/adopting.md` says never to require; bryantserver/k8s, where `Repo guards` requires every selected suite; and bryantserver/progress, whose iOS jobs are left out on purpose (#164).

Written by an assistant session on Cody's behalf.
