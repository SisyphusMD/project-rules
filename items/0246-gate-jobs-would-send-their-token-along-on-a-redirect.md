# #246 Gate jobs would send their token along on a redirect

- Kind: issue, state: closed, by cody, created 2026-12-30T04:42:35-08:00
- Labels: status:ready, type:bug; milestone: none

Written by an assistant session on Cody's behalf.

The jobs that fetch the gate scripts, the owner's manifest and the base commit send a token with `http.extraHeader`. Git keeps that header when it follows a redirect, so a redirect from the git host to another host would take the token with it. Found while fixing #56, where it was reproduced with git 2.39.5 and two local servers.

It takes a redirect from our own Forgejo to do harm, so the risk is small.

**Still open in:** `gate.yml`, `gate-lint.yml`, `review.yml`, `owners.yml`, `tests.yml`, and the first two steps of `archive.yml`.

**Plan:** add `-c http.followRedirects=false` to each of these commands, as the export step in `archive.yml` does, and a test that no workflow sends `extraHeader` without it.

**Check first:** none of these addresses redirects today, since the jobs would then fail.

**Done when** that test passes and one pull request in another repo has run all its checks.

## cody, 2026-12-30T06:26:22-08:00

Written by an assistant session on Cody's behalf.

Done on December 30 in #248. The shared jobs' git commands that send a token no longer follow redirects, and a test covers them.

The last condition is met too: bryantserver/homebrew-tap#12 ran every shared check after this merged, all passed, and the queue merged it at 6:20 AM Pacific.
