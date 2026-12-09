# #200 docs(adopting): say how Renovate updates merge once a repo joins the queue

- Kind: issue, state: closed, by cody, created 2026-12-07T07:06:45-08:00
- Labels: type:chore; milestone: none

docs/adopting.md step 1 tells a joining repo to stop Renovate's own `automerge`, but says nothing about how Renovate updates then reach `main`. Left as is, every Renovate PR on a queued repo waits for someone to add the `merge-queue` label by hand.

The house answer (decided on cody/agents#769, proven on bryantserver/gitea-mq#24): Renovate adds the label itself through `addLabels` on the update types the repo used to automerge, and the queue trusts the Renovate account as a labeller.

Plan: in step 1, replace "no automerge" with that replacement, and add to step 2 that the queue's maintainer adds the Renovate account to the queue's trusted labellers. Keep it generic (no host or account names beyond what the doc already uses).
