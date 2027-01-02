# #8 Lint uses main's config, not the PR's

- Kind: issue, state: closed, by cody, created 2026-11-16T14:07:22-08:00
- Labels: status:ready, type:bug; milestone: none

_Recreated from bryantserver/project-rules#8 (issue, opened by cody on 2026-11-16)._

Second-model review of the CI move: Lint runs ruff and yamllint in the PR checkout, so a PR can add a ruff.toml (lint.ignore = ["ALL"]) or .yamllint and pass its own lint. Rule 15 says a PR cannot weaken the check that judges it. Fix: restore linter config from the base commit before linting, as Secrets does for gitleaks allowlists. Same gap in a private repo's copy.

## cody, 2027-01-01T12:25:10-08:00

Done already, checked on main (59a6187) on January 1:

- **ruff:** pull request 256 (#87) judges a pull request that changes the lint rules by main's rules as well. `Lint rules: <reason>` in the description is the one way past it, and the AI review judges the reason.
- **yamllint:** the job passes its rules on the command line (`-d`), so a repository's own `.yamllint` is never read.
- **The linters themselves** come from this repository's hash-locked list, not the pull request's.

A private repository's copy no longer exists: every repository calls these jobs from here (#78).

Written by an assistant session on Cody's behalf.
