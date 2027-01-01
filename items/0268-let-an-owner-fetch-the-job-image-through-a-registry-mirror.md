# #268 Let an owner fetch the job image through a registry mirror

- Kind: issue, state: open, by cody, created 2026-12-31T13:47:14-08:00
- Labels: status:blocked, type:feature; milestone: none

Depends on #245.

The shared Lint and Secrets jobs will fetch their image from the public registry named in `.forgejo/box-image`. An owner whose runners fetch images through a registry mirror should be able to use it here too: fewer downloads from outside, and the jobs keep working while the public registry is down.

**Today:** if a runner has the image only under the mirror's address, Docker doesn't find it under the public one. It downloads no layer again, but it has to ask the public registry once. If that is down, the job is red.

**Plan**
- An optional owner-level Actions variable with the address that stands in for `ghcr.io`, for example `IMAGE_MIRROR`. Unset means as today.
- Only the steps that fetch the image use it: the two in `gate-lint.yml`, and the trial step in `tests.yml`. They change the address in the job's own checkout of `.forgejo/box-image`, where `run-boxed.sh` reads it. The digest stays, so a mirror can't hand over a different image.
- `run-boxed.sh` stays as it is, so no repo needs a new copy.

**To settle in the pull request**
- The log must not show the mirror's address, neither on success nor in Docker's error, because a public repo's log is public.
- `run-boxed.sh` notes that uncommitted changes are left out when the address was changed. Silence that note or explain it.
- The mirror has to hand out the image without a login, or the runner's Docker is already signed in there. Say so in `docs/adopting.md`.
- Check the variable's form like the other host variables.

**Until this is in, `.forgejo/box-image` gets no new digest.** Renovate's pull request for it stays open: its rule turns automerge off and leaves out the `merge-queue` label, so only a person can merge it.

**When:** within about a week after #245.

**Done when** the jobs run green on a runner through a mirror and on one without the variable, and red with a clear message when the mirror doesn't have the image.
