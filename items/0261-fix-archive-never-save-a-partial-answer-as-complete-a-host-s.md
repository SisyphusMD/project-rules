# #261 fix(archive): never save a partial answer as complete (a host short of connections can answer 200 with parts missing, #235)

- Kind: pull, state: closed, by cody, created 2026-12-30T15:55:27-08:00
- Labels: merge-queue; milestone: none
- refs/pull/261/head -> main, merged: True

Closes #235.

When the git host is short of database connections it can answer 200 with parts missing. The nightly issue archive crashed on some of those answers, and would have taken an empty one for the end of a list and saved a shortened archive.

Each answer is now checked for the parts the archive needs. A partial one is asked for again, with the same waits as an error, and fails the run if it stays partial. That includes:

- null where a list belongs (a healthy Forgejo sends `[]`)
- a list that ends before the count Forgejo sends with it
- a pull request that comes back without its pull request details, which would be saved as an issue
- a missing name, title, text or creation date

The new tests run the whole export against a server that breaks one part of one answer at a time. With the old and the new script, exports of five real repos (1,219 issues and pull requests) are identical. None of them has a formal review, so reviews are covered by the tests only.

A part that may be empty in a healthy answer, such as an issue's milestone, still cannot be told from a missing one.


## forgejo-actions, 2026-12-30T16:07:48-08:00

<!-- ai-review -->
**AI review** of `7f4ef6c279`: The PR correctly adds structural validation to every API response in the issue archive, retries partial answers with the same backoff as transport errors, and fails the run rather than writing a shortened archive. Tests cover each failure mode from the issue plus a systematic export-level sweep. No problems found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
