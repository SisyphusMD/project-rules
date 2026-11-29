# #173 ci(self-checks): run the short Docker-free self-checks on the light runner pool (only light jobs belong there, #172)

- Kind: pull, state: closed, by cody, created 2026-11-28T19:14:40-08:00
- Labels: none; milestone: none
- refs/pull/173/head -> main, merged: True

Closes #172

Part of bryantserver/k8s#2956: only short, light jobs go to the light runner pool (Cody: "only light jobs should go to light runners").

Moved to `runs-on: ${{ vars.LIGHT_RUNNER || 'ubuntu-latest' }}`, all under about 45 s in their recent runs, no Docker, services or container:
- tests.yml: `quality` (Lint and test the standard's own code, 30 s average), `gate-fetch` (2 s), `vendor` (13 s)
- owners.yml: `manifests` (4 s), `visibility` (3 s)

Left on ubuntu-latest:
- tests.yml `hygiene` (Shell scripts): shellcheck-all.sh runs shellcheck in a throwaway Docker container.
- archive.yml, issue-archive.yml: not short-check jobs (nightly, push a branch).

A test pins which jobs use the light pool and which do not.


## forgejo-actions, 2026-11-28T19:21:17-08:00

<!-- ai-review -->
**AI review** of `15ef2a7d2b`: Clean, minimal PR that moves five short Docker-free self-check jobs to the light runner pool and adds a regression test pinning the assignment. The change directly serves issue #172, the diff is small, and the test would catch a future mis-assignment.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->

## cody, 2026-11-28T20:02:27-08:00

Status 2026-11-28 ~20:10 PT (session closed by Cody's request): CI was broken repo-wide by project-rules #171 until #175 merged (main now a65370f3). Left: update this branch onto its base so CI reruns against fixed main, confirm the moved jobs ran on a light runner and every required check is green, then merge via /forgejo-merge and prune the branch/worktree. Order per bryantserver/k8s#2956: project-rules #173 first, then archiver, homebrew-tap, whiskerless, dreame-valetudo, cody/agents (dispatch Cross-repo tests once after merge and confirm it ran on light), k8s last (message the Casa merge-order session first). (Already updated onto a65370f3, head c754ef4; waiting on checks.)

## cody, 2026-11-28T20:36:51-08:00

Merged (main a1f0ab8). quality, gate-fetch and vendor ran on light runners in the pre-merge run; manifests and visibility run main copy under pull_request_target and move with this merge.
