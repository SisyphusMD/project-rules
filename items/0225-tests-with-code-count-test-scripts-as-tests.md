# #225 Tests with code: count test-* scripts as tests

- Kind: issue, state: closed, by cody, created 2026-12-21T11:28:01-08:00
- Labels: none; milestone: none

`Tests with code` does not count a `test-*` script as a test. A PR that changes a rule and its `scripts/test-*.py` test fails with "Code changed without tests" and lists the test file as code.

On Dec 21 this happened to two bryantserver/k8s PRs, 5006 and 5008. Each changed an alert rule together with its promtool test (`scripts/test-loki-read-alerts.py`, `scripts/test-archiver-capacity-alerts.py`). Both needed a `No tests:` line to merge. bryantserver/k8s has dozens of `scripts/test-*.py` alert tests, so the next change to any of them fails the same way.

`is_test` in `tests-with-code.py` accepts `test_*` but not `test-*`. `diff-size.py` keeps the same check and counts those files toward the size limit as code.

Fix: accept a `test-` prefix wherever `test_` is accepted, in both scripts, with a regression test.
