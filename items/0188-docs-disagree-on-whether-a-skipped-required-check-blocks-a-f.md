# #188 Docs disagree on whether a skipped required check blocks a Forgejo merge

- Kind: issue, state: open, by cody, created 2026-12-06T15:43:34-08:00
- Labels: type:bug; milestone: none

Two texts here disagree on what Forgejo branch protection does with a required check whose job was skipped:

- `conventions/shell-and-workflows.md` (the path-gate bullet): "A gated job is never a required check: a skipped required check blocks the merge."
- `shared/packaging/macos-scope.sh` (header): "A skipped job still satisfies a required check, which is what lets a Renovate PR merge without waiting on a Mac."

Forgejo 17 posts such a status with state `skipped` (seen on bryantserver/k8s, `Validate manifests / ... (pull_request)`, 2026-12-06). Which one protection accepts decides whether the macOS scope gate works and whether the convention is right. Prove it on a throwaway repo (a required context whose job is skipped), then correct the wrong text.

Found in the commit review for #187. gitea-mq's own reading of the merge branch is separate: it counts `skipped` as passing (upstream `internal/forge/forge.go`), which #187's adoption steps cover.
