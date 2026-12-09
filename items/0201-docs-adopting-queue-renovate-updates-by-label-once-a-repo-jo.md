# #201 docs(adopting): queue Renovate updates by label once a repo joins the merge queue

- Kind: pull, state: closed, by cody, created 2026-12-07T07:25:21-08:00
- Labels: none; milestone: none
- refs/pull/201/head -> main, merged: True

Closes #200

Once a repo joins the merge queue, Renovate can no longer merge its own updates. adopting.md now says what replaces that. In step 3, Renovate's `automerge` gives way to an `addLabels: ["merge-queue"]` rule, scoped to the same update types and exclusions so a held dependency is never queued. In step 2, the queue's maintainer adds the Renovate account to the trusted labellers. Rule 18 and the merge-queue intro now say that a trusted Renovate account can add the label too.

Step 3 also notes that a labelled Renovate update can overtake a waiting release PR, linking to releasing.md, so prepare a release only when no labelled update is open.

No tests: documentation and rule prose only. Locally, test_rules_links, test_ai_review_context and test_ai_review_route pass; test_no_instance_hosts needs pytest, which this machine lacks, so CI runs it.


## forgejo-actions, 2026-12-07T07:26:19-08:00

<!-- ai-review -->
**AI review** of `b5d7f5416e`: Clean, focused documentation change that explains how Renovate updates merge via the merge queue label, closing #200. The diff is minimal, links are valid, and the content is consistent across RULES.md, adopting.md, and the changelog.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
