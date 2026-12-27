# #238 Install the linters and test tools from hash-locked lists

- Kind: issue, state: closed, by cody, created 2026-12-26T11:31:57-08:00
- Labels: status:in-progress, type:chore; milestone: none

The shared Lint job and this repo's tests install ruff, yamllint, pytest and PyYAML by version. The packages those bring along are not pinned, so two runs of the same commit can install different files.

- One hash-locked list for the linters and one for the tests, including every dependency.
- Both installs use `--require-hashes --only-binary :all:`.
- The Lint job reads its list from main, like the gate scripts. This repo's tests install the same list from the pull request, so an update is tried before every repo gets it.
- Renovate updates version and hashes together (`pip-compile` manager with `uv pip compile`), as it already does in other repos.
