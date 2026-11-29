# #157 Nothing reaches main except through a PR

- Kind: issue, state: open, by cody, created 2026-11-28T08:33:25-08:00
- Labels: status:in-progress, type:chore; milestone: none

Cody (2026-11-28): "Does anyone bypass the rules and go straight to main anywhere? If so, need to fix that behavior." Also: "build babysitter to work following the same rules as everyone else."

Sweep of forgejo.bryantserver.com (57 repos, single-parent commits on main's first-parent chain with no PR behind them, since 11/15):

Automation writing main directly:
- renovate-babysitter: sentinel and main-red reverts on k8s (now refused there) and self-recovery reverts on annex: bryantserver/renovate-babysitter#121
- progress releases: bryantserver/progress#428
- renovate-babysitter releases: bryantserver/renovate-babysitter#126
- agents-state `state:` commits on cody/agents, memory sync on cody/agents-memory, the hours bot on cody/aster-timecards: cody/agents#359

Repos whose main still allows direct pushes, so agents push there too: bryantserver/{annex, agents-bench, agents-browser, alert-responder, blocky, cnpg-backup-cleanup, crowdsec-cilium-bouncer, dnsmasq, gpu-dra-driver, ipv6-gua-healer, progress, renovate-babysitter, unifi-backup}, cody/agents and cody/agents-memory; with no protection at all: bryantserver/{amnezia-runtime, outpost, walk}, cody/{aster-timecards, chargespeed, fastmail, house3d, living-room-tv, sparkyfitness-ci} and the four `.project-rules` owner repos. Each gets protected per docs/adopting.md (proof runs first), adopting the rules where it has not.

Already fine: k8s, nas, health-vault, household-assistant, homebrew-tap, archiver, dreame-valetudo, whiskerless, GhostSpectator, appliance-job-monitor, casa, macos, project-rules. Out of scope: cody/sparkyfitness and cody/conduit (upstream forks) and the humblepixels tenant (project-rules#133).

Orchestrator: session "No direct pushes to main".


## cody, 2026-11-28T09:20:22-08:00

Progress: GhostSpectator, nas and health-vault now block direct pushes (admins included, branch up to date). progress releases go through release PRs (progress#429 merged); its first real release is next. Babysitter revert-by-PR is being built (renovate-babysitter#121, design on the issue). Cody: machine-written data goes to main by batched PRs like everyone else (cody/agents#359). The 12 container-image repos share one release.yml that pushes HEAD:main plus the tag, and none has adopted the rules; dnsmasq is the pilot (adoption + release-PR flow), then the same change rolls to the other 11.
