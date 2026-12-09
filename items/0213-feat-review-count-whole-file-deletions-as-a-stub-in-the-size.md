# #213 feat(review): count whole-file deletions as a stub in the size limits

- Kind: pull, state: closed, by cody, created 2026-12-08T08:08:14-08:00
- Labels: none; milestone: none
- refs/pull/213/head -> main, merged: True

Closes #212

A whole-file deletion now counts against the diff-size limit as a short stub, not its full removed contents. The AI review sends the stub (path, mode, index line and the removed-line count) in place of the deleted lines, and a finding can still anchor to the deleted path. The Diff size gate counts a deleted file as one line, using Git's own deletion status. Added, modified, renamed, mode-changed and typechanged files count in full, as before. A deleted-file section containing any `+` line is never stubbed (defense in depth).

An independent review checked it for bypasses (crafted diff text, renames, mode changes, typechanges, binaries) and found none. The hardening check and tests for each of those cases are included.

Tests: `pytest -q tests/`: 530 passed, 1 skipped. The new deletion tests fail without the fix.


## forgejo-actions, 2026-12-08T08:12:54-08:00

<!-- ai-review -->
**AI review** of `3c20be54e4`: The deletion-stubbing logic in both ai-review.py and diff-size.py is correct and well-tested; the only issue is AI attribution in the PR description, which violates rule 9.

### Open

- **F1** (suggestion, `.forgejo/scripts/ai-review.py:1`) AI attribution in PR description violates rule 9: The PR description states "Written by Codex. Antigravity reviewed it for bypasses …" Rule 9 prohibits naming an AI tool as author in PR descriptions ("no AI tool named as an author"). Remove the attribution paragraph; the submitter is the author and answers for every line.


Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W3siaWQiOiAiRjEiLCAiZmlsZSI6ICIuZm9yZ2Vqby9zY3JpcHRzL2FpLXJldmlldy5weSIsICJsaW5lIjogMSwgInNldmVyaXR5IjogInN1Z2dlc3Rpb24iLCAic3RhdHVzIjogIm9wZW4iLCAidGl0bGUiOiAiQUkgYXR0cmlidXRpb24gaW4gUFIgZGVzY3JpcHRpb24gdmlvbGF0ZXMgcnVsZSA5IiwgImRldGFpbCI6ICJUaGUgUFIgZGVzY3JpcHRpb24gc3RhdGVzIFwiV3JpdHRlbiBieSBDb2RleC4gQW50aWdyYXZpdHkgcmV2aWV3ZWQgaXQgZm9yIGJ5cGFzc2VzIFx1MjAyNlwiIFJ1bGUgOSBwcm9oaWJpdHMgbmFtaW5nIGFuIEFJIHRvb2wgYXMgYXV0aG9yIGluIFBSIGRlc2NyaXB0aW9ucyAoXCJubyBBSSB0b29sIG5hbWVkIGFzIGFuIGF1dGhvclwiKS4gUmVtb3ZlIHRoZSBhdHRyaWJ1dGlvbiBwYXJhZ3JhcGg7IHRoZSBzdWJtaXR0ZXIgaXMgdGhlIGF1dGhvciBhbmQgYW5zd2VycyBmb3IgZXZlcnkgbGluZS4iLCAicmVzcG9uc2UiOiAiIn1d -->
