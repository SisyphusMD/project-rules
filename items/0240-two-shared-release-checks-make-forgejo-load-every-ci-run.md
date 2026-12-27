# #240 Two shared release checks make Forgejo load every CI run

- Kind: issue, state: closed, by cody, created 2026-12-26T12:51:33-08:00
- Labels: none; milestone: none

**What:** `check-forgejo-ci.sh` and `check-rc-install-matrix.sh` list CI runs with `limit=50` but without a page. Forgejo 17 then ignores the limit and loads every run of the repository, each with its whole event, into memory.

**Why it matters:** the answer for a repository with many runs is tens of megabytes. On a larger one the call runs for most of a minute, fails, and can use up the server's memory.

**Done when:** both scripts ask for the first page, and their tests pass.
