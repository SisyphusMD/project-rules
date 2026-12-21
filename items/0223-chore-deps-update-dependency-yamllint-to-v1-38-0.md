# #223 chore(deps): update dependency yamllint to v1.38.0

- Kind: pull, state: closed, by renovate, created 2026-12-20T09:16:24-08:00
- Labels: merge-queue; milestone: none
- refs/pull/223/head -> main, merged: True

This PR contains the following updates:

| Package | Change | [Age](https://docs.renovatebot.com/merge-confidence/) | [Confidence](https://docs.renovatebot.com/merge-confidence/) |
|---|---|---|---|
| [yamllint](https://github.com/adrienverge/yamllint) | `1.37.1` → `1.38.0` | ![age](https://developer.mend.io/api/mc/badges/age/pypi/yamllint/1.38.0?slim=true) | ![confidence](https://developer.mend.io/api/mc/badges/confidence/pypi/yamllint/1.37.1/1.38.0?slim=true) |

---

### Release Notes

<details>
<summary>adrienverge/yamllint (yamllint)</summary>

### [`v1.38.0`](https://github.com/adrienverge/yamllint/blob/HEAD/CHANGELOG.rst#1380-2026-01-13)

[Compare Source](https://github.com/adrienverge/yamllint/compare/v1.37.1...v1.38.0)

- Add support for Python 3.14, drop support for Python 3.9
- Require pathspec ≥ 1.0.0
- Config: Follow gitignore implementation in `yaml-files` and `ignore`
- Config: Use "mapping" instead of "dict" for user-facing errors
- Rule `indentation`: Fix error message for `check-multi-line-strings`
- Rule `quoted-strings`: Add `quote-type: consistent`
- Docs: Update the name of BSD ports
- Docs: Enhance wording of recursive directory lint in README
- Docs: Add Alpine Linux installation instructions in README

</details>

---

### Configuration

📅 **Schedule**: (UTC)

- Branch creation
  - At any time (no schedule defined)
- Automerge
  - At any time (no schedule defined)

🚦 **Automerge**: Disabled by config. Please merge this manually once you are satisfied.

♻ **Rebasing**: Whenever PR is behind base branch, or you tick the rebase/retry checkbox.

🔕 **Ignore**: Close this PR and you won't be reminded about this update again.

---

 - [ ] <!-- rebase-check -->If you want to rebase/retry this PR, check this box

---

Refs #67: the standing issue for dependency updates, which the issue-link check requires every pull request to name.
<!--renovate-debug:eyJjcmVhdGVkSW5WZXIiOiI0NS40NC40IiwibGFiZWxzIjpbIm1lcmdlLXF1ZXVlIl0sInRhcmdldEJyYW5jaCI6Im1haW4iLCJ1cGRhdGVkSW5WZXIiOiI0NS40NC40In0=-->


## forgejo-actions, 2026-12-20T09:16:57-08:00

<!-- ai-review -->
**AI review** of `c5699774e3`: Clean single-line Renovate bump of yamllint 1.37.1 → 1.38.0 in the gate-lint workflow. The PR references the standing dependency-update issue #67, the diff is one line, and the existing lint job exercises the new version. No problems found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
