# #239 chore(ci): install linters and test tools from hash-locked lists

- Kind: pull, state: closed, by cody, created 2026-12-26T11:41:08-08:00
- Labels: merge-queue; milestone: none
- refs/pull/239/head -> main, merged: True

Closes #238.

The Lint job and this repo's tests install ruff, yamllint, pytest and PyYAML from hash-locked lists in `.forgejo/requirements`, dependencies included, with `--require-hashes --only-binary :all:`.

- **Lint** reads its list from this repo's main, like the gate scripts, never from the pull request.
- **An update is tried first:** this repo's tests install the pull request's list, and a new step finds every file on the host's package index for Python 3.11 to 3.15 on both processor types.
- **Renovate** updates version and hashes together (`pip-compile` manager with `uv pip compile`).
- **Nothing younger than a day gets in,** because every repo installs from main. uv itself leaves out newer files (`--exclude-newer=1d` in the recorded command, which Renovate repeats), so it also holds for packages that only come along, for new ones and for forced updates. Every package is named with its version in the `.in` file, and the lists' own regeneration is off. Tests hold all of it.

**Will the first real update work?**
- Renovate takes the newest uv, or the one in its image. Both current ones, 0.14.0 and 0.13.13, accept `--exclude-newer=1d` and build identical lists. Renovate's own list of allowed options has it.
- If uv refuses an update, Renovate still opens the pull request, with the error as a comment and a red `renovate/artifacts`; the list test is red too.
- If Renovate can't read the recorded command, it warns under "Repository Problems" in the Dependency Dashboard and proposes nothing. The test holds the command to the form it reads today.

The versions of ruff, yamllint, pytest and PyYAML are unchanged.

Codex looked twice. First look: three checks were too weak. Second look, on the wait: a new package and a forced update could still get around it, and a changed platform condition went unnoticed. All fixed; it hasn't read the last fixes.


## forgejo-actions, 2026-12-26T11:50:53-08:00

<!-- ai-review -->
**AI review** of `8c374c6761`: The hash-locked dependency lists and Renovate wiring look sound, but the new platform-availability check is not covered by the new tests, and the changed `pip` invocations in `tests.yml` do not use `-I` despite the project's explicit rule that Python must not import modules from the PR checkout.

### Open

- **F1** (suggestion, `.forgejo/workflows/tests.yml:45`) Changed pip commands do not use -I: The new install and download commands run `python3 -m pip` from the PR checkout. Python adds the current directory to `sys.path` for `-m`, so a PR that adds a `pip.py` or `pip/` package can shadow the real pip module and execute code during dependency installation. The project's own comment in `gate-lint.yml` says `-I` is required everywhere for this reason. Use `python3 -I -m pip install ...` and `python3 -I -m pip download ...`, and extend the new workflow test to assert that every changed `pip` invocation uses `-I`. (Not blocking: the quote did not match the code.)
- **F2** (suggestion, `.forgejo/workflows/tests.yml:57`) Platform-availability step has no test: The new step that downloads `lint.txt` for Python 3.11-3.15 on x86_64 and aarch64 is new behaviour, but `test_tools_are_installed_from_the_lock_lists_only` only checks `pip install` commands. Add a test that asserts this download command exists with the required matrix, `--index-url`, `--require-hashes`, `--only-binary :all:`, and `-r .forgejo/requirements/lint.txt`, so removing or weakening the check fails the test suite. (Not blocking: the quote did not match the code.)

(The model's first answer was rejected (the model's answer was cut off at 40000 output tokens); this is its second, with any finding the first had that it left out.)


Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W3siaWQiOiAiRjEiLCAiZmlsZSI6ICIuZm9yZ2Vqby93b3JrZmxvd3MvdGVzdHMueW1sIiwgImxpbmUiOiA0NSwgInNldmVyaXR5IjogInN1Z2dlc3Rpb24iLCAic3RhdHVzIjogIm9wZW4iLCAidGl0bGUiOiAiQ2hhbmdlZCBwaXAgY29tbWFuZHMgZG8gbm90IHVzZSAtSSIsICJkZXRhaWwiOiAiVGhlIG5ldyBpbnN0YWxsIGFuZCBkb3dubG9hZCBjb21tYW5kcyBydW4gYHB5dGhvbjMgLW0gcGlwYCBmcm9tIHRoZSBQUiBjaGVja291dC4gUHl0aG9uIGFkZHMgdGhlIGN1cnJlbnQgZGlyZWN0b3J5IHRvIGBzeXMucGF0aGAgZm9yIGAtbWAsIHNvIGEgUFIgdGhhdCBhZGRzIGEgYHBpcC5weWAgb3IgYHBpcC9gIHBhY2thZ2UgY2FuIHNoYWRvdyB0aGUgcmVhbCBwaXAgbW9kdWxlIGFuZCBleGVjdXRlIGNvZGUgZHVyaW5nIGRlcGVuZGVuY3kgaW5zdGFsbGF0aW9uLiBUaGUgcHJvamVjdCdzIG93biBjb21tZW50IGluIGBnYXRlLWxpbnQueW1sYCBzYXlzIGAtSWAgaXMgcmVxdWlyZWQgZXZlcnl3aGVyZSBmb3IgdGhpcyByZWFzb24uIFVzZSBgcHl0aG9uMyAtSSAtbSBwaXAgaW5zdGFsbCAuLi5gIGFuZCBgcHl0aG9uMyAtSSAtbSBwaXAgZG93bmxvYWQgLi4uYCwgYW5kIGV4dGVuZCB0aGUgbmV3IHdvcmtmbG93IHRlc3QgdG8gYXNzZXJ0IHRoYXQgZXZlcnkgY2hhbmdlZCBgcGlwYCBpbnZvY2F0aW9uIHVzZXMgYC1JYC4gKE5vdCBibG9ja2luZzogdGhlIHF1b3RlIGRpZCBub3QgbWF0Y2ggdGhlIGNvZGUuKSIsICJyZXNwb25zZSI6ICIifSwgeyJpZCI6ICJGMiIsICJmaWxlIjogIi5mb3JnZWpvL3dvcmtmbG93cy90ZXN0cy55bWwiLCAibGluZSI6IDU3LCAic2V2ZXJpdHkiOiAic3VnZ2VzdGlvbiIsICJzdGF0dXMiOiAib3BlbiIsICJ0aXRsZSI6ICJQbGF0Zm9ybS1hdmFpbGFiaWxpdHkgc3RlcCBoYXMgbm8gdGVzdCIsICJkZXRhaWwiOiAiVGhlIG5ldyBzdGVwIHRoYXQgZG93bmxvYWRzIGBsaW50LnR4dGAgZm9yIFB5dGhvbiAzLjExLTMuMTUgb24geDg2XzY0IGFuZCBhYXJjaDY0IGlzIG5ldyBiZWhhdmlvdXIsIGJ1dCBgdGVzdF90b29sc19hcmVfaW5zdGFsbGVkX2Zyb21fdGhlX2xvY2tfbGlzdHNfb25seWAgb25seSBjaGVja3MgYHBpcCBpbnN0YWxsYCBjb21tYW5kcy4gQWRkIGEgdGVzdCB0aGF0IGFzc2VydHMgdGhpcyBkb3dubG9hZCBjb21tYW5kIGV4aXN0cyB3aXRoIHRoZSByZXF1aXJlZCBtYXRyaXgsIGAtLWluZGV4LXVybGAsIGAtLXJlcXVpcmUtaGFzaGVzYCwgYC0tb25seS1iaW5hcnkgOmFsbDpgLCBhbmQgYC1yIC5mb3JnZWpvL3JlcXVpcmVtZW50cy9saW50LnR4dGAsIHNvIHJlbW92aW5nIG9yIHdlYWtlbmluZyB0aGUgY2hlY2sgZmFpbHMgdGhlIHRlc3Qgc3VpdGUuIChOb3QgYmxvY2tpbmc6IHRoZSBxdW90ZSBkaWQgbm90IG1hdGNoIHRoZSBjb2RlLikiLCAicmVzcG9uc2UiOiAiIn1d -->
