# #244 Ask Forgejo for one page of CI runs in the shared release checks

- Kind: issue, state: closed, by cody, created 2026-12-28T20:28:35-08:00
- Labels: status:in-progress, type:bug; milestone: none

Part of bryantserver/k8s#5417.

The shared `check-forgejo-ci.sh` and `check-rc-install-matrix.sh` list CI runs with `limit=50` but without `page`. Forgejo 17 ignores `limit` when `page` is missing and returns every run. On a large repo that takes over half a minute and a lot of memory.

**Done when** both send `page=1` and the repos that copy them (dreame-valetudo, whiskerless) have the new version.

## cody, 2026-12-28T20:28:56-08:00

Filed by mistake: commit 73aeecc on main already sends `page=1` in both scripts. dreame-valetudo and whiskerless copy v0.3.2, from before it, so they get it when they move to the next release.
