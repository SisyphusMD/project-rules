# #252 feat(templates): add an optional Check line to issues (nothing said how to prove one is done, #184)

- Kind: pull, state: closed, by cody, created 2026-12-30T06:18:59-08:00
- Labels: merge-queue; milestone: none
- refs/pull/252/head -> main, merged: True

Closes #184

An issue had no standard place for a command that shows the work is done. The feature and bug templates now have an optional `Check:` line for one, and rule 5 says how to use it: read the command before running it, and report what it printed.

Nothing runs it automatically. There is no index template in this repo, so none is changed; an index issue can use the same line.

Repos keep their own copies of the templates. `Copies match` compares only the name and labels, so no copy falls behind (checked against four repos).


## forgejo-actions, 2026-12-30T06:19:34-08:00

<!-- ai-review -->
**AI review** of `2741812f60`: Small, focused PR that adds an optional `Check:` line to the bug and feature issue templates and documents its use in rule 5, matching the linked issue #184. The diff is minimal, the documentation is updated in the same PR, and no executable code is changed so no tests are needed.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
