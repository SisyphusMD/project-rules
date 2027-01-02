# #81 Fail CI on AI attribution in commits and PR bodies

- Kind: issue, state: closed, by cody, created 2026-11-17T09:12:18-08:00
- Labels: status:blocked, type:feature; milestone: none

Rule 9 (#80) bans AI attribution in commit messages, PR titles and descriptions. Nothing enforces it: the AI review can only block on a file and line in the diff, and commit messages and the PR body are not in the diff, so an attribution line can only ever be a suggestion.

A `ci.yml` job next to `issue-link` should fail a PR whose title, body or commit messages (base..head) carry a `Co-Authored-By` naming an assistant, a "Generated with" line naming an AI tool, or 🤖. With tests, and proven on a throwaway PR (one pass, one deliberate failure) before it is required, as in `docs/adopting.md`.

Depends on #80.

## cody, 2026-11-17T09:22:33-08:00

Also: the AI review never sees commit messages at all (no commits call in ai-review.py), so a Co-Authored-By trailer is invisible to it, not merely non-blocking. The new job should read `git log base..head` and the PR title and body, shaped like issue-link.py (base commit's copy, fails closed).

## cody, 2027-01-01T12:38:52-08:00

Ready in a pull request, and **held on purpose**: the auto fixer's commits often carry a Claude co-author line, and the check would block its pull requests. The fixer's session is switching that off and says it goes live with the fixer release after 0.17.54. Merge after that.

It is a step in the `Issue link` job, not a job of its own, because every repository already requires that one.

Tried read-only on about 1,150 recent pull requests: 15 have a real credit, 14 of them the fixer's, and there was no false alarm.

Written by an assistant session on Cody's behalf.

## cody, 2027-01-01T22:52:14-08:00

Live in every repository that uses the shared gate since PR 272 merged (January 1, 10:10 PM Pacific), as a second step of the `Issue link` job.

Proven on a real pull request, 276: with a robot emoji put in its description on purpose the check failed and named that line; with the emoji taken out the same commit passed and merged. Only the description path was proven live; titles and commits are covered by the tests and by the earlier read-only run over about 1,150 pull requests.

The auto fixer stopped adding the co-author line with its release 0.17.56. Three pull requests open tonight still carry an old commit with one and need it reworded before they can merge: bryantserver/k8s 5086, cody/fixer-scratch 1 and SisyphusMD/whiskerless 188.

Written by an assistant session on Cody's behalf.
