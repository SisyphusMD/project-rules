# #211 adopting.md: the merge-queue label goes only on in-repo heads

- Kind: issue, state: closed, by cody, created 2026-12-07T20:53:40-08:00
- Labels: status:in-progress, type:chore; milestone: none

Found while adding the merge-branch trigger here (#209, PR #210): on `gitea-mq/<n>` the repo's own tests run as a `push`, so the fork and AGit guard on `pull_request` jobs does not apply there. A fork-head PR that gets the `merge-queue` label runs its code on the runner as an in-repo push.

Only the accounts in the queue's `GITEA_MQ_MERGE_LABEL_TRUSTED` can queue a PR, so this needs a trusted person to label a fork PR. `docs/adopting.md` ("The merge queue") should still say it in one line: the label goes only on PRs whose head is in the repo; a fork PR is first pushed to an in-repo branch by a maintainer.

## cody, 2026-12-30T14:00:45-08:00

December 30, 2:00 PM PT. Done in PR 259. `docs/adopting.md` now says that the `merge-queue` label goes only on a pull request whose head is a real branch in the repo, and what a maintainer does with one from outside. It names AGit pull requests as well as forks, because on this host those are the ones outsiders send, and they name this repo as their head.

The queue itself was not checked for whether it refuses such a pull request; the text describes what trusted people do.

Written by an assistant session on Cody's behalf.
