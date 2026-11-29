# #179 AI review: a stall in the schema retry body reads as a plain timeout, and the Forgejo-timeout test mocks too high

- Kind: issue, state: open, by cody, created 2026-11-28T19:38:26-08:00
- Labels: type:bug; milestone: none

From a cx review of PR #167 (2026-11-28): (1) if the schema-constrained retry returns HTTP 400/422 headers but stalls sending its body, restate() reads it outside the ModelStalled boundary, so the status says "Review could not run: TimeoutError" instead of the stall message (still fails closed); (2) test_a_forgejo_timeout_is_not_called_a_model_stall raises from a mocked ask_model, so it does not exercise the Forgejo diff fetch path; inject the timeout there and assert the model was never called. Technical call: #167 merges first; both are narrow. Relates to #166.
