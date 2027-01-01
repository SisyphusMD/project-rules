# #266 fix(release): keep the release token off every command line in push-tag.sh (any process on the runner could read it, #195)

- Kind: pull, state: closed, by cody, created 2026-12-31T02:55:14-08:00
- Labels: merge-queue; milestone: none
- refs/pull/266/head -> main, merged: True

Refs #195.

`push-tag.sh` put the release token on the command lines of git and curl, where any process on the machine can read it. The first of two steps:

- git gets the token through its `GIT_CONFIG_*` environment settings and curl reads it from a file descriptor. The GitHub read token of the mirror check goes the same way.
- `-` in place of the token reads it from `TOKEN` in the environment, which keeps it off the script's own command line too.
- A token passed as the argument still works, so the repos that call it that way are not affected.

The second step comes after the next project-rules release: each calling repo takes the new copy and passes `-`. The issue stays open until then.

The tests run the script with a git and a curl that note their arguments, in both modes and with both ways of passing the token, against a local repository. They catch all 12 deliberate breaks I tried. A push to the real Forgejo was not tried.


## forgejo-actions, 2026-12-31T02:56:02-08:00

<!-- ai-review -->
**AI review** of `4fcb6d6468`: Clean, focused fix that moves the release token off command lines using GIT_CONFIG_* env vars for git and curl's -H @fd syntax, with thorough parametrized tests covering both push modes and both token-passing styles. No issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
