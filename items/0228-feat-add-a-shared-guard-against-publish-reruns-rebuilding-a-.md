# #228 feat: add a shared guard against publish reruns rebuilding a release (a rerun is still a tag push and gave one version two digests)

- Kind: pull, state: closed, by cody, created 2026-12-21T15:36:47-08:00
- Labels: merge-queue; milestone: none
- refs/pull/228/head -> main, merged: True

Closes #227

A publish job runs `published-release.py` before it builds. If the version is already published, the job gets that digest and skips the build, so a rerun can no longer push a second image over a numbered release.

An empty digest means "build and push", so the helper only prints one when absence is certain. It exits with an error when:
- the package inventory is unreadable, repeats itself or never ends
- the inventory and the registry disagree
- a 404 does not carry the registry's own unknown-manifest error
- a newer release exists, or a rolling tag shows that this version or a newer one was once published

Requests never follow redirects, so the token stays with the registry it was meant for. A malformed token is refused without being printed.

**Tests:** 22 unit tests pass. Run read-only against 13 live image packages, it recognises each current release, allows the next patch and minor, and refuses versions that retention removed.

**Not in this PR:** no consumer uses it yet. They opt in through `STANDARD_FILES`, starting with one pilot repo.


## forgejo-actions, 2026-12-21T15:43:05-08:00

<!-- ai-review -->
**AI review** of `c2ea343776`: Well-structured helper with solid security practices (no-redirect opener, token validation, size limits) and thorough tests covering the main decision paths. One untested guard branch remains from the earlier review.

### Open

- **F1** (suggestion, `shared/packaging/published-release.py:82`) Untested MAX_BYTES branch in get(): The `if len(body) > MAX_BYTES: raise RuntimeError(...)` branch in `get()` still has no test. A small test that makes `OPENER.open` return a response whose `read` yields `MAX_BYTES + 1` bytes would cover it and keep the branch-coverage margin comfortable.


Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W3siaWQiOiAiRjEiLCAiZmlsZSI6ICJzaGFyZWQvcGFja2FnaW5nL3B1Ymxpc2hlZC1yZWxlYXNlLnB5IiwgImxpbmUiOiA4MiwgInNldmVyaXR5IjogInN1Z2dlc3Rpb24iLCAic3RhdHVzIjogIm9wZW4iLCAidGl0bGUiOiAiVW50ZXN0ZWQgTUFYX0JZVEVTIGJyYW5jaCBpbiBnZXQoKSIsICJkZXRhaWwiOiAiVGhlIGBpZiBsZW4oYm9keSkgPiBNQVhfQllURVM6IHJhaXNlIFJ1bnRpbWVFcnJvciguLi4pYCBicmFuY2ggaW4gYGdldCgpYCBzdGlsbCBoYXMgbm8gdGVzdC4gQSBzbWFsbCB0ZXN0IHRoYXQgbWFrZXMgYE9QRU5FUi5vcGVuYCByZXR1cm4gYSByZXNwb25zZSB3aG9zZSBgcmVhZGAgeWllbGRzIGBNQVhfQllURVMgKyAxYCBieXRlcyB3b3VsZCBjb3ZlciBpdCBhbmQga2VlcCB0aGUgYnJhbmNoLWNvdmVyYWdlIG1hcmdpbiBjb21mb3J0YWJsZS4iLCAicmVzcG9uc2UiOiAiIn1d -->
