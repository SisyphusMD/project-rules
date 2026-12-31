# #263 fix(ai-review): refuse an answer the model server ended early (a filtered verdict could lack findings and still pass, #106)

- Kind: pull, state: closed, by cody, created 2026-12-30T23:58:25-08:00
- Labels: merge-queue; milestone: none
- refs/pull/263/head -> main, merged: True

Closes #106.

An answer counts as a verdict only when the model server says it stopped normally, or gives no reason at all. One that ended for another reason, such as a content filter, may lack findings, so the check now fails with `AnswerEndedEarly` and the job log names the reason. There is no automatic second try: it would be told to restate an answer that was never complete.

All 35 recent review answers I read ended with `stop`, so ordinary reviews are not affected. The new test fails without the change.

The other points of the issue need no change now:

- The Studio serves 262,144 tokens of context, well above the 110,000 a large review could need.
- The leaking test settings and the untested cut-off status were fixed earlier.
- The 900-second limit now covers silence only, not the whole answer, so a higher output cap no longer runs into it. The token count in the comment and the one in the test are two different examples.


## forgejo-actions, 2026-12-30T23:59:30-08:00

<!-- ai-review -->
**AI review** of `54afaa79c6`: The change correctly addresses issue #106 point 4 by raising AnswerEndedEarly for any finish_reason that is neither None nor "stop" (after the existing "length" handling), with good test coverage for various reasons, empty-string normalization, message truncation, and the no-retry guarantee in main(). The diff is small, focused, and well-tested.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
