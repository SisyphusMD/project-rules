# #245 Run the shared Lint and Secrets tools in a container

- Kind: issue, state: open, by cody, created 2026-12-29T09:33:26-08:00
- Labels: status:in-progress, type:feature; milestone: none

## What
The shared Lint and Secrets jobs run ruff, yamllint, `py_compile` and gitleaks through `.forgejo/scripts/run-boxed.sh`, like the repos that already use it.

- The image is one line in `.forgejo/box-image` here, with its digest.
- `run-boxed.sh` takes the package index as an option.
- The two jobs pick their runner with `BOX_RUNNER`, because they need Docker.

## Done when
- [ ] Both jobs find what they find today, and each tool alone turns its job red.
- [ ] A missing Docker or an image that can't be fetched ends red with a line that says so. There is no fallback.
- [ ] The job names stay as they are.
- [ ] A person merges updates of the image, after a run with the new one.
- [ ] `docs/adopting.md` explains `BOX_RUNNER`.
- [ ] Every repo with a copy of `run-boxed.sh` has its re-copy ready.

## cody, 2026-12-29T09:36:12-08:00

**Way back.** If the new jobs are broken on `main`, a pull request that reverts them can't pass `Lint` and `Secrets` itself, because both always run what is on `main`. So this uses rule 20 (break-glass):

1. The revert is ready as a branch before the change is merged.
2. The maintainer, or whoever they name, takes only `CI / Lint (pull_request_target)` and `CI / Secrets (pull_request_target)` off the required checks of this repo's `main`, or only the one that is broken.
3. The revert goes through the merge queue. All other required checks stay, among them the job that runs the same linters from the pull request's own files. gitleaks runs by hand on it, and the result is posted there.
4. Both lines go back right after the merge, with a comment here on what was merged without them.

No other repo's protection changes; its open pull requests only need a new run.

No revert is needed when a runner has no Docker (set `BOX_RUNNER` to a label that has it), or when the image can't be fetched (the jobs work again once its registry answers).

## cody, 2026-12-30T15:05:15-08:00

Decision: The way back is approved for one case only: the new version of the shared Lint and Secrets jobs blocks changes across the repos. Then the maintainers' orchestrator takes both checks off this repo's required list for the one pull request that reverts it, and requires both again right after the merge. gitleaks runs by hand on that change, with the result in a comment. Why: Both checks run from main, so a broken version would also block its own repair.

Decided by: Cody, 2026-12-30.

## cody, 2026-12-31T13:27:01-08:00

Status, December 31: the change and its way back are finished and tested on the current `main`, and wait for clearance. Nothing is pushed yet.

## cody, 2026-12-31T14:28:16-08:00

Status, December 31: the final version also ran on the second server's runners, green on a clean commit and red on planted faults for the right reasons. The image step took under a second each time and downloaded no layers. The merge is planned for January 2.
