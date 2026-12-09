# #209 Run the PR checks on merge-queue branches

- Kind: issue, state: closed, by cody, created 2026-12-07T20:18:06-08:00
- Labels: none; milestone: none

The repo is joining the house merge queue (cody/agents#826, step 1 of "The merge queue" in docs/adopting.md).

On a `gitea-mq/<n>` merge branch the queue requires every non-PR-only check under the `push` event, so the four `Tests / ... (pull_request)` jobs must run and pass on `push` to `gitea-mq/**`. Today `tests.yml` triggers only on main and tags, so those jobs would never report there.

Plan:
- `tests.yml` also runs on push to `gitea-mq/**` (the jobs' `if:` already passes for a push; nothing publishes, since the release steps key on tags).
- `.renovaterc.json`: the automerge rule becomes `addLabels: ["merge-queue"]` on the same update types, excluding the held shellcheck and gitleaks pins.
- CONTRIBUTING and CHANGELOG say so.
- Prove it on a `gitea-mq/proof-<n>` push.
