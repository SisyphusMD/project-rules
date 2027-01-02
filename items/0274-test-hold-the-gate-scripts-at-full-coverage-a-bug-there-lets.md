# #274 test: hold the gate scripts at full coverage (a bug there lets a pull request past a rule in every repo, #9)

- Kind: pull, state: closed, by cody, created 2027-01-01T12:56:04-08:00
- Labels: merge-queue; milestone: none
- refs/pull/274/head -> main, merged: True

Closes #9

The gate scripts in `.forgejo/scripts/` decide whether a pull request may merge in every repo. `CONTRIBUTING.md` asks for full test coverage of them, but nothing measured it. They were at 99%.

- New tests cover what was left: each script run as a program, and the rare paths (a server error while reading an issue, an archive of an empty repo, a list that never ends).
- Two branches that could never run are gone. In `manifest.py` every key was marked as always required, so the flag for the other case did nothing. In `tests-with-code.py` the loop now ends at the end of git's list instead of at the empty piece after it.
- The `Tests` workflow now measures coverage, branches included, and fails below 100%. Scripts that a test starts as a separate program are measured too.

Checked: the whole suite passes with 100%, and the new step fails when only one script's tests are run. `coverage` is pinned with hashes like the other test tools.


## forgejo-actions, 2027-01-01T12:57:04-08:00

<!-- ai-review -->
**AI review** of `480d733f0f`: The PR adds coverage measurement for the gate scripts, removes two dead branches, and adds edge-case tests. The logic changes are correct and the new tests cover the stated gaps. One configuration option in pyproject.toml looks invalid for coverage.py.

### Open

- **F1** (suggestion, `pyproject.toml:53`) Unrecognised coverage.py option `patch`: `patch` is not a documented option in `[tool.coverage.run]` for coverage.py (the valid options include `source`, `branch`, `parallel`, `concurrency`, `data_file`, etc.). If coverage.py silently ignores unknown keys in TOML mode, this line is dead config that gives a false impression that subprocess coverage is wired up; if it raises a ConfigError, CI would fail. The tests as written use `runpy.run_path()` (in-process), so subprocess coverage is not actually needed here. Either remove the line, or if you do intend to measure true subprocesses in the future, use the documented mechanism (`COVERAGE_PROCESS_START` + a `.pth` file, or `concurrency`).


Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-input b37bb394334018eed44ee0f6fefd5a7097f2ca32cf81c57b17ad6d23f874d5c2 -->
<!-- ai-review-state W3siaWQiOiAiRjEiLCAiZmlsZSI6ICJweXByb2plY3QudG9tbCIsICJsaW5lIjogNTMsICJxdW90ZSI6ICJwYXRjaCA9IFtcInN1YnByb2Nlc3NcIl0iLCAic2V2ZXJpdHkiOiAic3VnZ2VzdGlvbiIsICJzdGF0dXMiOiAib3BlbiIsICJ0aXRsZSI6ICJVbnJlY29nbmlzZWQgY292ZXJhZ2UucHkgb3B0aW9uIGBwYXRjaGAiLCAiZGV0YWlsIjogImBwYXRjaGAgaXMgbm90IGEgZG9jdW1lbnRlZCBvcHRpb24gaW4gYFt0b29sLmNvdmVyYWdlLnJ1bl1gIGZvciBjb3ZlcmFnZS5weSAodGhlIHZhbGlkIG9wdGlvbnMgaW5jbHVkZSBgc291cmNlYCwgYGJyYW5jaGAsIGBwYXJhbGxlbGAsIGBjb25jdXJyZW5jeWAsIGBkYXRhX2ZpbGVgLCBldGMuKS4gSWYgY292ZXJhZ2UucHkgc2lsZW50bHkgaWdub3JlcyB1bmtub3duIGtleXMgaW4gVE9NTCBtb2RlLCB0aGlzIGxpbmUgaXMgZGVhZCBjb25maWcgdGhhdCBnaXZlcyBhIGZhbHNlIGltcHJlc3Npb24gdGhhdCBzdWJwcm9jZXNzIGNvdmVyYWdlIGlzIHdpcmVkIHVwOyBpZiBpdCByYWlzZXMgYSBDb25maWdFcnJvciwgQ0kgd291bGQgZmFpbC4gVGhlIHRlc3RzIGFzIHdyaXR0ZW4gdXNlIGBydW5weS5ydW5fcGF0aCgpYCAoaW4tcHJvY2VzcyksIHNvIHN1YnByb2Nlc3MgY292ZXJhZ2UgaXMgbm90IGFjdHVhbGx5IG5lZWRlZCBoZXJlLiBFaXRoZXIgcmVtb3ZlIHRoZSBsaW5lLCBvciBpZiB5b3UgZG8gaW50ZW5kIHRvIG1lYXN1cmUgdHJ1ZSBzdWJwcm9jZXNzZXMgaW4gdGhlIGZ1dHVyZSwgdXNlIHRoZSBkb2N1bWVudGVkIG1lY2hhbmlzbSAoYENPVkVSQUdFX1BST0NFU1NfU1RBUlRgICsgYSBgLnB0aGAgZmlsZSwgb3IgYGNvbmN1cnJlbmN5YCkuIiwgInJlc3BvbnNlIjogIiJ9XQ== -->
