# #235 Issue archive trusts a 200 answer with parts missing

- Kind: issue, state: closed, by cody, created 2026-12-23T05:55:24-08:00
- Labels: status:in-progress, type:bug; milestone: none

Found while reading the failed runs for #233. When the git host is short of database connections it can answer 200 with parts missing, which the retry added by #234 does not see.

- `/pulls/{n}` came back without `head`, and the script crashed with a TypeError.
- An issue in a list came back with `labels` null, and the script crashed with a TypeError.
- An empty body is read as null, and `pages()` takes null as the end of the list. A run that survives the errors could then commit a shortened archive. This one is read from the code and has not been seen.

**Wanted**
- A partial answer is read again or fails the run; it is never written to the archive as complete.
- A test for each case.
