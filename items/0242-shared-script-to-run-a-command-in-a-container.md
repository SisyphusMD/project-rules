# #242 Shared script to run a command in a container

- Kind: issue, state: closed, by cody, created 2026-12-28T09:36:24-08:00
- Labels: status:in-progress, type:feature; milestone: none

## What
A shared script, `.forgejo/scripts/run-boxed.sh`, that runs a command in a container with the commit's files and, if asked, packages from hash-locked lists. `Copies match` compares a repo's copy with this repo's version.

## Why
Several repos would otherwise each keep their own version of the same script.

## Done when
- [ ] The script is here with its tests, and its header explains every option.
- [ ] `Copies match` fails for a copy that differs and says nothing in a repo without one.
- [ ] `docs/adopting.md` says how a repo starts using it.
