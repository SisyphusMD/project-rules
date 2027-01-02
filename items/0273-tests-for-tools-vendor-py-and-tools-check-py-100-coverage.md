# #273 Tests for tools/vendor.py and tools/check.py, 100% coverage

- Kind: issue, state: closed, by cody, created 2027-01-01T12:48:19-08:00
- Labels: status:in-progress, type:chore; milestone: none

CONTRIBUTING.md calls `tools/vendor.py` and `tools/check.py` safety-critical (100% coverage), because a bug there lets a vendored copy drift unnoticed. Nothing measures them.

Measured on Jan 1 over the whole Python suite, with branches: `tools/vendor.py` 84%, `tools/check.py` 0% (the `Tests` workflow runs it in the scratch vendor, which coverage does not see).

Once #9 is in, the gate for this is two more entries in `[tool.coverage.run]`, after the missing tests are written.

Depends on #9.

Written by an assistant session on Cody's behalf.
