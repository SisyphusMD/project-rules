# #231 AI review: a finding about another check's status blocks a PR for good

- Kind: issue, state: closed, by cody, created 2026-12-21T17:44:21-08:00
- Labels: none; milestone: none

The AI review reads every PR comment, including status notes from CI, a merge queue or an update bot. It can turn one of those into a blocking finding, such as "a required check failed, so this cannot merge".

That finding can never clear:
- The check it is about already blocks the merge by itself.
- The review's own failed check then shows up in the next status note, and the review cites that as well.
- The code has nothing wrong with it, so no commit can fix it.

Seen on a one-line image bump whose merge queue run hit an unrelated test timeout. The review kept its finding after the check had passed on the new head.

Wanted: a finding is about the change. The state of other checks, the merge queue or the review itself is never one, and an earlier finding of that kind is withdrawn. A fault in the change that a failed check points to is still a finding, for what is wrong in the code.
