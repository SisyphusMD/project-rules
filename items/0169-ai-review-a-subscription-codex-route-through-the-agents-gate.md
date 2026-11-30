# #169 AI review: a subscription Codex route through the agents gateway for high-risk PRs and a saturated Studio

- Kind: issue, state: closed, by cody, created 2026-11-28T18:49:48-08:00
- Labels: status:blocked; milestone: none

Cody (2026-11-28): "project rules should have a route to cx, like I think it does for like high risk reviews" ... "do it now, using cx not qx".

Today `ai-review.py` has one model route: `LLM_URL` from the owner's manifest. For bryantserver that is the forgejo-runner studio-llm-proxy to the Mac Studio. The Studio has been saturated all day (bryantserver/macos #211, #214), so required AI reviews sit pending for 40+ minutes, which blocks the very fixes for that saturation. There is no Codex route, and the only escape is an exemption that skips review entirely.

Wanted: a second, subscription-backed route through the house agents gateway (bryantserver/k8s apps/agents/gateway, an OpenAI-compatible endpoint on the subscription, Codex/Sol or Claude; no API billing).
- The manifest gets an optional second endpoint and model, e.g. `LLM_URL_STRONG` and `MODEL_STRONG`.
- The review uses it when the PR carries a high-risk label (security, auth, data loss, migration, backup, destructive infra, matching the house cx rule), and when the primary endpoint cannot start answering in time (Studio queue too deep), so a required review still finishes inside the job.
- The comment says which route reviewed.
- bryantserver/k8s: whatever lets the runner pool reach the gateway (network policy and a scoped credential).


## cody, 2026-11-28T18:52:37-08:00

Decision: the strong route covers exactly these six risk kinds: security, auth, data-loss, migration, backup, destructive-infra, matching the house cx rule word for word, with one label per kind (risk:security, risk:auth, risk:data-loss, risk:migration, risk:backup, risk:destructive-infra) in every repo that uses project-rules; an agent opening a PR sets the matching label whenever it would have used cx for its own commit review; the saturated-Studio fallback still applies to every PR. Why: high-risk diffs get the stronger subscription reviewer the house cx rule already asks for, and a saturated Studio must not block any required review.

Decided by: Cody, 2026-11-28.

## cody, 2026-11-28T18:52:38-08:00

In progress: a Claude agent has this (project-rules script, workflow and docs; bryantserver/k8s proxy and network policies; bryantserver/.project-rules manifest).

## cody, 2026-11-28T20:02:50-08:00

Status at session close: PR #177 (project-rules) and bryantserver/k8s #2954 (gateway proxy) are both open and unmerged. The remaining steps are on #177. Decisions so far: the six risk kinds match the house cx rule word for word, with `risk-kinds.json` at the repo root as the single source; the route is opt-in for bryantserver, cody and SisyphusMD; humblepixels is off.

## cody, 2026-11-28T21:47:40-08:00

Parked 2026-11-28 22:00 PT. Cody, asked whether to rework this tonight or park it: "Sure park it".

Why: PR #177 went green, then main took #167 (the stall-based streaming model call), and the strong route now conflicts with it in `.forgejo/scripts/ai-review.py` (header docs, `send`/`stream_primary` vs `read_reply`/`ModelStalled`, and the call site) and in CHANGELOG.

Plan when resumed:
1. In ~/repos/SisyphusMD/project-rules-169 (clean, branch feat/169-strong-review-route), merge main and rebuild the primary path on #167's `read_reply` plus stall detection. Keep the first-token switch to the strong route and the risk-label routing from risk-kinds.json.
2. Run tests, a cx review (not qx), CI, then merge via /forgejo-merge.
3. Set owner Actions variables on bryantserver, cody and SisyphusMD (Humble Pixels stays off): LLM_URL_STRONG=http://review-gateway.forgejo-runner.svc.cluster.local:8080/v1/chat/completions, MODEL_STRONG=claude-opus-5-5. The proxy is live and verified via k8s #2954.
4. Create the risk:* labels in existing repos, tell #167's follow-ups that they need rebasing, and verify one strong-route review end to end.
5. Then finish cody/agents #430 (the shared risk-kinds drift check), which waits on this.

Trigger: any session picking up AI-review work, or Cody asking for it.

## cody, 2026-11-29T16:59:12-08:00

Status 2026-11-29: the strong review route PR (#177) now has main merged in, including #167's stall-based ending. Head 057580c. CI is green, and the AI review has no blocking or open findings. The planner merges it with /forgejo-merge.

Resolved design: one stream reader for the primary. Before the first token, and only when an owner sets a strong route, the primary has `FIRST_TOKEN_SECONDS` (300) to start; keepalives don't count. After that, or with no strong route, #167's 15-minute stall limit and 150-minute deadline apply. Also new: a stream that breaks after verdict text fails closed instead of being restated, a `Retry-After: 0` waits at least 5 s, and the rule says an author who can't set labels names the risk for a maintainer to label.

Still open after merge (plan steps 3 to 5 above): set `LLM_URL_STRONG`/`MODEL_STRONG` on bryantserver, cody and SisyphusMD (not Humble Pixels), create the six `risk:*` labels in existing repos, verify one strong-route review end to end, then cody/agents#457 can vendor the real risk-kinds.json.
