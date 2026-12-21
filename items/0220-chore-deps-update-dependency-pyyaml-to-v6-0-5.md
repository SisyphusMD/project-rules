# #220 chore(deps): update dependency pyyaml to v6.0.5

- Kind: pull, state: closed, by renovate, created 2026-12-20T09:16:13-08:00
- Labels: merge-queue; milestone: none
- refs/pull/220/head -> main, merged: True

This PR contains the following updates:

| Package | Change | [Age](https://docs.renovatebot.com/merge-confidence/) | [Confidence](https://docs.renovatebot.com/merge-confidence/) |
|---|---|---|---|
| [pyyaml](https://pyyaml.org/) ([source](https://github.com/yaml/pyyaml)) | `6.0.3` → `6.0.5` | ![age](https://developer.mend.io/api/mc/badges/age/pypi/pyyaml/6.0.5?slim=true) | ![confidence](https://developer.mend.io/api/mc/badges/confidence/pypi/pyyaml/6.0.3/6.0.5?slim=true) |

---

### Release Notes

<details>
<summary>yaml/pyyaml (pyyaml)</summary>

### [`v6.0.5`](https://github.com/yaml/pyyaml/releases/tag/6.0.5)

[Compare Source](https://github.com/yaml/pyyaml/compare/6.0.4...6.0.5)

#### What's Changed

- Address merge keys regressions from 6.0.4, expanded test suite with community assists (thanks to [@&#8203;franklesniak](https://github.com/franklesniak) and [@&#8203;Voxterrae](https://github.com/Voxterrae)).
- Limit base60 int parsing via `SafeConstructor._max_base60_places`, default 1000. (CVE-2026-142207)

**Full Changelog**: <https://github.com/yaml/pyyaml/compare/6.0.4...6.0.5>

### [`v6.0.4`](https://github.com/yaml/pyyaml/releases/tag/6.0.4)

[Compare Source](https://github.com/yaml/pyyaml/compare/6.0.3...6.0.4)

#### What's Changed

- Added support for Python 3.15.
- Dropped support for EoL Python 3.8, 3.9.
- Fixed exponential merge key expansion ([#&#8203;937](https://github.com/yaml/pyyaml/issues/937)).
- Exposed libyaml 0.2.6 recursion control API ([#&#8203;1010](https://github.com/yaml/pyyaml/issues/1010)) - no-op when missing.
- Bumped wheel builds to libyaml 0.2.6.

**Full Changelog**: <https://github.com/yaml/pyyaml/compare/6.0.3...6.0.4>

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


## forgejo-actions, 2026-12-20T09:16:31-08:00

<!-- ai-review -->
**AI review** of `7ab3b3d1bd`: Clean single-line Renovate bump of PyYAML from 6.0.3 to 6.0.5 in the test workflow, correctly referencing the standing dependency-update issue #67. No issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
