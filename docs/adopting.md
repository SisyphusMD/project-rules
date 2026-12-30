# Bringing a repo under these rules

## A new project

1. Settle the plan with the maintainer, one question at a time.
2. Create the repo with a README saying what the project is, `docs/plan.md`, `docs/decisions/`,
   issue templates (feature, spike, decision, bug: copy [this repo's](../.forgejo/issue_template/)),
   a `CONTRIBUTING.md` from [the template](../templates/CONTRIBUTING.md), a `SECURITY.md` from
   [its template](../templates/SECURITY.md), a `CHANGELOG.md` that names Keep a Changelog
   and SemVer and starts with an `Unreleased` section, and a
   `LICENSE` chosen as [the conventions](../conventions/code.md#5-state-the-licence-and-why-it-follows-from-who-consumes-you) say.
3. Create the labels and milestones, file one pinned "plan and decision log" issue with every
   planning decision as a comment, and split the plan into issues with dependencies. The labels
   the templates and the rules use: `type:feature`, `type:spike`, `type:decision`, `type:bug`,
   `type:chore`, `status:needs-decision`, `status:ready`, `status:in-progress`, `status:blocked`.
   Forgejo drops a template label the repo does not have, so create them before the first issue.
4. Bring it in as below.

## An existing repo

0. **The owner's manifest**: an owner's first repo needs a `<owner>/.project-rules` on the
   same git host, private under a private owner and public or private under a public one, with an
   `env.json` that `python3 -I .forgejo/scripts/manifest.py check env.json` accepts: `visibility`
   (`"public"` or `"private"`: what its repos may be), `mirrors` (the push-mirror URLs),
   `decided_by` (rule 2's deciders, such as `"Cody and Anna"`), `bot_email` (the owner's noreply
   committer address) and `ai_review` (`"required"`, or `{"exempt": "owner/repo#n"}` citing the
   open issue that brings the review back, rule 15). Every owner on the host without an exemption
   has `"required"`, or this repo's `Owners` check fails. Add the owner to `OWNERS` in this repo's
   `owners.yml`.
   - **The host variables**: the owner also sets the git host's addresses as owner-level Actions
     variables, copied from another owner on that host: `PACKAGE_INDEX` (the PyPI simple index),
     `RELEASE_MIRROR` (a GitHub releases mirror, no trailing `/`) and, unless AI review is exempt,
     `LLM_URL` (the chat-completions endpoint). They stay out of the manifest so a public owner's
     manifest names no internal host, and a job fails closed when one it needs is unset.
   - **The strong route** (optional): `LLM_URL_STRONG` and `MODEL_STRONG`, set together, name a
     keyless proxy to a subscription model and the model it serves (rule 15). An owner without
     them reviews on `LLM_URL` alone. An owner whose code may not go to that subscription (a
     client's or a business's repos on a personal plan) leaves them unset.
   - **Risk labels**: every repo gets one label per kind in [risk-kinds.json](../risk-kinds.json),
     named by its `label` and described by its `meaning`, so a PR can be marked high-risk (rule 15).
   - **The manifest reader**: the jobs read the manifest with the `project-rules-reader` bot's
     token, never the job token, which cannot read another private repo, so a public manifest
     needs it too. The bot has no other
     access: in an organization it is the only member of a `project-rules-reader` team with read
     on `.project-rules` alone; under a user it is a read collaborator on `.project-rules`. The
     owner keeps its token as the Actions secret `PROJECT_RULES_TOKEN` (an organization secret, or
     a user secret for a user), and the callers map it in.
   - **Rotating it**: the bot is a restricted account with no password, so it sees only what it
     is granted and no one signs in as it. A site admin mints the new token on the git host
     (`forgejo admin user generate-access-token --username project-rules-reader --scopes
     read:repository --token-name project-rules-manifests-<date>`, a new name each time),
     sets it as every owner's `PROJECT_RULES_TOKEN`, dispatches this repo's
     `Owners` workflow, checks that it read each owner, then deletes the old token from the
     bot's account. A leaked token reads the manifests and nothing else.
1. **Mirror**: a push mirror to each of the manifest's `mirrors` and the nightly `issue-archive` branch (rule 21).
   A public repo also copies [`mirror-lockdown.yml`](../.github/workflows/mirror-lockdown.yml)
   to `.github/workflows/`, and its GitHub copy has Actions on, limited to that one action, with
   a read-only default token.
2. **Workflows**: copy this repo's `.forgejo/` workflows except `tests.yml`, `owners.yml`, `gate.yml`,
   `gate-lint.yml`, `review.yml` and `archive.yml`, and its issue templates, in, and create the
   labels listed above. A repo that still has `.forgejo/scripts/issue-archive.py` deletes it.
   The gate's `Copies match` check fails a PR when a copy has fallen behind main: the callers must
   match apart from comments, the allowances below and one preview branch beside `main` in
   `ci.yml` (their name, triggers, schedule and concurrency are fixed), the issue templates may
   reword their prompts but keep `name` and `labels`, and a public repo's `mirror-lockdown.yml`
   matches byte for byte. So does [`run-boxed.sh`](../.forgejo/scripts/run-boxed.sh), which only a repo that
   uses it copies: it runs a command in a container, and its header explains the options. The image is
   that repo's own `.forgejo/box-image`, one line with a digest, which its Renovate updates once it has a rule for that file.
   When main changes a copied file, every repo copies it again, and the
   change ships with that rollout: a re-copy PR is ready in every repo and merges right after it,
   because the required check blocks every PR in a repo whose copies are behind. `ci.yml`, `ai-review.yml` and `issue-archive.yml` are only callers: their
   jobs run from this repo's `main` (`gate.yml`, `gate-lint.yml`, `review.yml`, `archive.yml`), and
   so do the gate scripts, `.forgejo/scripts/issue-archive.py` and the `RULES.md` the AI review reads; the
   jobs take the package
   index, release mirror and model endpoint from the owner's Actions variables and the bot address
   from its manifest, read with `PROJECT_RULES_TOKEN`. A repo whose secret `ISSUE_READ_TOKEN` is not a
   read:issue token drops that mapping from both callers rather than hand the jobs something else.
   A repo with its own Lint and Secrets jobs keeps them and drops the `shared-lint` call, so no
   check name is posted twice. Whatever lands on this repo's `main` runs as trusted code in every
   such repo's `pull_request_target` runs, with that repo's job token.
   The jobs of `gate.yml`, `gate-lint.yml`, `review.yml` and `archive.yml` are short and need no Docker, so they run on
   `${{ vars.LIGHT_RUNNER || 'ubuntu-latest' }}`: a git host with a pool of light runners sets the Actions
   variable `LIGHT_RUNNER` to that pool's label, on the repo or on its owner, and a host without one
   leaves it unset and keeps `ubuntu-latest`.
3. **`SECURITY.md`** from [the template](../templates/SECURITY.md), so a vulnerability is reported
   privately rather than in a public issue.
4. **`CONTRIBUTING.md`**: how its tests run, what counts as a test, its safety-critical code,
   its own required checks, its break-glass steps, what it promises not to break, its releases, and
   its licence with the reasoning. Add `LICENSE` and `CHANGELOG.md` if they are missing.
5. **Protect `main`**, and a preview branch if the repo names one (rule 6), whose name then also
   goes in `ci.yml`'s `pull_request_target` branches (Forgejo runs the callers from the branch
   a PR targets, so the preview branch carries them too), once the workflows are on it: no direct
   pushes, admins included, branch up to date (until the repo joins the
   [merge queue](#the-merge-queue)), 0 approvals, and every required check from the
   rules with the exact context name Forgejo reports (`CI / <job> (pull_request_target)`, `AI review`). Never require the
   calling jobs' own checks (`CI / shared-gate`, `AI review / shared-review` and so on): one passes
   when the jobs it calls are skipped. A
   `pull_request_target` workflow does not run on the PR that adds it, so prove each new check
   on the next PR, one passing run and one deliberate failure, before requiring it. A
   misnamed required check blocks every PR. Set up [releases from protected main](releasing.md)
   before blocking direct pushes on a repository that publishes releases.
6. Leave `issue-archive` unprotected: Forgejo refuses the Actions token's push to a protected
   branch, and the branch is regenerated nightly.
7. **Vendoring**, for a project that ships releases: run `tools/vendor.py` against it, write its
   `packaging/project.env`, and add `python3 packaging/check-standard-sync.py` to its CI.

## The merge queue

A git host may run a merge queue: a build of [gitea-mq](https://github.com/Mic92/gitea-mq)
patched to give the merge branch its own list of required checks, run by the host's
maintainer. A PR labelled
`merge-queue` by a trusted account (a maintainer, or the Renovate account where the queue
trusts it; see step 2) is tested merged onto the current `main` on a `gitea-mq/<n>`
branch, and the queue merges it (always a merge commit) once the checks pass there, one PR at a
time. On that merge branch the queue drops the PR-only gates (`* (pull_request_target)` and
`AI review`, which Forgejo still enforces on the PR itself) and reads every other required
check under the `push` event: `Tests / test (pull_request)` is required there as
`Tests / test (push)`. When nothing is left to require there (every required check is a
PR-only gate), the queue never merges the PR and reports no error: step 1 is the cure.

The label goes only on a PR whose head is a real branch in the repo, never on one from a fork or
sent with AGit (`refs/for/main`), which names this repo as its head but is just as untrusted. The
merge branch's tests run as a push, so the guards that keep outside code off the runners on
`pull_request` do not apply there. An outside PR therefore never merges as it is: a maintainer who
has read it pushes it to a branch in the repo, opens a PR from there and closes the original.

A repo joins in this order, each step only once the one before it holds:

1. **Its own tests run on the merge branch** (the repo's maintainer). The repo's own test
   workflow (not the copied
   callers, which stay as they are) also runs on `push` to `gitea-mq/**`, and each required
   job runs there rather than skipping: gitea-mq, reading the merge branch, counts a `skipped`
   status as passing (Forgejo's protection at merge time is a separate check), so a job whose
   `if:` only matches the `pull_request` event would pass a merge branch untested.
   Give such a job an equivalent for the push event, and a concurrency group that does not
   collapse every push into one. Prove it on a `gitea-mq/<n>` branch push before step 3.
   Renovate stops merging its own pull requests there (no `automerge`), since its direct
   merge would be refused once step 3 lands.
2. **The bot and the queue** (the queue's maintainer). `gitea-mq-bot` is a write
   collaborator, and on `main`'s merge whitelist beside the maintainer; it needs no admin. The
   repo gets the `merge-queue` label and a Forgejo webhook for pull request events to the
   queue's in-cluster address, signed with the queue's webhook secret from where the queue's
   deployment reads it (the bot cannot create the webhook without admin). The repo is added to
   `GITEA_MQ_REPOS` in the queue's deployment, and the Renovate account is among its trusted
   labellers (`GITEA_MQ_MERGE_LABEL_TRUSTED`); otherwise the queue ignores the label Renovate
   adds.
3. **Protection** (the repo's maintainer). `gitea-mq` joins the required checks, sent with
   the full existing list, and "block outdated branch" goes off (rule 19). From then on every
   open PR, and every tool that merges in the repo, merges by the label, since a direct merge
   is refused while `gitea-mq` has not passed. Renovate takes the place of its old `automerge`
   with a `packageRules` entry adding `addLabels: ["merge-queue"]` on the same update types,
   carrying the same exclusions as any rule that holds a dependency back (`automerge: false`
   further down does not take a label away), so Renovate never queues a held update; a person
   labels it once the check it is held for is done. A dependency update queued while a release PR
   waits can overtake it ([releasing](releasing.md)), so prepare a release when no labelled
   Renovate update is open.
4. **Prove it** with one PR that is behind `main`: it is tested on `gitea-mq/<n>`, merged by
   `gitea-mq-bot`, and `main` then contains its head.

Never protect `gitea-mq/**`: the queue pushes and deletes those branches. When the queue is
down, break-glass (rule 20) removes `gitea-mq` from the required checks and turns "block
outdated branch" back on until it is back.
