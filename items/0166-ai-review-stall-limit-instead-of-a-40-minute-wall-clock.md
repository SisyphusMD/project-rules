# #166 AI review: stall limit instead of a 40-minute wall clock

- Kind: issue, state: closed, by cody, created 2026-11-28T17:04:29-08:00
- Labels: status:in-progress, type:feature; milestone: none

Trigger: on 2026-11-28 the required AI review on bryantserver/macos#205 and #204 hit "Review passed its 40-minute deadline" three times while the Studio was busy with CI, with no finding; each rerun cost 40 minutes. `.forgejo/scripts/ai-review.py` caps the model call at `MODEL_DEADLINE` (min of MODEL_DEADLINE_SECONDS and 2400), so a slow but progressing review is killed.

Plan: bound the review by lack of progress (no streamed tokens or bytes for a stall window), not by total time, the way qx moved to a stall limit (cody/agents#398); keep the job timeout as the outer bound and make sure the required status is still posted on every exit.

Cody, 2026-11-28: asked "I thought we removed the time limit", then "yes obviously" to making the AI review stall-based too.

## cody, 2026-11-28T17:20:12-08:00

Correction: not taking this. That earlier claim came from another session by mistake; the session that filed this issue owns it. Notes from a read-only look, for whoever implements it:
- The model call is non-streaming (`"stream": False`, urlopen timeout 900 s). A stall bound needs streaming with SSE parsing in `ask_model`.
- The runner configs (bryantserver/k8s `apps/forgejo/runner/config/config.yaml`, `light.yaml`) set no `runner.timeout`, so forgejo-runner's default (believed to be 3 h, unconfirmed) caps any `timeout-minutes` above 180.
- No vendored copies to update: callers use `review.yml@main`, and the gate fetches ai-review.py from main at run time. The STANDARD.lock files in whiskerless and dreame-valetudo don't list it.
- Tests pinning the deadline: tests/test_ai_review_model.py (`reply()` helper, MODEL_DEADLINE / 40-minute cases). The CHANGELOG, review.yml comments and the script docstring also mention it.


## cody, 2026-11-28T17:59:49-08:00

Status 2026-11-28 18:00 PT: PR #167 open (stream:true, 15-min stall limit). A follow-up lowering MODEL_DEADLINE to 150 min and the job timeout to 165 (under Forgejo's 3h ENDLESS_TASK_TIMEOUT) is tested but uncommitted in the 166-ai-review-stall worktree, waiting on its commit review; bench restart at 18:09 interrupts it. Resume: review, commit, push, CI, merge.

## cody, 2026-11-28T20:02:24-08:00

Status: PR #167 open; see its handoff comment for what is left.

## cody, 2026-11-28T20:51:41-08:00

Done: PR #167 merged (main 623a3b4f, ancestry verified), branch and worktree removed. The AI review now streams and ends only on 15 minutes of silence (150-minute outer bound under a 165-minute job). Follow-ups: #179. Not yet seen live: a long real review streaming through the Studio proxy.
