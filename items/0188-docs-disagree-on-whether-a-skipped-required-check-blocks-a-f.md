# #188 Docs disagree on whether a skipped required check blocks a Forgejo merge

- Kind: issue, state: closed, by cody, created 2026-12-06T15:43:34-08:00
- Labels: status:in-progress, type:bug; milestone: none

Two texts here disagree on what Forgejo branch protection does with a required check whose job was skipped:

- `conventions/shell-and-workflows.md` (the path-gate bullet): "A gated job is never a required check: a skipped required check blocks the merge."
- `shared/packaging/macos-scope.sh` (header): "A skipped job still satisfies a required check, which is what lets a Renovate PR merge without waiting on a Mac."

Forgejo 17 posts such a status with state `skipped` (seen on bryantserver/k8s, `Validate manifests / ... (pull_request)`, 2026-12-06). Which one protection accepts decides whether the macOS scope gate works and whether the convention is right. Prove it on a throwaway repo (a required context whose job is skipped), then correct the wrong text.

Found in the commit review for #187. gitea-mq's own reading of the merge branch is separate: it counts `skipped` as passing (upstream `internal/forge/forge.go`), which #187's adoption steps cover.

## cody, 2026-12-31T00:29:23-08:00

December 31, 12:31 AM PT. Settled in PR 264, merged at 12:29 AM: on Forgejo 17.0.5 a skipped required check counts as passed. A required check that never reported still blocks.

- The convention said the opposite and is corrected. The header of `macos-scope.sh` was right.
- A job skipped because its gate job failed counts as passed too, so a broken gate lets required tests go unrun. The convention gives the form that prevents it.
- Two of the 42 repos with required checks have that hole, both in their macOS tests: SisyphusMD/dreame-valetudo#398 and SisyphusMD/whiskerless#326. Fixes are in review.

Tried on two private throwaway repos, both deleted.

Written by an assistant session on Cody's behalf.
