# #210 ci: run tests on gitea-mq merge branches and queue Renovate updates

- Kind: pull, state: closed, by cody, created 2026-12-07T20:34:34-08:00
- Labels: none; milestone: none
- refs/pull/210/head -> main, merged: True

Closes #209

Step 1 of the merge queue (docs/adopting.md): the standard's own `Tests` workflow also runs on push to `gitea-mq/**`, so its four required jobs report `(push)` on the queue's merge branch. Their `if:` already passes for a push and nothing publishes (release steps key on tags). Renovate's `automerge` becomes `addLabels: ["merge-queue"]` on the same update types, excluding the held shellcheck and gitleaks pins. CONTRIBUTING and CHANGELOG updated.


## forgejo-actions, 2026-12-07T20:36:15-08:00

<!-- ai-review -->
**AI review** of `e8d95c792a`: The PR correctly adds `gitea-mq/**` to the Tests workflow push triggers and replaces Renovate's `automerge` with `excludeDepNames` + `addLabels: ["merge-queue"]`, which is valid Renovate syntax. The earlier finding about `!` negation in `matchDepNames` is resolved by the switch to `excludeDepNames`. No new issues found.

### Resolved

- **F1** (blocking, `.renovaterc.json:19`) `!` negation is not valid in `matchDepNames`; rule is a no-op: The code now uses `excludeDepNames: ["koalaman/shellcheck", "gitleaks/gitleaks"]`, which is the correct Renovate field for excluding specific dependency names from a package rule. The rule will match all patch/minor/digest updates except those two pins and apply `addLabels: ["merge-queue"]`.
  - Reviewer: Resolved — the diff uses `excludeDepNames` as suggested.


Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W3siaWQiOiAiRjEiLCAiZmlsZSI6ICIucmVub3ZhdGVyYy5qc29uIiwgImxpbmUiOiAxOSwgInNldmVyaXR5IjogImJsb2NraW5nIiwgInN0YXR1cyI6ICJyZXNvbHZlZCIsICJ0aXRsZSI6ICJgIWAgbmVnYXRpb24gaXMgbm90IHZhbGlkIGluIGBtYXRjaERlcE5hbWVzYDsgcnVsZSBpcyBhIG5vLW9wIiwgImRldGFpbCI6ICJUaGUgY29kZSBub3cgdXNlcyBgZXhjbHVkZURlcE5hbWVzOiBbXCJrb2FsYW1hbi9zaGVsbGNoZWNrXCIsIFwiZ2l0bGVha3MvZ2l0bGVha3NcIl1gLCB3aGljaCBpcyB0aGUgY29ycmVjdCBSZW5vdmF0ZSBmaWVsZCBmb3IgZXhjbHVkaW5nIHNwZWNpZmljIGRlcGVuZGVuY3kgbmFtZXMgZnJvbSBhIHBhY2thZ2UgcnVsZS4gVGhlIHJ1bGUgd2lsbCBtYXRjaCBhbGwgcGF0Y2gvbWlub3IvZGlnZXN0IHVwZGF0ZXMgZXhjZXB0IHRob3NlIHR3byBwaW5zIGFuZCBhcHBseSBgYWRkTGFiZWxzOiBbXCJtZXJnZS1xdWV1ZVwiXWAuIiwgInJlc3BvbnNlIjogIlJlc29sdmVkIFx1MjAxNCB0aGUgZGlmZiB1c2VzIGBleGNsdWRlRGVwTmFtZXNgIGFzIHN1Z2dlc3RlZC4ifV0= -->
