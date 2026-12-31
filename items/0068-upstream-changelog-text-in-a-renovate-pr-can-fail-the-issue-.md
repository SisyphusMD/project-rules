# #68 Upstream changelog text in a Renovate PR can fail the issue-link check

- Kind: issue, state: closed, by cody, created 2026-11-17T07:33:14-08:00
- Labels: status:in-progress, type:bug; milestone: none

Renovate puts upstream release notes in the PR body (fetchChangeLogs: pr). A line there such as 'fix #123' or 'refs #45' matches issue-link.py's pattern with no owner/repo, so it resolves against this repo and fails the check (or names an unrelated issue), and ai-review.py re-reads the same refs. Found reviewing #64; it applies to every repo running the gate with Renovate.

## cody, 2026-11-17T13:50:48-08:00

Adoption adds a Renovate footer with Refs and a standing local issue. Appliance-job-monitor PR #10 showed the AI review can block that form under rule 6 even after the issue-link job accepts it. Before requiring the gates on Renovate-managed repositories, verify against a real generated dependency PR that both checks accept the standing issue and ignore unrelated references in upstream release notes.

## cody, 2026-11-17T18:10:38-08:00

Live generated Dreame #300 and Whiskerless #220 passed Issue link and AI review with their Refs standing-issue footers. The included upstream v0.3.1 compare text did not contain bare issue numbers, so the unrelated changelog-reference case still needs its own regression proof. Both PRs hit a separate legacy release assertion, tracked in their release conversion issues.

## cody, 2026-12-30T05:31:12-08:00

Written by an assistant session on Cody's behalf.

Not a problem in practice, so there is nothing to change. Renovate writes a zero-width character into every issue number it copies from upstream notes (`#&#8203;971`), and neither the issue-link check nor the AI review matches that form.

Checked on December 30 on real pull requests, with the pattern both checks use:

- 751 Renovate pull requests in six repos, from August 5 to today.
- 24 of them carried upstream text of the kind described here, such as "fixes" followed by a number. All were in the broken-up form.
- None had a match inside the release notes. The only matches were our own footer, never more than one per pull request.

Reopen this if a Renovate pull request ever fails Issue link on a number from release notes.
