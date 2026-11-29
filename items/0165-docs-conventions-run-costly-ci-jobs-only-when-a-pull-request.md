# #165 docs(conventions): run costly CI jobs only when a pull request changes what they test

- Kind: pull, state: closed, by cody, created 2026-11-28T16:56:04-08:00
- Labels: none; milestone: none
- refs/pull/165/head -> main, merged: True

Closes #164

Adds a workflow convention: a pull request runs a costly or scarce-runner job only when it changes what that job tests. A cheap first job recomputes the merge base from full history with the PR's head SHA, because Forgejo's `paths:` filter uses the merge base recorded in the event, which goes stale once main moves. Pushes to the default branch skip the gate; the gate script has its own test; a gated job is never required; the persistent-runner trust check still applies.

The reference, bryantserver/progress#445, adds the gate script, its test and the trust check to Progress's iOS workflow.

No tests: a documentation convention, no code.


## forgejo-actions, 2026-11-28T17:01:49-08:00

<!-- ai-review -->
**AI review** of `7d446a3186`: Clean, focused documentation PR adding a workflow convention for gating costly CI jobs on changed paths, with a correct `No tests:` justification (markdown convention, no code in this repo). The convention accurately describes the Forgejo stale-merge-base problem, the recompute-gate pattern, and the constraints (never a required check, trust check still applies).

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
