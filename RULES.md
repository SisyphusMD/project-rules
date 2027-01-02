# Project rules

These rules apply to every repository whose owner keeps a `.project-rules` manifest, public or
private, and to everyone who works in one: the maintainer, agents working for the maintainer, and
outside contributors. The manifest is `env.json` in the owner's `.project-rules` repository on
the same git host, public under a public owner and private under a private one. It holds only the
owner's own decisions (what visibility its repos may have, where they mirror, who decides, its AI
review policy); the git host's addresses (model endpoint, package and release mirrors) are the
owner's Actions variables, and the shared workflows fail closed without a valid manifest or with a
variable unset. A repo's
`CONTRIBUTING.md` adds what is specific to it (how to run its tests, what counts as a test there,
its safety-critical code). It never loosens a rule; exceptions are listed at the end of this file
and nowhere else. How code, tests and docs are written is in [conventions/][conventions].

## Issues and decisions

1. **No work without an issue.** A request, idea or tangent becomes an issue, or a comment on
   an existing one, before anything is built. A request raised mid-task is filed, its number
   given, and the current task resumes.
2. **Decisions are issue comments**, one per comment: `Decision: <what>. Why: <why>.` then
   `Decided by: <who>, <YYYY-MM-DD>.` The maintainer decides (on a shared project, its named
   owners: the manifest's `decided_by`). Anyone may propose; an agent's own technical call is a comment labelled
   `Technical call:` so it is easy to revisit.
3. **Decisions that shape a whole system** also get a record in `docs/decisions/NNNN-*.md`
   linking its issue. A record is never edited after merge; a later one supersedes it.
4. **The roadmap is the issue list.** Ideas not ready to build carry `roadmap`; phases are
   milestones. Dependencies are explicit: `Depends on #n` in the body and `status:blocked`
   until it merges, then `status:ready`.
5. **One owner at a time.** Before starting an issue, set `status:in-progress` and comment who
   has it. Work starts from the open issues and their latest comments, never from memory, and
   ends with one status comment per issue it touched. An issue may carry a `Check:` line, a
   command that exits 0 once the work is done: read it before running it, and say in that comment
   what it printed.

## Pull requests

6. **Every change lands as a pull request** into a protected `main`, and its description names
   its issue: `Closes #n`, or `Closes owner/repo#n` for an issue in another repo. A repo may
   name a preview branch in its `CONTRIBUTING.md` (a client site's `staging`, say). Changes,
   Renovate's included, then land on that branch the same way, and `main` takes only promotion
   pull requests that pin a commit which passed the preview branch's checks and was approved.
7. **One concern per PR.** Every hunk maps to the issue or to something the change cannot work
   without. Independently useful fixes, cleanups or speedups are separate PRs, even when they
   touch the same file. A list of audit findings is not one PR.
8. **The smallest correct diff.** Keep added and deleted lines both small: no unrelated
   cleanup, renaming, reformatting, new abstractions or drive-by refactors. Follow the repo's
   existing patterns over personal style. A PR over 400 changed lines, excluding tests
   and lockfiles and counting each whole-file deletion as one line, fails `Diff size` unless
   its description says `Large diff: <reason>` (generated code, for one), which the AI review
   judges. The AI review's own diff limit also counts the deletion summary in place of the
   file's contents, and over that limit it leaves out lockfile contents and says so.
9. **Describe the actual change.** Lead with the trigger, what went wrong and what happens
   now; say what the new test rejects, not how many tests passed. No stock intros, summaries
   or claims like "improves reliability" without the specific behaviour. **No AI attribution**:
   commit messages and trailers, PR titles and descriptions, and issue and PR comments carry no
   `Co-Authored-By` for an assistant, no "Generated with …" line, no 🤖 and no AI tool named as
   an author. Whoever submits the change is its author and answers for every line. The
   `Issue link` check also fails a PR whose title, description or commits break this; text in
   backticks is a quotation, and Renovate's descriptions are not read. Nothing checks comments. The required
   AI review's own comments and a rule 2 `Technical call:` label are not attribution.
10. **Docs change in the same PR** as the behaviour they describe. Comments and docs state only
    what the code guarantees: limits as upper bounds, no timing the code does not enforce.
11. **Run the repo's declared checks before opening the PR**, plus the linter for each changed
    file type (actionlint for workflows, shellcheck for shell, markdownlint for docs).

## Tests

12. **Every feature or fix ships with tests.** A bug fix includes a test proven to fail
    without the fix: run it against the old code, then the new, and check the failure comes
    from the defect, not broken setup. Assert what the real code produces, not a value the
    test or its mock supplied. Pin time zones and env flags the test depends on. A check that
    has never been seen to fail is not evidence ([conventions/code.md][code]).
13. **Coverage stays at 99%** (branch coverage) overall and **100%** on the safety-critical
    code the repo's `CONTRIBUTING.md` names. `# pragma: no cover` needs a reason on its line.
    Where code can only be tested on real hardware, `CONTRIBUTING.md` says what counts as its
    test and how it runs.
14. **Check the bug classes reviews keep catching** wherever they apply: lease or claim expiry
    and overlapping runs, DST and time zones, route-prefix collisions, giving up after one
    transient failure, and the status codes and input validation of every endpoint touched.

## Review and merge

15. **Required checks**: `Issue link`, `Tests with code`, `Diff size`, `Copies match`, `Lint`,
    `Secrets` and `AI review`, plus the repo's own tests and coverage. They run the workflow on the
    protected branch the PR targets (`pull_request_target`) and the gate scripts on
    project-rules' `main`, never run the PR's code, and fail closed, so a PR cannot weaken the
    check that judges it. `Lint` runs ruff by the PR's own rules and, when the PR changes those, by
    the ones it started from on `main` too. Only that second run is skipped for a change to the rules
    alone, or for `Lint rules: <reason>` in the description, which the AI review judges. A repo that merges through the [merge queue][merge-queue] also
    requires `gitea-mq`, the queue's own status (rule 18), which is not one of these gates.
    `AI review` is required unless the owner's manifest exempts it citing
    an open issue, the one that brings the review back; the check then passes and names that
    issue. When the owner also sets a strong route (its Actions variables `LLM_URL_STRONG` and
    `MODEL_STRONG`), a PR labelled with one of the high-risk kinds in [risk-kinds.json][risk-kinds]
    is reviewed there, and so is any PR whose primary model has not started answering in time; the review
    says which route it took. Whoever opens a PR sets the matching label whenever the change
    carries one of those risks (an agent: whenever it would use the cross-model review for its
    own commit); an author who cannot set labels names the risk in the description, and a
    maintainer sets the label before merging. A label added once the review has started, even while it
    runs, needs a reply on the PR to re-route it.
16. **AI review findings** need a changed file and line to block. Each new
    blocker must include a `quote` copied from the file, using the old
    version for deletions. For a missing test or check, quote the changed
    line that needs it. The reviewer ignores whitespace and corrects the
    line for a nearby or unique match. A mismatch gets one retry with
    nearby source lines, shared with the retry for malformed answers.
    Only a quote absent from all relevant versions becomes a suggestion
    with a note in the comment. Ambiguous matches and unreadable files
    keep the finding blocking. Earlier blockers skip the quote check.
    A suggestion must pass it to become a blocker.

    Fix what is real and push. When a finding is wrong, reply on the PR
    with the reason (the code is correct, the case cannot occur, a decision requires it, or
    the cost outweighs the risk); it re-reviews. Taste and "temporary" are not reasons. A
    blocking finding it keeps goes to the maintainer; never route around it. A push that
    changes nothing the reviewer reads, such as an update from `main`, keeps a passing review.
17. **Read the whole review** (every comment, finding and check) before reporting its outcome.
18. **Merge one PR at a time**, then clean up once `main` provably contains the PR's head. On a
    repo that merges through the merge queue, merging is a maintainer adding the `merge-queue`
    label (or Renovate adding it to an update its config queues, per [adopting][merge-queue]): the
    queue tests the PR merged onto the current `main` on a `gitea-mq/<n>` branch and merges it
    once the checks pass there, one PR at a time. The cleanup:
    delete its branch on the server and locally, prune, fast-forward every local `main`
    checkout, remove the worktrees and scratch files the work used, move the issues it
    unblocked to `status:ready`, and leave the status comment on its issue. Never delete a
    branch `main` does not contain; ask instead.
19. **`main` is protected**, and so is a preview branch: no direct pushes, admins included; the
    branch must be up to date; 0 approvals, because the checks and the AI review are the gate.
    On a repo that merges through the merge queue, the branch need not be up to date, because
    the queue tests each PR merged onto the current `main`, one at a time, and `main` moves only
    through it; `gitea-mq/**` is never protected.
20. **Break-glass.** When a required check cannot run (its model host or the runners are down),
    the maintainer removes only that check from `main`'s required list, merges what is urgent,
    puts it back, and comments on the issue what was merged without it. When the merge queue is
    down, the check removed is `gitea-mq`, and the branch must be up to date again until it is
    back, so what lands is still what CI tested. When the git host itself is down nothing merges
    at all.

## Every repo

21. **A repo's primary is the git host it lives on**, push-mirrored to every mirror in its owner's
    manifest (`mirrors`), synced on every commit, with a nightly `issue-archive` branch that
    carries its issues and PRs there too, because mirrors carry git only. Its visibility is the
    one the manifest's `visibility` sets for the owner; a nightly check flags any repo the world
    can see under a private owner, and a public manifest that still names a host address. A public repo's GitHub
    copy is a read-only mirror: issues and pull requests are opened on the primary, and the
    mirror-lockdown workflow closes any pull request opened there with a pointer to it.
22. **A `CONTRIBUTING.md` and a `SECURITY.md`.** The first points here, from
    [templates/CONTRIBUTING.md][contributing-template]; the second is copied from
    `templates/SECURITY.md`, so vulnerabilities are reported privately. The AI review reads
    these rules from project-rules' `main`, so no repo keeps a copy of this file.
23. **A public repo's checks never see private data.** Its CI reads other repos anonymously, so
    a linked private issue is reported as not found rather than quoted in a public log or
    review.

## Changing these rules

A PR to this repo that closes an issue here, with the maintainer's decision recorded on it.

## Exceptions

| Who or what | Exception | Decided |
| --- | --- | --- |
| Security fixes | Until the fix is released, the issue lives in a private repo (linked as `Closes owner/repo#n`, rule 23) and the PR describes the change, not how to exploit it | #62 |
| Memory sync | [Automatic memory sync](#automatic-memory-sync) | #101 |

### Automatic memory sync

The sync identity may fast-forward `main` in the one private repository
designated by the maintainer under #101. It must use a write credential scoped
to that repository and verify that its commits contain only memory notes and
their indexes. The sync checks changed files for credentials before pushing.
This is an exception to the issue and PR path in rules 1, 6, and 19. Changes to
tools, scripts, workflows, hooks, shared or local settings, and instructions
follow the issue and PR path.

<!-- Absolute, not relative: the AI review reads this file outside this repo, where a relative
     link points at nothing. tests/test_rules_links.py checks that this repo's targets exist. -->
[conventions]: https://forgejo.bryantserver.com/SisyphusMD/project-rules/src/branch/main/conventions/
[code]: https://forgejo.bryantserver.com/SisyphusMD/project-rules/src/branch/main/conventions/code.md
[contributing-template]: https://forgejo.bryantserver.com/SisyphusMD/project-rules/src/branch/main/templates/CONTRIBUTING.md
[risk-kinds]: https://forgejo.bryantserver.com/SisyphusMD/project-rules/src/branch/main/risk-kinds.json
[merge-queue]: https://forgejo.bryantserver.com/SisyphusMD/project-rules/src/branch/main/docs/adopting.md#the-merge-queue
