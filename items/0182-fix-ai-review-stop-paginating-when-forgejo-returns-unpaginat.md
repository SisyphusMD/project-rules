# #182 fix(ai-review): stop paginating when Forgejo returns unpaginated comments

- Kind: pull, state: closed, by cody, created 2026-12-03T02:00:14-08:00
- Labels: none; milestone: none
- refs/pull/182/head -> main, merged: True

Closes #181

Forgejo's `GET /api/v1/repos/{owner}/{repo}/issues/{index}/comments` ignores `limit` and `page` and returns the full comment list on every page. Both `ai-review.py` and `issue-archive.py` previously looped until `len(batch) < 50`, which never terminated on any issue or PR with 50+ comments and OOM-killed `dind` (`3Gi`) on the light runner pool.

- `ai-review.py`: unified `_iter_pages(fetch_page, page_size=PAGE_SIZE)` with `MAX_PAGES = 100`, stopping on empty/repeated pages, all-seen IDs, or `len(batch) != page_size`.
- `issue-archive.py`: matching ID-deduplicated bounded pagination that walks past short filtered pages and stops on empty, repeated, all-seen, or over-page-size responses.
- `tests/test_ai_review_context.py`: regression tests for >50 unpaginated comments, exact-50 unpaginated comments (asserting IDs and order), and >100 genuinely paginated comments.
- `CHANGELOG.md`: entry under `## [Unreleased]`.

Verified with `pytest` (158 passed, 27 subtests passed) and `qx review`.


## forgejo-actions, 2026-12-03T02:02:08-08:00

<!-- ai-review -->
**AI review** of `2c80416db3`: The PR correctly fixes the infinite-loop/OOM bug in both ai-review.py and issue-archive.py by adding bounded, deduplicated pagination that detects unpaginated responses. The new tests/test_issue_archive.py resolves the earlier finding about missing tests for issue-archive.py. No new issues found.

### Resolved

- **F1** (blocking, `.forgejo/scripts/issue-archive.py:47`) No test for issue-archive.py's new bounded/deduplicated pagination: Rule 12 requires every fix to ship a test proven to fail without the fix, and rule 13 requires 100% branch coverage on safety-critical code in `.forgejo/scripts/`. The `pages()` rewrite in issue-archive.py introduces new behaviour (ID dedup, `batch == prev` stop, `len(batch) > PAGE` stop, 1000-page bound) that differs from ai-review.py's `_iter_pages` (which uses `!=` and 100 pages). None of the three new tests exercise issue-archive.py. Add at least: (a) an unpaginated >PAGE test asserting a single fetch and no duplicates, (b) a genuinely-paginated test with a short final page confirming the `>` stop condition walks past it correctly (this is the behavioural difference from ai-review.py and the reason `!=` was not used).
  - Reviewer: Resolved by the new `tests/test_issue_archive.py` which adds four tests covering: unpaginated >PAGE (single fetch, no duplicates), exact-PAGE unpaginated (repeat detection), short filtered middle pages (the `>` vs `!=` behavioural difference), and overlapping-page dedup. All branches of the new `pages()` logic are exercised.


Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W3siaWQiOiAiRjEiLCAiZmlsZSI6ICIuZm9yZ2Vqby9zY3JpcHRzL2lzc3VlLWFyY2hpdmUucHkiLCAibGluZSI6IDQ3LCAic2V2ZXJpdHkiOiAiYmxvY2tpbmciLCAic3RhdHVzIjogInJlc29sdmVkIiwgInRpdGxlIjogIk5vIHRlc3QgZm9yIGlzc3VlLWFyY2hpdmUucHkncyBuZXcgYm91bmRlZC9kZWR1cGxpY2F0ZWQgcGFnaW5hdGlvbiIsICJkZXRhaWwiOiAiUnVsZSAxMiByZXF1aXJlcyBldmVyeSBmaXggdG8gc2hpcCBhIHRlc3QgcHJvdmVuIHRvIGZhaWwgd2l0aG91dCB0aGUgZml4LCBhbmQgcnVsZSAxMyByZXF1aXJlcyAxMDAlIGJyYW5jaCBjb3ZlcmFnZSBvbiBzYWZldHktY3JpdGljYWwgY29kZSBpbiBgLmZvcmdlam8vc2NyaXB0cy9gLiBUaGUgYHBhZ2VzKClgIHJld3JpdGUgaW4gaXNzdWUtYXJjaGl2ZS5weSBpbnRyb2R1Y2VzIG5ldyBiZWhhdmlvdXIgKElEIGRlZHVwLCBgYmF0Y2ggPT0gcHJldmAgc3RvcCwgYGxlbihiYXRjaCkgPiBQQUdFYCBzdG9wLCAxMDAwLXBhZ2UgYm91bmQpIHRoYXQgZGlmZmVycyBmcm9tIGFpLXJldmlldy5weSdzIGBfaXRlcl9wYWdlc2AgKHdoaWNoIHVzZXMgYCE9YCBhbmQgMTAwIHBhZ2VzKS4gTm9uZSBvZiB0aGUgdGhyZWUgbmV3IHRlc3RzIGV4ZXJjaXNlIGlzc3VlLWFyY2hpdmUucHkuIEFkZCBhdCBsZWFzdDogKGEpIGFuIHVucGFnaW5hdGVkID5QQUdFIHRlc3QgYXNzZXJ0aW5nIGEgc2luZ2xlIGZldGNoIGFuZCBubyBkdXBsaWNhdGVzLCAoYikgYSBnZW51aW5lbHktcGFnaW5hdGVkIHRlc3Qgd2l0aCBhIHNob3J0IGZpbmFsIHBhZ2UgY29uZmlybWluZyB0aGUgYD5gIHN0b3AgY29uZGl0aW9uIHdhbGtzIHBhc3QgaXQgY29ycmVjdGx5ICh0aGlzIGlzIHRoZSBiZWhhdmlvdXJhbCBkaWZmZXJlbmNlIGZyb20gYWktcmV2aWV3LnB5IGFuZCB0aGUgcmVhc29uIGAhPWAgd2FzIG5vdCB1c2VkKS4iLCAicmVzcG9uc2UiOiAiUmVzb2x2ZWQgYnkgdGhlIG5ldyBgdGVzdHMvdGVzdF9pc3N1ZV9hcmNoaXZlLnB5YCB3aGljaCBhZGRzIGZvdXIgdGVzdHMgY292ZXJpbmc6IHVucGFnaW5hdGVkID5QQUdFIChzaW5nbGUgZmV0Y2gsIG5vIGR1cGxpY2F0ZXMpLCBleGFjdC1QQUdFIHVucGFnaW5hdGVkIChyZXBlYXQgZGV0ZWN0aW9uKSwgc2hvcnQgZmlsdGVyZWQgbWlkZGxlIHBhZ2VzICh0aGUgYD5gIHZzIGAhPWAgYmVoYXZpb3VyYWwgZGlmZmVyZW5jZSksIGFuZCBvdmVybGFwcGluZy1wYWdlIGRlZHVwLiBBbGwgYnJhbmNoZXMgb2YgdGhlIG5ldyBgcGFnZXMoKWAgbG9naWMgYXJlIGV4ZXJjaXNlZC4ifV0= -->
