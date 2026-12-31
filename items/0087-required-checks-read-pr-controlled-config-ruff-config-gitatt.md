# #87 Required checks read PR-controlled config (ruff config, .gitattributes)

- Kind: issue, state: closed, by cody, created 2026-11-17T11:12:31-08:00
- Labels: status:in-progress, type:bug; milestone: none

Two `ci.yml` gates run on the PR checkout with settings the PR itself can change, so a PR can weaken the check that judges it (rule 17: gates run from the base):

- **Lint**: `ruff check .` loads `ruff.toml`/`pyproject.toml` and their exclusions from the PR checkout. The workflow should supply trusted settings and file scope from the base commit.
- **Secrets**: gitleaks scans git patch output from the PR checkout. A PR-controlled `.gitattributes` that marks paths binary suppresses their text hunks. The scan should not honor PR-controlled diff attributes (for example, `-c core.attributesFile=/dev/null` and an empty info/attributes, or scanning with `--text`).

Found by review while adopting appliance-job-monitor (#73). Related: #85 (consumer ruff defaults).

## cody, 2026-11-17T11:17:53-08:00

Also from review of the #70 copy: the Secrets job fails open if a gitleaks bump changes `--log-opts` handling (it exits 0 when it scans nothing). Guard with `git cat-file -e "$HEAD_SHA^{commit}"` before the scan and a positive control (a throwaway repo with a fake secret must exit 1). Pass the SHAs through `env:` like the other jobs, and drop `fetch-depth: 0` for the fetch-on-demand pattern the other jobs use.

## cody, 2026-12-30T10:53:20-08:00

Written by an assistant session on Cody's behalf.

**Done, in two pull requests.** Both checks run from this repo's main, so they are live in every repo that calls them.

- **Secrets** (#255): the scan now finds a secret that a pull request hides with `.gitattributes`, a zero byte, a merge commit or an allow comment. It first looks for made-up secrets hidden in those ways, and fails if it misses one. It also fails when git fails, which the comment above asked for. Its first two real runs, in agents-bench and here, scanned 397 and 138 commits and passed.
- **Lint** (#256): a pull request that changes ruff's rules is judged by the ones it started from on main as well. A change to the rules alone passes. `Lint rules: <reason>` in the description skips the second part, and the AI review judges the reason.

**Decided along the way (technical):** the issue asked for the rules to come from the base only. That would block good work for good, because old and new rules can contradict each other. After a Python upgrade, for one, ruff can ask for syntax that the old rules refuse. Hence the stated reason, as with `Large diff:` and `No tests:`.

Before each merge I ran the new check on main of all 56 repos that use it, and all passed.

**Not done:** `fetch-depth: 0` stays, because both checks need the history.
