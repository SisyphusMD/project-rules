# #237 feat(review): check that a blocking finding quotes code that is really there

- Kind: pull, state: closed, by cody, created 2026-12-24T02:09:50-08:00
- Labels: merge-queue; milestone: none
- refs/pull/237/head -> main, merged: True

Closes #236

The review sometimes blocked a correct change because it misremembered the code: it objected to `[1]` where the line said `[0]`. Nothing checked that the code it complained about was there.

Every new blocking finding now carries a `quote`, copied from the file it cites. The script looks for it, ignoring whitespace. If the quote is in no version of the file, the model is asked once more and shown the real lines. If it still does not match, the finding becomes a suggestion with a note.

Any doubt keeps the finding blocking: an unreadable, blank or binary file, an unknown merge base, a quote that occurs in several places or is very short. Earlier blockers are not checked again, and a retry about one quote cannot weaken another finding.

The extra question shares the existing single retry, so a review makes no more requests than before.

**Trade-off:** a wrong objection that quotes real code still blocks and needs a reply, as today.


## forgejo-actions, 2026-12-24T02:12:00-08:00

<!-- ai-review -->
**AI review** of `df1f7e011b`: Thorough implementation of quote verification for blocking AI review findings, with conservative fallbacks (unreadable files, ambiguous matches, unknown merge bases all keep the blocker). The 270-line test suite covers every scenario from the linked issue plus edge cases (renames, binary files, whitespace drift, retry isolation, state transitions). No correctness, security, or rule-compliance issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
