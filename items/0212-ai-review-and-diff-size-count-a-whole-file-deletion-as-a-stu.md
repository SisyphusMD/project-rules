# #212 AI review and Diff size: count a whole-file deletion as a stub, not its contents

- Kind: issue, state: closed, by cody, created 2026-12-08T07:57:38-08:00
- Labels: none; milestone: none

Cody, 12/8, on casa/household#138 (a PR deleting a 282 KB retired patch file, 296,000 diff chars, refused as "over 120000: split the PR"): "Can't expand to tolerate the full file diff?", then yes to making the review deletion-aware.

Plan: a whole-file deletion counts against MAX_DIFF_CHARS as a short stub, not its full contents. The reviewer gets the path, the deleted line count and the old blob SHA in place of every removed line. The rules still let it raise a finding against the deletion. The same counting applies to the gate's "Diff size" job, so both checks agree. Modified, added and renamed files count in full as today. A PR whose remaining diff is still over the limit fails as now.

Test: a PR diff with one huge deleted file plus a small change passes both size checks and sends the stub; a huge added or modified file still fails.
