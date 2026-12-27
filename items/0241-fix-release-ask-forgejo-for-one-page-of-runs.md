# #241 fix(release): ask Forgejo for one page of runs

- Kind: pull, state: closed, by cody, created 2026-12-26T12:56:48-08:00
- Labels: merge-queue; milestone: none
- fix/bounded-run-lists -> main, merged: True

Closes #240

`check-forgejo-ci.sh` and `check-rc-install-matrix.sh` listed runs with a limit but no page. Forgejo 17 then ignores the limit and loads every run into memory. Both now ask for the first page.

The matrix check filters only by workflow, so an old candidate can be missing from the newest 50 runs. It still refuses then, and now says that an older run may exist instead of claiming there is none.

Checked against a Forgejo 17.0.5 server: page 1 returns 50 of 1,207 runs, and the filter by commit is applied before paging. Both shared shell tests and this repo's tests pass.


## forgejo-actions, 2026-12-26T12:57:13-08:00

<!-- ai-review -->
**AI review** of `73aeecc753`: The PR correctly adds `page=1` to both Forgejo API calls to prevent the server from loading all runs into memory, and adds a helpful error message when the matrix check's first page doesn't contain the target tag but more runs exist. The new behavior is tested with a `longlist` case. The change is minimal, directly addresses issue #240, and the test covers the new code path.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
