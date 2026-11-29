# #161 feat(workflows): pick the waiting jobs' runner label from LIGHT_RUNNER

- Kind: pull, state: closed, by cody, created 2026-11-28T13:45:03-08:00
- Labels: none; milestone: none
- feat/selectable-runs-on -> main, merged: True

Makes the runner label of the shared gate, lint and review jobs selectable per instance, repo or owner, with `ubuntu-latest` as the fallback.

Closes #160

`runs-on: ubuntu-latest` becomes `runs-on: ${{ vars.LIGHT_RUNNER || 'ubuntu-latest' }}` on every job of `gate.yml`, `gate-lint.yml` and `review.yml`. With the variable unset or empty nothing changes (the Humble Pixels instance has no light pool and sets nothing). Where a pool of light runners exists, setting the Actions variable `LIGHT_RUNNER` to its label routes only these mostly-waiting jobs there.

Verified on Forgejo 17.0.2 (throwaway private repos, since deleted), reading `action_run_job.runs_on`: inside a reusable workflow the expression resolves to `ubuntu-latest` with the variable unset and to its value when set, including a caller in another repo calling this branch's `review.yml` (the caller's variable applies).

Tests: `test_the_waiting_jobs_pick_their_runner_label_with_a_fallback` fails on main's `ubuntu-latest` and passes here. `tests.yml`, `owners.yml` and `archive.yml` are unchanged.


## forgejo-actions, 2026-11-28T14:08:55-08:00

<!-- ai-review -->
**AI review** of `be054292cb`: Clean, well-scoped PR that makes the runner label configurable via a variable with a safe fallback, adds a regression test, and updates docs and changelog in the same PR. No issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
