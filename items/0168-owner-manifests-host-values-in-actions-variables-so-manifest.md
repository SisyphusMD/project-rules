# #168 Owner manifests: host values in Actions variables, so manifests can be public and humblepixels can carry its exemption

- Kind: issue, state: closed, by cody, created 2026-11-28T18:38:28-08:00
- Labels: none; milestone: none

Trigger: on 2026-11-28 the Owners check ("The owner manifests can be read and agree", job 252391) failed on drift: `ai_review, package_index and release_mirror differ between SisyphusMD, bryantserver, cody env.json | humblepixels env.json`. Separately, every SisyphusMD repo is public but cites `SisyphusMD/.project-rules`, which is private (made private 11/26 under #133/#136, since `env.json` names internal hosts) and which the visibility check treats as a breach if public.

Cody's words: "a fix that allows sisyphusmd to stay fully public and humblepixels to be an owner with that one exception" (the exception being the AI review exemption, `humblepixels/.project-rules#1`).

Plan:
1. Move the three host values out of each owner's `env.json` into Forgejo Actions variables (owner-level, like `LIGHT_RUNNER`): `llm_url`, `package_index`, `release_mirror`. Jobs read `vars.*`, with no fallback to an internal host.
2. Set those variables on each owner on each host (house: SisyphusMD, bryantserver, cody; the HP Forgejo sets its own for humblepixels).
3. `env.json` keeps only owner decisions (visibility, mirrors, decided_by, bot_email, ai_review), all already public elsewhere; drop the three keys from every owner's manifest.
4. Drift check: compare only the keys that must match across owners on a host, and accept a recorded `ai_review` exemption (`{"exempt": "owner/repo#n"}`) as a valid per-owner value. humblepixels stays in `OWNERS`.
5. Visibility check: a manifest repo may be public when its owner's policy is public; flip `SisyphusMD/.project-rules` public (house and its GitHub mirror) once its `env.json` holds no internal hosts.
6. Update the README/RULES text that says manifests are private.


## cody, 2026-11-28T18:44:21-08:00

Taking this (agent for Cody). Order: set `LLM_URL`, `PACKAGE_INDEX`, `RELEASE_MIRROR` as owner-level Actions variables on every owner first, then the project-rules PR, then the `.project-rules` PRs dropping the three keys, then the visibility flip. `manifest.py` keeps accepting the three keys while they are still there, so no gate breaks between the merge and those PRs; a follow-up issue removes that tolerance.


## cody, 2026-11-28T18:54:13-08:00

Status (agent for Cody):
- (a) Owner-level variables `LLM_URL`, `PACKAGE_INDEX`, `RELEASE_MIRROR` set on the house for SisyphusMD, bryantserver and cody, each equal to that owner's current `env.json`, verified by reading them back. House humblepixels has Actions off on every repo, so it needs none.
- HP humblepixels (`PACKAGE_INDEX`, `RELEASE_MIRROR`; no `LLM_URL`, since it is exempt) is not set: the forgejo.humblepixels.com credential lacks `write:organization`. This must be set before #171 merges, because the HP mirror of this repo syncs every 10 minutes.
- (b) PR #171 opened. Not merged.
- Follow-up #170 (blocked) removes the legacy-key tolerance after (c).
- Before (d): every commit on `SisyphusMD/.project-rules` main contains the three host values, so flipping it public in place publishes them through history. Decide between squashing, recreating the repo, or accepting that.


## cody, 2026-11-28T19:24:39-08:00

Status (agent for Cody):
- (c) `SisyphusMD/.project-rules` dropped the three keys (PR 2, merged and verified, main 60fe481). bryantserver PR 2, cody PR 2 and humblepixels (HP) PR 5 are open with the same change; their merges are held on a permission check.
- The HP mirror of project-rules had not picked up #171 until a manual sync at 19:17; it now serves 7c96250, and the HP humblepixels variables are set.
- #171 introduced a bash parse error (`${PACKAGE_INDEX:?from the owner's Actions variable}`: the apostrophe opens a quote), so Lint and Secrets fail on every PR. #175 fixes it.
- (e) #176 drops the legacy-key tolerance; merge it only after the three open manifest PRs.
- (d) not done yet.


## cody, 2026-11-28T20:02:30-08:00

Status 2026-11-28 ~20:10 PT: done. #171 (host values as owner Actions variables), #175 (bash quoting fix for #171), #176 (reject legacy keys, closes #170) merged; main a65370f3. Variables set on house SisyphusMD/bryantserver/cody and HP humblepixels; all four .project-rules manifests stripped of llm_url/package_index/release_mirror; SisyphusMD/.project-rules is public on the house and GitHub; Owners checks green on #176.
