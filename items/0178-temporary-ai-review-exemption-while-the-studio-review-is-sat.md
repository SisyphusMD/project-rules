# #178 Temporary AI review exemption while the Studio review is saturated

- Kind: issue, state: closed, by cody, created 2026-11-28T19:31:48-08:00
- Labels: type:chore; milestone: none

The house AI review (Studio) is saturated: required `AI review` checks were taking 35+ minutes per PR on 2026-11-28 evening. Cody, 2026-11-28 ~19:45 PT: "i want you to run cx on those, then exempt them, no more qx, I think i've been quite clear".

Plan (by the "Laptop apply runner build" session):
1. `cx review` each open PR of that session (cody/agents#425, cody/agents#431, bryantserver/macos#220, SisyphusMD/project-rules#167); act on real findings.
2. Exempt AI review in the cody, bryantserver and SisyphusMD owner manifests (`"ai_review": {"exempt": "SisyphusMD/project-rules#<this issue>"}`). An owner exemption covers every repo of that owner while it stands.
3. Merge those PRs, then restore `"ai_review": "required"` in all three manifests and close this issue.

The lasting fix for a slow Studio review is the Codex route in #169.

## cody, 2026-11-28T19:59:10-08:00

Status 2026-11-28 ~20:15 PT: the cody and bryantserver exemptions failed closed on every PR ("cannot read" this issue). Their AI review callers pass only the repo job token, so an owner exemption there can cite no issue every repo reads (a private .project-rules issue fails the same way). Both manifests are back to "required" (cody/.project-rules main 204b3da5, bryantserver/.project-rules main be4c3886). SisyphusMD stays exempt until #167 merges, then goes back to required and this closes. To make owner exemptions usable for private owners, the review caller needs ISSUE_READ_TOKEN mapped in (or the exemption read with PROJECT_RULES_TOKEN); not done here.

## cody, 2026-11-28T20:02:22-08:00

RESTORE STEP for whoever finishes: once project-rules#167 merges, set SisyphusMD/.project-rules env.json "ai_review" back to "required" (PR in that repo), then close this issue. cody and bryantserver are already back to required.

## cody, 2026-11-28T20:24:34-08:00

Restored: SisyphusMD/.project-rules is back to "required" (main b303c097), after the exemption broke AI review in every other SisyphusMD repo (they cannot read this issue). All three owners are required again; the exemption is over. Lesson: an owner exemption must cite an issue every repo of that owner can read, and with only the job token that is none; making exemptions usable needs ISSUE_READ_TOKEN in the review callers.
