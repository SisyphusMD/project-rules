# #177 feat(ai-review): a strong route for risk-labelled PRs and a Studio that cannot start answering

- Kind: pull, state: closed, by cody, created 2026-11-28T19:27:22-08:00
- Labels: none; milestone: none
- refs/pull/177/head -> main, merged: True

Closes #169

Required AI reviews sat pending for 40+ minutes behind the saturated Mac Studio, which blocked the very fixes for that saturation, and the review had one model route. Now an owner can set a strong route, and the review takes it for high-risk PRs and whenever the Studio cannot start answering in time.

- `risk-kinds.json` (new, repo root) is the one list of the six high-risk kinds Cody decided on #169: security, auth, data-loss, migration, backup, destructive-infra, each with its `risk:` label and a one-line meaning. `ai-review.py` reads it beside `RULES.md` and fails closed when it cannot; rule 15 points at it and does not copy it.
- Strong route: the owner Actions variables `LLM_URL_STRONG` and `MODEL_STRONG` (both or neither), read and checked by `manifest.py` like #171's `LLM_URL` and mapped in by every read step. An owner without them is unchanged from main: the primary is asked as #167 asks it, and the comment and status do not change.
- With a strong route: a PR carrying a risk label is reviewed there from the start. Any other PR reads its streamed primary answer, and if no token arrives within `FIRST_TOKEN_SECONDS` (default 300, and never so late that 10 minutes are not left), or the primary fails before its first token (connection, HTTP error, an error event, a malformed or empty stream), the review moves to the strong route for good. Once the primary has sent a token it owns the review, its restate included, and a stream that ends without a finish reason or `[DONE]` is unreadable rather than a finished answer.
- The strong call fits the house gateway: the user message goes as text parts under 100,000 characters (the gateway's per-part limit), and a 503 (no free slot; it has no queue) is waited out by its `Retry-After`, capped at 30 s, while one more call still fits the deadline. Any other error fails closed.
- The comment ends with `Reviewed on the strong route, <model>: <why>.` (or the primary route), and every status from `Reviewing` on carries `[strong route]` or `[primary route]`. The why is fixed text (the risk labels, or the wait); the primary's own error, which can name an internal address, goes only to the job log.
- Rule 15 says whoever opens a PR sets the matching risk label, an agent whenever it would use the cross-model review for its own commit, that an author who cannot set labels names the risk in the description for a maintainer to label before merging, and that a label added later needs a reply to re-route. `docs/adopting.md` adds the variables, says an owner whose code may not go to the subscription leaves them unset, and that every repo gets the six labels.

The cluster half (the keyless proxy to the agents gateway, its network policies and a consumer key that cannot reach API credit) is bryantserver/k8s#2954.

Tests (`tests/test_ai_review_route.py`, `tests/test_ai_review_model.py`, `tests/test_manifest.py`): a stalled primary stream is interrupted by the real first-token alarm and the job alarm is restored; the job deadline still wins over a longer wait; each pre-token failure moves the review, and each post-token one does not; a restate after the primary started stays there; a stream cut off without its end, or `[DONE]` at the output cap, is rejected; a stream broken after answer text fails closed; a primary that ignores `stream` keeps the review; a strong-route stall's status; a `Retry-After: 0` still waits 5 s; a refusal whose body stalls still posts its status; a 300,005-character prompt reaches the gateway in three parts that rejoin to it; 503 waits and their bound; the six kinds and their labels; and the manifest rejects a half pair, a non-URL and a model name with a newline or space. The new code is fully covered; `ai-review.py`'s remaining misses are lines main already missed.

Technical call: a private issue in another owner's repo, when the job's `ISSUE_READ_TOKEN` can read it, goes into the prompt on either route, as it already does on the primary. Filtering it per route would need each owner's opt-in, which a job cannot read; an owner keeps another owner's private issues out of its reviews by not granting its token that read.

Merged with #167 (stall-based ending), one design for the timeouts:
- One stream reader for the primary on every owner (#167's `read_reply`, now with a first-token hook); the body sent is main's, so no `stream_options`.
- Before the first token, and only with a strong route: the primary has `FIRST_TOKEN_SECONDS` (300) to send text or reasoning. Keepalives keep the socket alive but do not count, so a deep queue still moves the review. A socket silence that comes first (if `FIRST_TOKEN_SECONDS` is set above `MODEL_STALL_SECONDS`) also moves it.
- After the first token, or with no strong route: #167 holds. Every read gets `MODEL_STALL_SECONDS` (900), a stall fails as `Review stalled`, and the 150-minute deadline bounds the call. The strong call is unstreamed under the same socket timeout, and a stall there gets a status that does not blame the Studio.
- A stream counts as finished on a `finish_reason` or the server's `[DONE]`. That is looser than #167, which wanted a `finish_reason` only; the token-cap check still applies when neither says why it stopped.
- New in the merge, from the cx review: a stream that breaks after verdict text (hang-up, bad or misshapen chunk, error event) fails closed as `StreamDropped` instead of being restated, because a restate could drop a finding the lost text held. A stream that breaks during reasoning only is still restated, as before. A finished stream with no text or reasoning is no first token, and the review moves. The comment's reason tells a primary that failed outright ("failed before it started answering") from one that timed out, and a timeout names the wait it actually had.



## forgejo-actions, 2026-11-28T19:58:21-08:00

<!-- ai-review -->
**AI review** of `057580c366`: The PR adds a well-designed strong-route fallback for AI review with risk-label routing, first-token detection, and gateway retry handling. The signal/alarm logic, stream parsing, route switching, and fail-closed error handling are all correct, and the test suite is thorough and covers the new branches. No blocking issues found.

### Resolved

- **F1** (suggestion, `.forgejo/scripts/ai-review.py:497`) Non-numeric Retry-After silently becomes a 30 s sleep: When the gateway returns a 503 with a non-numeric Retry-After (e.g. an HTTP-date per RFC 9110), `retry.isdigit()` is False and the code falls through to `delay = STRONG_RETRY_MAX` (30 s) without any indication that the server's actual wait was ignored. The behaviour is safe (bounded, deadline-checked), but the job log shows only `retrying in 30s` with no hint that the gateway asked for something different, which makes a misbehaving gateway harder to diagnose. Consider including the raw value in the existing print, e.g. `print(f"strong route busy (HTTP 503); Retry-After {retry!r}, waiting {delay}s")`.
  - Reviewer: Resolved: the print now includes the raw value (`Retry-After {retry!r}`), and the test `test_a_busy_gateway_is_waited_out_within_the_deadline` asserts the non-numeric case appears in the log (`Retry-After 'soon'; retrying in 30s`).


Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W3siaWQiOiAiRjEiLCAiZmlsZSI6ICIuZm9yZ2Vqby9zY3JpcHRzL2FpLXJldmlldy5weSIsICJsaW5lIjogNDk3LCAic2V2ZXJpdHkiOiAic3VnZ2VzdGlvbiIsICJzdGF0dXMiOiAicmVzb2x2ZWQiLCAidGl0bGUiOiAiTm9uLW51bWVyaWMgUmV0cnktQWZ0ZXIgc2lsZW50bHkgYmVjb21lcyBhIDMwIHMgc2xlZXAiLCAiZGV0YWlsIjogIldoZW4gdGhlIGdhdGV3YXkgcmV0dXJucyBhIDUwMyB3aXRoIGEgbm9uLW51bWVyaWMgUmV0cnktQWZ0ZXIgKGUuZy4gYW4gSFRUUC1kYXRlIHBlciBSRkMgOTExMCksIGByZXRyeS5pc2RpZ2l0KClgIGlzIEZhbHNlIGFuZCB0aGUgY29kZSBmYWxscyB0aHJvdWdoIHRvIGBkZWxheSA9IFNUUk9OR19SRVRSWV9NQVhgICgzMCBzKSB3aXRob3V0IGFueSBpbmRpY2F0aW9uIHRoYXQgdGhlIHNlcnZlcidzIGFjdHVhbCB3YWl0IHdhcyBpZ25vcmVkLiBUaGUgYmVoYXZpb3VyIGlzIHNhZmUgKGJvdW5kZWQsIGRlYWRsaW5lLWNoZWNrZWQpLCBidXQgdGhlIGpvYiBsb2cgc2hvd3Mgb25seSBgcmV0cnlpbmcgaW4gMzBzYCB3aXRoIG5vIGhpbnQgdGhhdCB0aGUgZ2F0ZXdheSBhc2tlZCBmb3Igc29tZXRoaW5nIGRpZmZlcmVudCwgd2hpY2ggbWFrZXMgYSBtaXNiZWhhdmluZyBnYXRld2F5IGhhcmRlciB0byBkaWFnbm9zZS4gQ29uc2lkZXIgaW5jbHVkaW5nIHRoZSByYXcgdmFsdWUgaW4gdGhlIGV4aXN0aW5nIHByaW50LCBlLmcuIGBwcmludChmXCJzdHJvbmcgcm91dGUgYnVzeSAoSFRUUCA1MDMpOyBSZXRyeS1BZnRlciB7cmV0cnkhcn0sIHdhaXRpbmcge2RlbGF5fXNcIilgLiIsICJyZXNwb25zZSI6ICJSZXNvbHZlZDogdGhlIHByaW50IG5vdyBpbmNsdWRlcyB0aGUgcmF3IHZhbHVlIChgUmV0cnktQWZ0ZXIge3JldHJ5IXJ9YCksIGFuZCB0aGUgdGVzdCBgdGVzdF9hX2J1c3lfZ2F0ZXdheV9pc193YWl0ZWRfb3V0X3dpdGhpbl90aGVfZGVhZGxpbmVgIGFzc2VydHMgdGhlIG5vbi1udW1lcmljIGNhc2UgYXBwZWFycyBpbiB0aGUgbG9nIChgUmV0cnktQWZ0ZXIgJ3Nvb24nOyByZXRyeWluZyBpbiAzMHNgKS4ifV0= -->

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

## cody, 2026-11-29T16:48:43-08:00

Merged main (#167) in at 057580c; the PR body now has the combined timeout design.

F1 (Retry-After diagnostics): fixed. The busy line now prints the raw header, e.g. `strong route busy (HTTP 503, Retry-After 'soon'); retrying in 30s`, and a test holds it. A `Retry-After: 0` now waits at least 5 s.

From the cross-model review of the merge, two points I did not change:
- Private linked issues from another owner on the strong route: this is the PR's recorded technical call. The job can't read another owner's opt-in; an owner keeps its private issues out of other owners' reviews by not granting the `ISSUE_READ_TOKEN` that read.
- SSE events with several `data:` lines: the reader parses one `data:` line per event, as #167 does on main today. Every server the house uses (oMLX, the agents gateway, OpenAI-compatible servers in general) sends one line per event. A multi-line event fails closed (unreadable, or `StreamDropped` after answer text), so nothing passes unreviewed.
