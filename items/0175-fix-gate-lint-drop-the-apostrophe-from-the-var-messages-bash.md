# #175 fix(gate-lint): drop the apostrophe from the ${VAR:?} messages (bash reads it as an unterminated quote and Lint and Secrets never ran, #174)

- Kind: pull, state: closed, by cody, created 2026-11-28T19:18:40-08:00
- Labels: none; milestone: none
- refs/pull/175/head -> main, merged: True

Closes #174

Since #171 merged, the Install linters and gitleaks steps fail on every pull request: `"${PACKAGE_INDEX:?from the owner's Actions variable}"` holds an apostrophe that bash reads as an unterminated quote. The messages now say "the owner Actions variable".

The manifest test follows the new wording, and a new test runs `bash -n` over every `run:` step of every workflow so a parse error like this fails the Tests workflow instead of every PR.


## forgejo-actions, 2026-11-28T19:25:29-08:00

<!-- ai-review -->
**AI review** of `93899bc880`: The fix correctly removes the apostrophe from two ${VAR:?message} strings that caused bash parse failures, updates the corresponding test assertions, and adds a solid regression test that runs `bash -n` over every workflow `run:` step to catch this bug class in the future. The diff is minimal and directly serves issue #174.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
