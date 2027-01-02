# #224 Dependency Dashboard

- Kind: issue, state: open, by renovate, created 2026-12-20T09:16:26-08:00
- Labels: none; milestone: none

This issue lists Renovate updates and detected dependencies. Read the [Dependency Dashboard](https://docs.renovatebot.com/key-concepts/dashboard/) docs to learn more.

## Config Migration Needed

 - [ ] <!-- create-config-migration-pr --> Select this checkbox to let Renovate create an automated Config Migration PR.

## Open

The following updates have all been created. To force a retry/rebase of any, click on a checkbox below.

 - [ ] <!-- rebase-branch=renovate/gitleaks-gitleaks-8.x -->[chore(deps): update dependency gitleaks/gitleaks to v8.30.1](pulls/222)

## Detected Dependencies

<details><summary>github-actions (9)</summary>
<blockquote>

<details><summary>.forgejo/workflows/ai-review.yml (1)</summary>

 - `SisyphusMD/project-rules main`

</details>

<details><summary>.forgejo/workflows/ci.yml (2)</summary>

 - `SisyphusMD/project-rules main`
 - `SisyphusMD/project-rules main`

</details>

<details><summary>.forgejo/workflows/gate-lint.yml (2)</summary>

 - `actions/checkout v7.0.1@3d3c42e5aac5ba805825da76410c181273ba90b1`
 - `actions/checkout v7.0.1@3d3c42e5aac5ba805825da76410c181273ba90b1`

</details>

<details><summary>.forgejo/workflows/gate.yml (3)</summary>

 - `actions/checkout v7.0.1@3d3c42e5aac5ba805825da76410c181273ba90b1`
 - `actions/checkout v7.0.1@3d3c42e5aac5ba805825da76410c181273ba90b1`
 - `actions/checkout v7.0.1@3d3c42e5aac5ba805825da76410c181273ba90b1`

</details>

<details><summary>.forgejo/workflows/issue-archive.yml (1)</summary>

 - `SisyphusMD/project-rules main`

</details>

<details><summary>.forgejo/workflows/owners.yml (2)</summary>

 - `actions/checkout v7.0.1@3d3c42e5aac5ba805825da76410c181273ba90b1`
 - `actions/checkout v7.0.1@3d3c42e5aac5ba805825da76410c181273ba90b1`

</details>

<details><summary>.forgejo/workflows/review.yml (1)</summary>

 - `actions/checkout v7.0.1@3d3c42e5aac5ba805825da76410c181273ba90b1`

</details>

<details><summary>.forgejo/workflows/tests.yml (11)</summary>

 - `actions/checkout v7.0.1@3d3c42e5aac5ba805825da76410c181273ba90b1`
 - `actions/setup-python v7.1.0@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`
 - `actions/setup-python v7.1.0@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`
 - `actions/checkout v7.0.1@3d3c42e5aac5ba805825da76410c181273ba90b1`
 - `actions/checkout v7.0.1@3d3c42e5aac5ba805825da76410c181273ba90b1`
 - `actions/setup-python v7.1.0@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`
 - `actions/setup-python v7.1.0@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`
 - `python 3.15.3`
 - `python 3.15.3`
 - `python 3.15.3`
 - `python 3.15.3`

</details>

<details><summary>.github/workflows/mirror-lockdown.yml (1)</summary>

 - `dessant/repo-lockdown v5.0.2@17c2cc64a91eff426f242b05dd523c6f098889b6`

</details>

</blockquote>
</details>

<details><summary>pip-compile (2)</summary>
<blockquote>

<details><summary>.forgejo/requirements/lint.in (4)</summary>

 - `ruff ==0.17.8`
 - `yamllint ==1.38.0`
 - `pathspec ==1.1.1`
 - `PyYAML ==6.0.5`

</details>

<details><summary>.forgejo/requirements/tests.in (7)</summary>

 - `pytest ==9.2.0`
 - `coverage ==7.18.1`
 - `colorama ==0.4.6`
 - `iniconfig ==2.3.1`
 - `packaging ==26.4`
 - `pluggy ==1.7.0`
 - `pygments ==2.21.1`

</details>

</blockquote>
</details>

<details><summary>regex (2)</summary>
<blockquote>

<details><summary>.forgejo/workflows/gate-lint.yml (1)</summary>

 - `gitleaks/gitleaks 8.28.0` → [Updates: `8.30.1`]

</details>

<details><summary>shared/packaging/shellcheck-all.sh (1)</summary>

 - `koalaman/shellcheck v0.12.0@sha256:58f379f5dc85dd049c9795f66706745f7cf9c8638f5149f4a5b87c0d42de4149`

</details>

</blockquote>
</details>
