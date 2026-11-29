# #177 feat(ai-review): a strong route for risk-labelled PRs and a Studio that cannot start answering

- Kind: pull, state: open, by cody, created 2026-11-28T19:27:22-08:00
- Labels: none; milestone: none
- feat/169-strong-review-route -> main, merged: False

Closes #169

Required AI reviews sat pending for 40+ minutes behind the saturated Mac Studio, which blocked the very fixes for that saturation, and the review had one model route. Now an owner can set a strong route, and the review takes it for high-risk PRs and whenever the Studio cannot start answering in time.

- `risk-kinds.json` (new, repo root) is the one list of the six high-risk kinds Cody decided on #169: security, auth, data-loss, migration, backup, destructive-infra, each with its `risk:` label and a one-line meaning. `ai-review.py` reads it beside `RULES.md` and fails closed when it cannot; rule 15 points at it and does not copy it.
- Strong route: the owner Actions variables `LLM_URL_STRONG` and `MODEL_STRONG` (both or neither), read and checked by `manifest.py` like #171's `LLM_URL` and mapped in by every read step. An owner without them is unchanged: the primary is asked exactly as before, unstreamed, and the comment and status do not change.
- With a strong route: a PR carrying a risk label is reviewed there from the start. Any other PR streams its primary answer, and if no token arrives within `FIRST_TOKEN_SECONDS` (default 300, and never so late that 10 minutes are not left), or the primary fails before its first token (connection, HTTP error, an error event, a malformed or empty stream), the review moves to the strong route for good. Once the primary has sent a token it owns the review, its restate included, and a stream that ends without a finish reason or `[DONE]` is unreadable rather than a finished answer.
- The strong call fits the house gateway: the user message goes as text parts under 100,000 characters (the gateway's per-part limit), and a 503 (no free slot; it has no queue) is waited out by its `Retry-After`, capped at 30 s, while one more call still fits the deadline. Any other error fails closed.
- The comment ends with `Reviewed on the strong route, <model>: <why>.` (or the primary route), and every status from `Reviewing` on carries `[strong route]` or `[primary route]`. The why is fixed text (the risk labels, or the wait); the primary's own error, which can name an internal address, goes only to the job log.
- Rule 15 says whoever opens a PR sets the matching risk label, an agent whenever it would use the cross-model review for its own commit, and that a label added later needs a reply to re-route. `docs/adopting.md` adds the variables, says an owner whose code may not go to the subscription leaves them unset, and that every repo gets the six labels.

The cluster half (the keyless proxy to the agents gateway, its network policies and a consumer key that cannot reach API credit) is bryantserver/k8s#2954.

Tests (`tests/test_ai_review_route.py`, `tests/test_manifest.py`): a stalled primary stream is interrupted by the real first-token alarm and the job alarm is restored; the job deadline still wins over a longer wait; each pre-token failure moves the review, and each post-token one does not; a restate after the primary started stays there; a stream cut off without its end, or `[DONE]` at the output cap, is rejected; a 300,005-character prompt reaches the gateway in three parts that rejoin to it; 503 waits and their bound; the six kinds and their labels; and the manifest rejects a half pair, a non-URL and a model name with a newline or space. The new code is fully covered; `ai-review.py`'s remaining misses are lines main already missed.

Technical call: a private issue in another owner's repo, when the job's `ISSUE_READ_TOKEN` can read it, goes into the prompt on either route, as it already does on the primary. Filtering it per route would need each owner's opt-in, which a job cannot read; an owner keeps another owner's private issues out of its reviews by not granting its token that read.

Overlap: #167 also streams the model call. It must rebase onto this one's streaming call.


## forgejo-actions, 2026-11-28T19:58:21-08:00

<!-- ai-review -->
**AI review** of `341603cd98`: The strong-route implementation is well-structured: streaming primary with first-token detection, risk-label routing, gateway 503 handling, and manifest validation are all correct and thoroughly tested. No blocking issues found; the one prior suggestion about Retry-After diagnostics remains valid but non-blocking.

### Open

- **F1** (suggestion, `.forgejo/scripts/ai-review.py:470`) Non-numeric Retry-After silently becomes a 30 s sleep: When the gateway returns a 503 with a non-numeric Retry-After (e.g. an HTTP-date per RFC 9110), `retry.isdigit()` is False and the code falls through to `delay = STRONG_RETRY_MAX` (30 s) without any indication that the server's actual wait was ignored. The behaviour is safe (bounded, deadline-checked), but the job log shows only `retrying in 30s` with no hint that the gateway asked for something different, which makes a misbehaving gateway harder to diagnose. Consider including the raw value in the existing print, e.g. `print(f"strong route busy (HTTP 503); Retry-After {retry!r}, waiting {delay}s")`.


Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W3siaWQiOiAiRjEiLCAiZmlsZSI6ICIuZm9yZ2Vqby9zY3JpcHRzL2FpLXJldmlldy5weSIsICJsaW5lIjogNDcwLCAic2V2ZXJpdHkiOiAic3VnZ2VzdGlvbiIsICJzdGF0dXMiOiAib3BlbiIsICJ0aXRsZSI6ICJOb24tbnVtZXJpYyBSZXRyeS1BZnRlciBzaWxlbnRseSBiZWNvbWVzIGEgMzAgcyBzbGVlcCIsICJkZXRhaWwiOiAiV2hlbiB0aGUgZ2F0ZXdheSByZXR1cm5zIGEgNTAzIHdpdGggYSBub24tbnVtZXJpYyBSZXRyeS1BZnRlciAoZS5nLiBhbiBIVFRQLWRhdGUgcGVyIFJGQyA5MTEwKSwgYHJldHJ5LmlzZGlnaXQoKWAgaXMgRmFsc2UgYW5kIHRoZSBjb2RlIGZhbGxzIHRocm91Z2ggdG8gYGRlbGF5ID0gU1RST05HX1JFVFJZX01BWGAgKDMwIHMpIHdpdGhvdXQgYW55IGluZGljYXRpb24gdGhhdCB0aGUgc2VydmVyJ3MgYWN0dWFsIHdhaXQgd2FzIGlnbm9yZWQuIFRoZSBiZWhhdmlvdXIgaXMgc2FmZSAoYm91bmRlZCwgZGVhZGxpbmUtY2hlY2tlZCksIGJ1dCB0aGUgam9iIGxvZyBzaG93cyBvbmx5IGByZXRyeWluZyBpbiAzMHNgIHdpdGggbm8gaGludCB0aGF0IHRoZSBnYXRld2F5IGFza2VkIGZvciBzb21ldGhpbmcgZGlmZmVyZW50LCB3aGljaCBtYWtlcyBhIG1pc2JlaGF2aW5nIGdhdGV3YXkgaGFyZGVyIHRvIGRpYWdub3NlLiBDb25zaWRlciBpbmNsdWRpbmcgdGhlIHJhdyB2YWx1ZSBpbiB0aGUgZXhpc3RpbmcgcHJpbnQsIGUuZy4gYHByaW50KGZcInN0cm9uZyByb3V0ZSBidXN5IChIVFRQIDUwMyk7IFJldHJ5LUFmdGVyIHtyZXRyeSFyfSwgd2FpdGluZyB7ZGVsYXl9c1wiKWAuIiwgInJlc3BvbnNlIjogIiJ9XQ== -->

## cody, 2026-11-28T20:02:49-08:00

Session closing on Cody's call (~20:10 PT). Left open, not merged, and currently not mergeable (it needs an update onto main). Its builder was stopped mid-work.

Left to do:
1. Update onto main and rebase-check against #171 (owner Actions variables).
2. cx review (never qx).
3. Green CI, then merge via /forgejo-merge after bryantserver/k8s #2954 is live.
4. Set the owner Actions variables LLM_URL_STRONG and MODEL_STRONG on bryantserver, cody and SisyphusMD (not humblepixels).
5. Create the six `risk:*` labels from risk-kinds.json in existing repos.
6. Verify that a real PR review takes the strong route.
7. Comment on #167 that it must rebase onto this PR's streaming model call.

Then cody/agents #430 can copy the real risk-kinds.json and merge.

## cody, 2026-11-28T21:11:02-08:00

Status 21:12 PT: CI went green on 341603c, but main then took #167, the stall-based streaming rewrite of the model call, and this PR now conflicts in `.forgejo/scripts/ai-review.py` (header docs, `send`/`stream_primary` vs main's `read_reply`/`ModelStalled`, and the call site), plus CHANGELOG.

Next: rebase the strong route onto #167's streaming call. Reuse its `read_reply` and stall detection for the primary, and keep the first-token switch to the strong route, on top of #167's stall timer. Then tests, cx review, CI and merge, then the owner variables and risk labels as listed above. Worktree ~/repos/SisyphusMD/project-rules-169 (clean, at c8694ee+update 341603c on the remote).

## cody, 2026-11-28T21:47:40-08:00

Parked by Cody 2026-11-28; the plan for resuming is on #169.
