# #186 fix(owners): check the casa owner

- Kind: pull, state: closed, by cody, created 2026-12-05T15:29:13-08:00
- Labels: none; milestone: none
- refs/pull/186/head -> main, merged: True

Adds `casa` to `OWNERS` in the Owners workflow, so the nightly check reads casa's manifest, compares its host keys with the other owners' and checks that none of its repos is public.

Closes #185

Before merging, I checked that casa is fully set up on this host:
- `casa/.project-rules` has a `main` branch with all five `env.json` keys.
- `ai_review` is `required`, the same as bryantserver's.
- The `project-rules-reader` bot, the same account used for bryantserver, reads casa's `.project-rules` through casa's project-rules-reader team.
- The `users/casa/repos` listing answers 200.

Approved by Cody on 2026-12-05.


## forgejo-actions, 2026-12-05T15:30:42-08:00

<!-- ai-review -->
**AI review** of `121585a357`: One-line addition of `casa` to the `OWNERS` list in the Owners workflow, plus a CHANGELOG entry. The change is minimal, matches issue #185 exactly, preserves alphabetical ordering, and the author verified casa's manifest, bot access, and repo listing are in place.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
