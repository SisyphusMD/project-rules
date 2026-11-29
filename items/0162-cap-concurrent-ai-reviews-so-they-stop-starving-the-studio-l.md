# #162 Cap concurrent AI reviews so they stop starving the Studio LLM

- Kind: issue, state: closed, by cody, created 2026-11-28T16:27:27-08:00
- Labels: none; milestone: none

Every house repo's AI review job runs on the light pool (capacity 4 per pod, many pods), so reviews fill all 8 slots of the Studio LLM (oMLX) and house voice (HA Assist, Casa) waits or fails. Plan approved by Cody: a dedicated `review` runner pool with capacity 2, and the review job reads `vars.REVIEW_RUNNER` first. The reviewer retries only connection failures, so the cap is at the runner, not the nginx proxy.

This issue covers the review.yml side; the pool is in bryantserver/k8s. Merge order: k8s pool, set REVIEW_RUNNER=review, then this.

## cody, 2026-11-28T17:18:49-08:00

Closed: Cody declined capping CI AI reviews at 2 (2026-11-28).
