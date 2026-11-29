# #163 Rules: bot-written data goes by path-restricted direct push (unprotected file patterns plus secrets scan)

- Kind: issue, state: open, by cody, created 2026-11-28T16:29:48-08:00
- Labels: status:ready, type:feature; milestone: none

Machine-written data now reaches main only through PRs (Cody, 2026-11-28, cody/agents#359: "better to go to main and use our same approach as everyone else"). cody/agents#407 moved agents-state to a per-host sync branch plus one batched PR; agents-memory and the aster-timecards hours bot follow. Three shared gates misfit a PR that only carries data:

- **AI review**: a batch over 120,000 diff characters fails closed; the model can raise private memory content as a blocking privacy finding; reviews took 20-34 min against a 10-minute sync cadence, and the concurrency group never cancels, so an active host's PR waits several rounds. A red review stops sync convergence until someone acts.
- **Diff size**: no per-repo limit or exemption (`DIFF_LIMIT` is not wired through gate.yml); the only escape is a `Large diff:` line, which the AI review then judges.
- **Tests with code**: an executable under `state/` (hook copies) trips it; the sync body carries `No tests: machine-written data`.

Lint and Secrets stay as they are (whole-repo; agents-memory already scans before pushing).

Proposal: a repo declares data paths in its standard config on main (read from main, never the PR head, so a PR cannot widen its own exemption). A PR whose every changed path is under a declared data path skips AI review, Diff size and Tests with code, which then report success with a "data-only" description so required contexts still resolve. Any non-data path in the PR runs every gate as now. Also retire the "Automatic memory sync" exception (#101) once agents-memory publishes by PR.

Needs Cody's call on the shape (declared paths in the repo vs. an owner manifest here) before a PR.

## cody, 2026-11-28T18:24:46-08:00

Superseded by Cody's decision on cody/agents#359 (2026-11-28): bot-written data goes by a path-restricted direct push (branch unprotected file patterns plus a client-side secrets scan), not data-only PRs, so no gate exemption is needed. Repurposing this issue: write that rule into RULES.md and adopting.md (what counts as bot data, which patterns, executables and hook/skill copies never included, the pattern list changed only by a full PR), and retire the #101 memory-sync exception into it.

## cody, 2026-11-28T19:00:53-08:00

Status: PAUSED by Cody. First step on resume: prove on a throwaway repo that Forgejo 17's unprotected_file_patterns lets a data-only push through while enable_push is false, and refuses mixed pushes, non-matching paths and force pushes. Then the RULES.md and adopting.md PR.
