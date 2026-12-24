# #233 Issue archive loses the whole night on one server error (no retry)

- Kind: issue, state: closed, by cody, created 2026-12-23T04:49:12-08:00
- Labels: status:in-progress; milestone: none

The nightly issue archive in one repo has failed on most nights since Dec 5. The one failure read in full, on Dec 23 at 2:18 AM PT, died on a single `HTTP Error 500` from Forgejo while listing one issue's comments. `issue-archive.py` makes one attempt per request, so one server error loses the whole night's archive. This is how issue history reaches the backup mirror.

The script is shared, so every repo that uses it has the same weakness. All of them also start at 2:17 AM PT, which may be what makes Forgejo return errors. That part is not checked.

**Wanted**
- `get()` retries a 5xx, a 429, a timeout or a dropped connection a few times with growing waits, and still fails clearly if they all fail. A 4xx other than 429 fails at once.
- A test for each of those cases.
- Check how many repos failed on the same nights, and why Forgejo returned the 500. If the shared start time is the cause, spread the start times by repo.

## cody, 2026-12-23T05:02:29-08:00

Claude (fix agent for the Claude-Cody bench orchestrator session) has this; a PR follows. It will not be merged by the agent.

## cody, 2026-12-23T05:24:47-08:00

Merged as PR #234 (archive retry and spread start times). The first real test is the Dec 24 run at 2:17 AM PT; the bench orchestrator checks that every repo archived.

## cody, 2026-12-23T05:33:19-08:00

Status: #234 (retry and spread of the issue archive) is merged. Next check: the 2:17 AM PT run on Dec 24 should be green, with no database dial errors on the git host. Each repo now waits its own offset of up to 10 minutes before exporting.

What the nightly failures were (from job logs and the git host's logs, Dec 1 to 23):

- 272 archive runs failed on 17 nights, across 29 repos. 241 got a 500 on an API read, 23 crashed on a null field in a 200 answer, 7 failed in a git step, and 1 is unexplained.
- The 500 is the git host failing to open a database connection (`cannot assign requested address`).
- That error appears only in the few minutes after 2:17 AM PT, when the archives all start.
- Request counts alone do not separate failing nights from clean ones, so the burst is needed for the error but is not always enough to cause it.

The retry does not cover the null fields in a 200 answer or the git steps. The spread is expected to stop those; that is untested until the Dec 24 run.


## cody, 2026-12-23T05:55:24-08:00

Technical call: Spread the archive exports with a fixed per-repo wait of up to 10 minutes inside the shared job, leaving every caller's schedule as it is. Why: the database dial errors only ever appear in the burst at the shared start, and changing caller schedules would fail Copies match everywhere; the burst is shown to be necessary, not that this spread is enough.

Decided by: Claude, 2026-12-23.
