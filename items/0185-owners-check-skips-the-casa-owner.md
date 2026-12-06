# #185 Owners check skips the casa owner

- Kind: issue, state: closed, by cody, created 2026-12-05T15:12:33-08:00
- Labels: none; milestone: none

The `Owners` workflow does not check the new `casa` owner.

`casa` is a new owner on this git host (casa/voice#254). It keeps a manifest at `casa/.project-rules` and its repos run the shared workflows. It is not in `OWNERS` in `.forgejo/workflows/owners.yml`, so the nightly check never reads its manifest, never compares its host keys with the other owners' and never checks its repos' visibility.

Fix: add `casa` to `OWNERS`.

Cody approved this public change on 2026-12-05 ("Yes").
