# #222 chore(deps): update dependency gitleaks/gitleaks to v8.30.1

- Kind: pull, state: open, by renovate, created 2026-12-20T09:16:21-08:00
- Labels: none; milestone: none
- renovate/gitleaks-gitleaks-8.x -> main, merged: False

This PR contains the following updates:

| Package | Update | Change |
|---|---|---|
| [gitleaks/gitleaks](https://github.com/gitleaks/gitleaks) | minor | `8.28.0` → `8.30.1` |

Set `GITLEAKS_SHA256_X64` and `GITLEAKS_SHA256_ARM64` in `.forgejo/workflows/gate-lint.yml` to the checksums of `gitleaks_<version>_linux_x64.tar.gz` and `gitleaks_<version>_linux_arm64.tar.gz` from the release's checksums file before you add the `merge-queue` label; the Secrets job proves only the runner architecture it ran on, so check both against the checksums file.

---

### Release Notes

<details>
<summary>gitleaks/gitleaks</summary>

### [`v8.30.1`](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1)

[Compare Source](https://github.com/gitleaks/gitleaks/compare/v8.30.0...v8.30.1)

#### Changelog

- [`83d9cd6`](https://github.com/gitleaks/gitleaks/commit/83d9cd684c87d95d656c1458ef04895a7f1cbd8e) update goreleaser
- [`8d1f98c`](https://github.com/gitleaks/gitleaks/commit/8d1f98c7967eb1e79cb44ac6241a124e145d2165) Removed unnecessary functions from report template ([#&#8203;2040](https://github.com/gitleaks/gitleaks/issues/2040))
- [`ca20267`](https://github.com/gitleaks/gitleaks/commit/ca20267a84aa1fa2c2a9c1a13cdb50cafb48eeb0) its the simple things ([#&#8203;2020](https://github.com/gitleaks/gitleaks/issues/2020))
- [`b66ac75`](https://github.com/gitleaks/gitleaks/commit/b66ac75e4fa93d86d78fccd6e2f36d2c0698b2a2) build: switch to Go 1.24 ([#&#8203;2002](https://github.com/gitleaks/gitleaks/issues/2002))

### [`v8.30.0`](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.0)

[Compare Source](https://github.com/gitleaks/gitleaks/compare/v8.29.1...v8.30.0)

#### Changelog

- [`6eaad03`](https://github.com/gitleaks/gitleaks/commit/6eaad03) 0 to 5 - notes on recursive decoding ([#&#8203;1994](https://github.com/gitleaks/gitleaks/issues/1994))
- [`09242ce`](https://github.com/gitleaks/gitleaks/commit/09242ce) Add new Looker client ID and client secret rules ([#&#8203;1947](https://github.com/gitleaks/gitleaks/issues/1947))
- [`c98e5e0`](https://github.com/gitleaks/gitleaks/commit/c98e5e0) feat: add Airtable Personnal Access Token detection ([#&#8203;1952](https://github.com/gitleaks/gitleaks/issues/1952))
- [`4ed0ca4`](https://github.com/gitleaks/gitleaks/commit/4ed0ca4) build: upgrade Go & alpine version ([#&#8203;1989](https://github.com/gitleaks/gitleaks/issues/1989))

### [`v8.29.1`](https://github.com/gitleaks/gitleaks/releases/tag/v8.29.1)

[Compare Source](https://github.com/gitleaks/gitleaks/compare/v8.29.0...v8.29.1)

#### Changelog

- [`fb5d707`](https://github.com/gitleaks/gitleaks/commit/fb5d707) thats a paddlin
- [`50493db`](https://github.com/gitleaks/gitleaks/commit/50493db) feat: document stdout report path ([#&#8203;1990](https://github.com/gitleaks/gitleaks/issues/1990))

### [`v8.29.0`](https://github.com/gitleaks/gitleaks/releases/tag/v8.29.0)

[Compare Source](https://github.com/gitleaks/gitleaks/compare/v8.28.0...v8.29.0)

#### Changelog

- [`ed65b65`](https://github.com/gitleaks/gitleaks/commit/ed65b65) Add trace log for skipped archive file when not enabled ([#&#8203;1961](https://github.com/gitleaks/gitleaks/issues/1961))
- [`c5ccbb9`](https://github.com/gitleaks/gitleaks/commit/c5ccbb9) Respect contexts with timeouts ([#&#8203;1948](https://github.com/gitleaks/gitleaks/issues/1948))
- [`3821f30`](https://github.com/gitleaks/gitleaks/commit/3821f30) Config min version ([#&#8203;1955](https://github.com/gitleaks/gitleaks/issues/1955))
- [`d223718`](https://github.com/gitleaks/gitleaks/commit/d223718) fix(config): validate rules when \[extend] is used ([#&#8203;1592](https://github.com/gitleaks/gitleaks/issues/1592))
- [`87d9629`](https://github.com/gitleaks/gitleaks/commit/87d9629) feat: add Amazon Bedrock API key detection ([#&#8203;1935](https://github.com/gitleaks/gitleaks/issues/1935))
- [`228396b`](https://github.com/gitleaks/gitleaks/commit/228396b) Add GitHub Sponsors section and Discord link
- [`a82bc53`](https://github.com/gitleaks/gitleaks/commit/a82bc53) feat: improve regex  to detect Sonar tokens with prefixes ([#&#8203;1931](https://github.com/gitleaks/gitleaks/issues/1931))

</details>

---

### Configuration

📅 **Schedule**: (UTC)

- Branch creation
  - At any time (no schedule defined)
- Automerge
  - At any time (no schedule defined)

🚦 **Automerge**: Disabled by config. Please merge this manually once you are satisfied.

♻ **Rebasing**: Whenever PR becomes conflicted, or you tick the rebase/retry checkbox.

🔕 **Ignore**: Close this PR and you won't be reminded about this update again.

---

 - [ ] <!-- rebase-check -->If you want to rebase/retry this PR, check this box

---

Refs #67: the standing issue for dependency updates, which the issue-link check requires every pull request to name.
<!--renovate-debug:eyJjcmVhdGVkSW5WZXIiOiI0NS40NC40IiwibGFiZWxzIjpbXSwidGFyZ2V0QnJhbmNoIjoibWFpbiIsInVwZGF0ZWRJblZlciI6IjQ1LjYwLjIifQ==-->


## forgejo-actions, 2026-12-20T09:17:03-08:00

<!-- ai-review -->
**AI review** of `acc7d1c6da`: The gitleaks version is bumped to 8.30.1 but the SHA-256 checksums for both architectures still hold the 8.28.0 values, which will cause the Secrets job to fail checksum verification. The PR description itself mandates updating both before merging.

### Open

- **F1** (**blocking**, `.forgejo/workflows/gate-lint.yml:171`) SHA-256 checksums not updated for new gitleaks version: GITLEAKS_VERSION is bumped to 8.30.1 but GITLEAKS_SHA256_X64 (line 171) and GITLEAKS_SHA256_ARM64 (line 172) still hold the 8.28.0 checksums. The download step will fail checksum verification, breaking the Secrets job. The PR description explicitly says to set both values from the release's checksums file before merging. Update both to the values from https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1.
  - Reviewer: Still open: the diff shows no change to either checksum line. Both must be updated to the 8.30.1 values from the release's gitleaks_8.30.1_checksums.txt before this can merge.


Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W3siaWQiOiAiRjEiLCAiZmlsZSI6ICIuZm9yZ2Vqby93b3JrZmxvd3MvZ2F0ZS1saW50LnltbCIsICJsaW5lIjogMTcxLCAicXVvdGUiOiAiR0lUTEVBS1NfU0hBMjU2X1g2NDogYTY1YjUyNTM4MDdhNjhhYzBjYWZhNDQxNDAzMWZkNzQwYWViNTVmNTRmYjdlNTVmMzg2YWNiNTJlNmE4NDBlYiIsICJzZXZlcml0eSI6ICJibG9ja2luZyIsICJzdGF0dXMiOiAib3BlbiIsICJ0aXRsZSI6ICJTSEEtMjU2IGNoZWNrc3VtcyBub3QgdXBkYXRlZCBmb3IgbmV3IGdpdGxlYWtzIHZlcnNpb24iLCAiZGV0YWlsIjogIkdJVExFQUtTX1ZFUlNJT04gaXMgYnVtcGVkIHRvIDguMzAuMSBidXQgR0lUTEVBS1NfU0hBMjU2X1g2NCAobGluZSAxNzEpIGFuZCBHSVRMRUFLU19TSEEyNTZfQVJNNjQgKGxpbmUgMTcyKSBzdGlsbCBob2xkIHRoZSA4LjI4LjAgY2hlY2tzdW1zLiBUaGUgZG93bmxvYWQgc3RlcCB3aWxsIGZhaWwgY2hlY2tzdW0gdmVyaWZpY2F0aW9uLCBicmVha2luZyB0aGUgU2VjcmV0cyBqb2IuIFRoZSBQUiBkZXNjcmlwdGlvbiBleHBsaWNpdGx5IHNheXMgdG8gc2V0IGJvdGggdmFsdWVzIGZyb20gdGhlIHJlbGVhc2UncyBjaGVja3N1bXMgZmlsZSBiZWZvcmUgbWVyZ2luZy4gVXBkYXRlIGJvdGggdG8gdGhlIHZhbHVlcyBmcm9tIGh0dHBzOi8vZ2l0aHViLmNvbS9naXRsZWFrcy9naXRsZWFrcy9yZWxlYXNlcy90YWcvdjguMzAuMS4iLCAicmVzcG9uc2UiOiAiU3RpbGwgb3BlbjogdGhlIGRpZmYgc2hvd3Mgbm8gY2hhbmdlIHRvIGVpdGhlciBjaGVja3N1bSBsaW5lLiBCb3RoIG11c3QgYmUgdXBkYXRlZCB0byB0aGUgOC4zMC4xIHZhbHVlcyBmcm9tIHRoZSByZWxlYXNlJ3MgZ2l0bGVha3NfOC4zMC4xX2NoZWNrc3Vtcy50eHQgYmVmb3JlIHRoaXMgY2FuIG1lcmdlLiJ9XQ== -->
