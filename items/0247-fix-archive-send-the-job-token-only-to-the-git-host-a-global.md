# #247 fix(archive): send the job token only to the git host (a global setting sent it to every host, #56)

- Kind: pull, state: closed, by cody, created 2026-12-30T04:52:50-08:00
- Labels: merge-queue; milestone: none
- refs/pull/247/head -> main, merged: True

Closes #56

The nightly issue archive wrote its job token into a global git setting. Git then sends it to every host it contacts, for as long as that home folder exists.

- The token now goes only to this git host, and only on the three commands that contact it (`ls-remote`, `clone`, `push`). It is passed through the environment, as in the other jobs.
- Those commands no longer follow redirects. Git keeps the header when it follows one, so a redirect could take the token to another host.
- The committer name and address are set on the commit itself.

New tests run the real step against real git servers: the branch is made and then extended on a server that demands the token, a redirect never reaches the other host, and no git setting is left behind.


## forgejo-actions, 2026-12-30T04:55:09-08:00

<!-- ai-review -->
**AI review** of `ce69d1d110`: Clean security fix: the job token is scoped to the Forgejo host via --config-env on only the three remote commands, redirects are disabled, and committer identity is set per-commit. Tests exercise the real step against real git servers and cover token scoping, redirect refusal, and absence of global config. No issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
