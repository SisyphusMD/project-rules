# #227 Shared helper: a publish rerun must not rebuild a published version

- Kind: issue, state: closed, by cody, created 2026-12-21T15:31:17-08:00
- Labels: none; milestone: none

**Problem:** rerunning a release's image publish job rebuilds the image and pushes it over the same version, because a rerun is still a tag push. A numbered release can silently get a second digest. About 18 repos have their own copy of a workflow with this flaw.

**Plan:** add `shared/packaging/published-release.py`, a small standard-library helper that a publish job runs before building.
- It prints the digest if the version is already published, plus any rolling tags the rerun should repair. The job then skips the build.
- It refuses a version that retention removed, an unreadable inventory, and an inventory that disagrees with the registry.
- The registry host comes from the environment, so nothing about one instance is in this repo.

Consumers opt in through `STANDARD_FILES` and keep their own build arguments, mirror step and cleanup.

**Done when:** the helper is released here with tests, and the first consumer uses it.

**Requested by:** Cody, in the infrastructure repo's publish-workflow issue: "Stop deferring work. Do it now and continue through the massive remaining work of this audit".
