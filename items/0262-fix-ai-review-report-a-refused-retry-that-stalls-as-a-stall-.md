# #262 fix(ai-review): report a refused retry that stalls as a stall, and keep the server's reason (the check said only TimeoutError or HTTP 400, #179)

- Kind: pull, state: closed, by cody, created 2026-12-30T23:39:27-08:00
- Labels: merge-queue; milestone: none
- refs/pull/262/head -> main, merged: True

Closes #179.

- **Message:** when the model server refuses the answer format and then stalls while sending the reason, the check now says the review stalled. It used to say `Review could not run: TimeoutError`. It failed closed before and still does. The log names the HTTP code.
- **Reason kept:** when a retry was refused for another reason, such as an overlong prompt, the reason was read once and then missing from the check, which said only `HTTP 400`. Found in the commit review, in the same lines.
- **Test:** the Forgejo timeout test raised its error from the model call, so it never reached the code it is named after. The timeout now comes from fetching the diff, and the test checks that the model was not called.

The stall test and the kept-reason test fail without the change to the script.


## forgejo-actions, 2026-12-30T23:40:00-08:00

<!-- ai-review -->
**AI review** of `265ff68575`: The PR correctly fixes both issues from #179: a TimeoutError during the error-body read in restate() is now caught and reported as ModelStalled, and a non-schema 400/422 re-raise preserves the body via BytesIO so main() can include the server's reason in the status. The Forgejo-timeout test is properly re-pointed at the diff-fetch path with a model-not-called assertion, and new tests cover both the stall and the kept-reason paths. The diff is small, focused, and matches the linked issue.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
