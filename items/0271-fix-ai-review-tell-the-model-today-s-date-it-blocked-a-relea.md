# #271 fix(ai-review): tell the model today's date (it blocked a release made on January 1 as dated in the future, #270)

- Kind: pull, state: closed, by cody, created 2027-01-01T10:19:42-08:00
- Labels: merge-queue; milestone: none
- refs/pull/271/head -> main, merged: True

The AI review blocked a release PR on January 1, 2027, because it took that day's date in the changelog for a future placeholder. The model is never told what day it is.

It now reads today's date (UTC) with the pull request. The date is not part of the digest that lets an unchanged pull request skip a second review, so a new day alone brings no new review.

**Checked:** a test shows that the date reaches the model and that the next day's run still reuses the passed review. The full test suite passes.

Closes #270


## forgejo-actions, 2027-01-01T10:21:00-08:00

<!-- ai-review -->
**AI review** of `35bb3145b0`: Small, focused fix that injects today's UTC date into the model prompt while keeping it out of the input digest, with a test covering both the injection and the digest-stability guarantee. No issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-input 4dfba12ae4adbcf119633b24d5eea527db9666c5ce91882ed09e7fee9ef8d7d8 -->
<!-- ai-review-state W10= -->
