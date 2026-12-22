# #226 fix(gates): count test-* files as tests

- Kind: pull, state: closed, by cody, created 2026-12-21T11:33:27-08:00
- Labels: merge-queue; milestone: none
- fix/hyphenated-test-scripts -> main, merged: True

Closes #225

`Tests with code` counted a `test-*` file as code. A PR that changed an alert rule along with its `scripts/test-*.py` promtool test failed with "Code changed without tests", and the test was listed as code. Two bryantserver/k8s PRs hit this on Dec 21, and both needed a `No tests:` line to merge.

- `is_test` accepts a `test-` prefix alongside `test_`, in `tests-with-code.py` and `diff-size.py`.
- The copy in `diff-size.py` had drifted and lacked the Swift test paths that #207 added. It now matches, so Swift tests no longer count toward the size limit.
- `test_test_paths_match_tests_with_code` holds the two copies to the same answers over a set of paths.

Without the script changes, the new tests fail on the hyphenated script and on the three Swift paths. With them, `pytest -q tests/` passes (535 tests, 1 skipped), and the pinned ruff is clean.

A file named `test-*` now counts as a test, the way a `test_*` file already does.


## forgejo-actions, 2026-12-21T11:33:57-08:00

<!-- ai-review -->
**AI review** of `e15b760331`: Clean, minimal fix: adds `test-` prefix recognition to both gate scripts, repairs the Swift-path drift in `diff-size.py`, and adds a cross-validation test that pins the two `is_test` implementations together. Tests cover the new behaviour and the regression paths; no issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
