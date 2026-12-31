# #253 Three queued repos do not enforce the shared checks or allow direct pushes to main

- Kind: issue, state: closed, by cody, created 2026-12-30T06:21:51-08:00
- Labels: status:in-progress, type:bug; milestone: none

Written by an assistant session on Cody's behalf.

Three house repos on the merge queue have weaker protection on `main` than step 5 of `docs/adopting.md` asks for. Found on December 30 by comparing every repo's required checks, after bryantserver/progress#468 had the same gap.

| Repo | Shared checks required | Direct push to `main` | Admins included |
| --- | --- | --- | --- |
| bryantserver/agents-browser | none of the 7 | allowed | no |
| bryantserver/gpu-dra-driver | none of the 7 | allowed | no |
| bryantserver/crowdsec-cilium-bouncer | all | allowed | no |

It has let something through: agents-browser#96 merged on December 26 with `Tests with code` failing. No direct push to `main` in these three since December 1.

Also without admins included, though direct pushes are off: bryantserver/outpost, casa/core and casa/cases.

**Plan:** in each repo, see every shared check fail once, then require all seven, turn direct pushes off and include admins. agents-browser belongs to the bench session and the casa repos to theirs, so they decide on those.

**Left out:** bryantserver/walk and casa/app are being brought in under their own issues.

**Done when** the same comparison finds no repo with the shared CI that misses one of these settings, or a reason is written here.

## cody, 2026-12-30T06:24:38-08:00

Written by an assistant session on Cody's behalf.

Done on December 30 for bryantserver/agents-browser (at its owner session's request), bryantserver/gpu-dra-driver and bryantserver/crowdsec-cilium-bouncer. All three now require the seven shared checks, the build, changelog and release helpers checks, and `gitea-mq`. Direct pushes are off and admins are included.

**Proof**
- Each shared check failed for real on that repo's throwaway draft of November 28: agents-browser#72, gpu-dra-driver#52, crowdsec-cilium-bouncer#172.
- Their release helpers jobs were cancelled there, so I ran that job's first step from main in agents-browser and gpu-dra-driver, newly required there: it passes the real files and refuses an edited helper.
- A direct push to `main` was refused in all three.
- Releases push only their `release/<version>` branch and a tag, never `main`.

**Still open:** admins are not included on bryantserver/outpost, casa/core and casa/cases.

## cody, 2026-12-30T06:25:54-08:00

Written by an assistant session on Cody's behalf.

Finished on December 30. `main` in bryantserver/outpost, casa/core and casa/cases now includes admins too, the last two at their owner session's request. Nothing else in those rules changed.

The same comparison now finds only two repos on this Forgejo that use the shared CI without protection, and both have their own open issue: bryantserver/walk#12 and casa/app#7. The humblepixels copies here are read-only mirrors and were not part of this.
