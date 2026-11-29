# #160 Make the shared workflows' runner label selectable with a fallback

- Kind: issue, state: closed, by cody, created 2026-11-28T13:10:36-08:00
- Labels: status:ready, type:feature; milestone: none

The three shared workflows (gate.yml, gate-lint.yml, review.yml) hardcode `runs-on: ubuntu-latest`. On forgejo.bryantserver.com they mostly wait (gate jobs average 4 s; the AI review waits on the Studio LLM) and occupy heavy runner slots. A light runner pool is planned in bryantserver/k8s, but these workflows are also consumed on forgejo.humblepixels.com, which will not have it.

Plan: `runs-on: ${{ vars.LIGHT_RUNNER || 'ubuntu-latest' }}` on the jobs of those three workflows. Verified on Forgejo 17.0.2 (2026-11-28, throwaway repos) that the expression resolves inside a reusable workflow to the repo variable when set and to ubuntu-latest when unset or empty. An instance with no variable behaves exactly as today.

## cody, 2026-11-28T13:48:13-08:00

PR opened (#161). Verified on Forgejo 17.0.2 that runs-on with vars.LIGHT_RUNNER || 'ubuntu-latest' resolves in a reusable workflow, including cross-repo (caller's variable). Not merged.
