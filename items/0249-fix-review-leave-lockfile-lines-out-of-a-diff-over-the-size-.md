# #249 fix(review): leave lockfile lines out of a diff over the size limit (a large lockfile failed the review, #92)

- Kind: pull, state: closed, by cody, created 2026-12-30T05:08:23-08:00
- Labels: merge-queue; milestone: none
- refs/pull/249/head -> main, merged: True

Closes #92

A pull request that adds a large lockfile failed the AI review with "split the PR", although Diff size leaves lockfiles out of its count.

When a diff is over the AI review's limit, the review now leaves out the changed lines of lockfiles, using Diff size's own list of names. The model is told, and the review comment names each file it did not read. If the diff is still too long, the check fails as before.

A diff that fits is still sent whole. The issue asked to always drop lockfile lines; this way the review keeps reading the ones it reads today.

Files that could be code under a lockfile's name are always sent: anything in a dot folder (such as a workflow), executables, links and renamed files.


## forgejo-actions, 2026-12-30T05:10:16-08:00

<!-- ai-review -->
**AI review** of `258aa19667`: The change correctly excludes lockfile hunks from the AI review diff when it exceeds the size limit, reuses diff-size.py's LOCKFILES set to avoid drift, guards against lockfile-named code (dot folders, executables, symlinks, renames), and ships thorough tests for both the happy path and every exclusion case. One suggestion about the constant-sharing mechanism.

### Open

- **F1** (suggestion, `.forgejo/scripts/ai-review.py:218`) runpy.run_path executes diff-size.py's top-level code: `runpy.run_path` runs every top-level statement in `diff-size.py` (imports, module-level expressions, anything outside a function or `if __name__` guard). Today that is just constant definitions, so it works, but a future edit that adds a top-level `argparse` call, a file read, or a `sys.exit` in `diff-size.py` would silently break or crash the AI review. Since both files are safety-critical gate scripts, consider extracting `LOCKFILES` into a tiny shared module (e.g. `.forgejo/scripts/_lockfiles.py`) that both scripts import, so neither executes the other's top-level code. The current code is correct as written; this is a hardening suggestion for the next person who touches `diff-size.py`.


Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W3siaWQiOiAiRjEiLCAiZmlsZSI6ICIuZm9yZ2Vqby9zY3JpcHRzL2FpLXJldmlldy5weSIsICJsaW5lIjogMjE4LCAicXVvdGUiOiAiICAgIG5hbWVzID0gcnVucHkucnVuX3BhdGgob3MucGF0aC5qb2luKG9zLnBhdGguZGlybmFtZShvcy5wYXRoLmFic3BhdGgoX19maWxlX18pKSwgXCJkaWZmLXNpemUucHlcIikpW1wiTE9DS0ZJTEVTXCJdIiwgInNldmVyaXR5IjogInN1Z2dlc3Rpb24iLCAic3RhdHVzIjogIm9wZW4iLCAidGl0bGUiOiAicnVucHkucnVuX3BhdGggZXhlY3V0ZXMgZGlmZi1zaXplLnB5J3MgdG9wLWxldmVsIGNvZGUiLCAiZGV0YWlsIjogImBydW5weS5ydW5fcGF0aGAgcnVucyBldmVyeSB0b3AtbGV2ZWwgc3RhdGVtZW50IGluIGBkaWZmLXNpemUucHlgIChpbXBvcnRzLCBtb2R1bGUtbGV2ZWwgZXhwcmVzc2lvbnMsIGFueXRoaW5nIG91dHNpZGUgYSBmdW5jdGlvbiBvciBgaWYgX19uYW1lX19gIGd1YXJkKS4gVG9kYXkgdGhhdCBpcyBqdXN0IGNvbnN0YW50IGRlZmluaXRpb25zLCBzbyBpdCB3b3JrcywgYnV0IGEgZnV0dXJlIGVkaXQgdGhhdCBhZGRzIGEgdG9wLWxldmVsIGBhcmdwYXJzZWAgY2FsbCwgYSBmaWxlIHJlYWQsIG9yIGEgYHN5cy5leGl0YCBpbiBgZGlmZi1zaXplLnB5YCB3b3VsZCBzaWxlbnRseSBicmVhayBvciBjcmFzaCB0aGUgQUkgcmV2aWV3LiBTaW5jZSBib3RoIGZpbGVzIGFyZSBzYWZldHktY3JpdGljYWwgZ2F0ZSBzY3JpcHRzLCBjb25zaWRlciBleHRyYWN0aW5nIGBMT0NLRklMRVNgIGludG8gYSB0aW55IHNoYXJlZCBtb2R1bGUgKGUuZy4gYC5mb3JnZWpvL3NjcmlwdHMvX2xvY2tmaWxlcy5weWApIHRoYXQgYm90aCBzY3JpcHRzIGltcG9ydCwgc28gbmVpdGhlciBleGVjdXRlcyB0aGUgb3RoZXIncyB0b3AtbGV2ZWwgY29kZS4gVGhlIGN1cnJlbnQgY29kZSBpcyBjb3JyZWN0IGFzIHdyaXR0ZW47IHRoaXMgaXMgYSBoYXJkZW5pbmcgc3VnZ2VzdGlvbiBmb3IgdGhlIG5leHQgcGVyc29uIHdobyB0b3VjaGVzIGBkaWZmLXNpemUucHlgLiIsICJyZXNwb25zZSI6ICIifV0= -->
