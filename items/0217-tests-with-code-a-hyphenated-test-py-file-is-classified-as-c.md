# #217 tests-with-code: a hyphenated test-*.py file is classified as code

- Kind: issue, state: open, by cody, created 2026-12-11T19:37:19-08:00
- Labels: status:ready, type:bug; milestone: none

`.forgejo/scripts/tests-with-code.py` `is_test()` accepts `test_*`, `*_test.*`, `*.test.*`, `*.spec.*` and test directories, but not a hyphenated `test-*` file. bryantserver/k8s keeps many of its regression suites under that name in `scripts/` (for example `scripts/test-select-ci.py`, `scripts/test-verify-render.py`), so a PR that changes only such a test is reported as "Code changed without tests" for the test file itself, and the author has to add a `No tests:` line that is untrue (seen on bryantserver/k8s PRs #4048 and #4053, 2026-12-11).

Fix: treat a `test-` prefix like `test_` in `is_test()`, with a case in `tests/test_tests_with_code.py`.
