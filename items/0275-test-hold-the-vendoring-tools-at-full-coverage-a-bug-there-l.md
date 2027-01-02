# #275 test: hold the vendoring tools at full coverage (a bug there lets a copy drift unnoticed, #273)

- Kind: pull, state: closed, by cody, created 2027-01-01T14:23:50-08:00
- Labels: merge-queue; milestone: none
- refs/pull/275/head -> main, merged: True

Closes #273

`tools/vendor.py` copies the shared files into each repo, and `tools/check.py` runs the check that the copies still match. `CONTRIBUTING.md` asks for full test coverage of both, but only the gate scripts were measured.

- `vendor.py` was at 84%. Most of what was missing already had a test, but on a copy of the tool in a small made-up standard, which the measurement doesn't see. The new tests run the real file.
- `check.py` was at 0%, because only a CI step ran it. A test now vendors into an empty folder, checks it, edits a copy and expects the check to fail.
- The `Tests` workflow's 100% rule now covers both. The two other tools in that folder are run by hand to compare repos and are left out by name.

No change to the tools themselves. Checked: the whole suite passes at 100%, branches included.


## forgejo-actions, 2027-01-01T14:25:26-08:00

<!-- ai-review -->
**AI review** of `1f450f70ef`: Clean, well-scoped test PR that brings tools/vendor.py and tools/check.py to 100% branch coverage as required by CONTRIBUTING.md and issue #273. The new tests exercise real edge cases (symlink escape, folder/file conflicts, git-tag detection, race during prune) and an end-to-end vendor→check round-trip. Configuration and documentation changes are minimal and accurate.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-input c0b2d5370df695ccc94e825b0d8fb63ad60556233293fabf6ee8156491eb6d26 -->
<!-- ai-review-state W10= -->
