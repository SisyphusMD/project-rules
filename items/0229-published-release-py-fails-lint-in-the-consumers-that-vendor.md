# #229 published-release.py fails lint in the consumers that vendor it

- Kind: issue, state: closed, by cody, created 2026-12-21T16:09:24-08:00
- Labels: none; milestone: none

**Problem:** `published-release.py` passes lint here but fails it in ten consumers. Their ruff rules include TRY004 and this repo's don't, although the rules here are meant to be the union of the consumers'.

**Plan:** check the inventory response's shape without tripping TRY004, and add TRY004 to the rules here, so a shared file that would fail in a consumer fails here first.

**Done when:** the helper lints clean with the consumers' rules, and the ten open pull requests pass with the new copy.

**Requested by:** Cody, through the k8s audit: "Stop deferring work. Do it now and continue through the massive remaining work of this audit".
