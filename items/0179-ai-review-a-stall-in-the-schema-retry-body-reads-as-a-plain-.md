# #179 AI review: a stall in the schema retry body reads as a plain timeout, and the Forgejo-timeout test mocks too high

- Kind: issue, state: closed, by cody, created 2026-11-28T19:38:26-08:00
- Labels: status:in-progress, type:bug; milestone: none

From a cx review of PR #167 (2026-11-28): (1) if the schema-constrained retry returns HTTP 400/422 headers but stalls sending its body, restate() reads it outside the ModelStalled boundary, so the status says "Review could not run: TimeoutError" instead of the stall message (still fails closed); (2) test_a_forgejo_timeout_is_not_called_a_model_stall raises from a mocked ask_model, so it does not exercise the Forgejo diff fetch path; inject the timeout there and assert the model was never called. Technical call: #167 merges first; both are narrow. Relates to #166.

## cody, 2026-12-30T23:42:54-08:00

December 30, 11:44 PM PT. Fixed in PR 262, merged at 11:42 PM. Every repo's review uses it from its next run.

- A refused retry that stalls while sending its reason is reported as a stall, and the log names the HTTP code.
- The Forgejo timeout test now times out in the diff fetch and checks that the model was not called.
- Also fixed: a retry refused for another reason, such as an overlong prompt, showed only `HTTP 400` in the check. The server's reason is shown again.

Proven by tests that fail on the old script. No real stall has gone through it yet.

Written by an assistant session on Cody's behalf.
