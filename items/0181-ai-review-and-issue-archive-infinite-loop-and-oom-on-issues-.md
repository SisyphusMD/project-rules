# #181 ai-review and issue-archive infinite loop and OOM on issues with 50+ comments

- Kind: issue, state: closed, by cody, created 2026-12-03T01:50:39-08:00
- Labels: status:in-progress, type:bug; milestone: none

Forgejo's `GET /api/v1/repos/{owner}/{repo}/issues/{index}/comments` endpoint ignores `limit` and `page` and returns the full comment list on every request (verified on `bryantserver/k8s#2565`: `page=1`, `page=2`, and `page=99` all return 61 comments).

Both `ai-review.py` (`pages()` and `linked_issues()`) and `issue-archive.py` (`pages()`) loop `while True:` until `len(batch) < 50`. Whenever a linked issue or PR has 50 or more comments, `len(batch) < 50` is never true, causing an infinite fetch loop that grows memory until `dind` (`3Gi` on the light runner pool) OOM-kills with `exitCode: 137` (`bryantserver/k8s#3184`, three consecutive failures on `forgejo-runner-light-small-1-1`, `2-0`, and `3-1`).

## Fix
- Stop paginating when `len(batch) != 50` (not just `< 50`), when `batch == prev`, or when all returned items have already-seen IDs.
- Add regression tests for both >50 unpaginated comments and exact-50 unpaginated comments.
