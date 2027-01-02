# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project adheres
to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

- The `Issue link` check also fails a pull request that credits an AI tool (rule 9) in its title, its description or a
  commit: a co-author trailer, a "Generated with" line, the robot emoji, or the tool as a commit's author. Quote an
  example in backticks (#81).
- The `Tests` workflow fails when a line or branch of a gate script, `tools/vendor.py` or `tools/check.py` is not
  tested, and the last untested ones now are (#9, #273).
- The AI review is told today's date. It took the date of a release made on January 1 for a future placeholder and
  blocked the release (#270).
- The AI review does not read a pull request again when nothing it reads has changed since it last passed, as when a
  branch is only updated from `main`. One in five reviews in six busy repositories was such a repeat. It also no longer
  reads the Dependency Dashboard's text, which changes with nearly every merge (#180).
- `packaging/push-tag.sh` no longer puts a token on the command line of git or curl, where any process on the machine
  could read it. Pass `-` as the token and set `TOKEN` in the environment to keep it off the script's own command line
  too. A token as the argument still works (#195).
- `conventions/shell-and-workflows.md` said a skipped required check blocks a merge. Forgejo counts it as passed, so a
  required job behind a path gate is now written to run when the gate fails (#188).
- The AI review no longer takes an answer as a verdict when the model server ended it for an unusual reason, such as a
  content filter. The check fails with `AnswerEndedEarly` (#106).
- The AI review reports a model server that stops partway through refusing the answer format as a stall. It used to say
  only `TimeoutError`. When the server refuses a retry for another reason, the check shows that reason again (#179).
- `tools/vendor.py` refuses to write through a symlinked folder or a symlinked `STANDARD.lock`, which could put the
  shared files outside the repo (#47).
- `check-standard-sync.py` fails on a `STANDARD.lock` that lists no files. It used to report such a repo as in sync
  with nothing checked. `tools/vendor.py` stops when its own checkout has no shared files, instead of emptying the
  repo it writes to (#48).
- `docs/adopting.md`: the `merge-queue` label goes only on pull requests from a branch in the repo, never on one from a
  fork or sent with AGit, whose code would run on the merge branch without the usual guards (#211).
- The issue archive no longer trusts an answer with parts missing. It asks again, and fails the run if the answer stays
  incomplete, instead of saving a shortened archive (#235).
- The Lint check judges a pull request that changes ruff's rules by the ones on main too. To loosen a rule, merge that
  change first, on its own, or say `Lint rules: <reason>` in the description, which the AI review judges. Ruff also
  reads tracked files that `.gitignore` names, and never repairs a file (#87).
- The Secrets check finds a secret that the pull request hides from it. It used to pass one in a file that a
  `.gitattributes` file calls binary, in a file with a zero byte, in the merge commit itself, or on a line with
  gitleaks' allow comment. It also passed when git failed and nothing was scanned. It now looks for made-up secrets
  hidden in those ways first, and fails if it misses one. A repo that needs an exception lists it in its
  `.gitleaksignore` or `.gitleaks.toml` on main (#87).
- The AI review no longer takes a draft from the model's leaked reasoning for its verdict. A verdict must be the whole
  answer, or all that follows a `</think>`; anything else is asked for once more in a strict format, as an unreadable
  answer already was (#107).
- The feature and bug templates have an optional `Check:` line: a command that exits 0 once the work is done. Repos
  may add it to their copies; `Copies match` does not require it (#184).
- `check-doc-links.py` passes Lint in a repo without a ruff config, where ruff's defaults refused its short `re` flag
  names (FURB167, #85).
- The AI review no longer refuses a pull request that is over its size limit only because of a lockfile. It leaves the
  lockfile's lines out, using Diff size's list of names, and its comment names the file it did not read (#92).
- The shared jobs no longer follow a redirect on a git command that sends a token. Git keeps the token when it follows
  one, so another host could have received it (#246).
- The nightly issue archive sends its job token only to its own git host, on the commands that need it. It was a global
  git setting, which git sends to every host it contacts (#56).
- New shared script `.forgejo/scripts/run-boxed.sh`: it runs a command in a container with the commit's files and,
  if asked, packages from hash-locked lists. A repo that uses it copies it, and `Copies match` compares the
  copy byte for byte. A repo without a copy needs nothing (#242).
- `check-forgejo-ci.sh` and `check-rc-install-matrix.sh` ask for one page of runs. Without a page Forgejo ignores the limit and loads every run of the repository into memory, which can take the server down (#240).
- The Lint job and this repo's tests install their tools from hash-locked lists in
  `.forgejo/requirements`, dependencies included. This repo's tests install the pull request's
  list, so an update is tried here before every repo gets it (#238).
- AI review checks new blockers against the code they quote. If the reviewer
  misreads an index and still quotes it incorrectly after one retry, the
  finding stays visible as a suggestion. Earlier blockers, ambiguous
  matches and unreadable files still block the review (#236).
- The nightly issue archive no longer loses a night to one server error: each API read is retried on a 5xx, a 429, a timeout or a dropped connection, with growing waits over about a minute. Each run also waits a per-repo offset of up to 10 minutes before exporting, because every repo starting in the same minute ran the git host out of database connections, and the job's time limit is 30 minutes to match (#233).
- AI review no longer reports the state of CI, a merge queue or its own check as a finding, and withdraws one it made earlier. Such a finding blocked a PR for good, because no commit could clear it (#231).
- `published-release.py` lints clean in consumers that enable ruff's TRY004, and this repo now enforces that rule on shared files (#229).
- New shared helper `published-release.py`: a publish job runs it before building, so rerunning the job for a version that is already published reuses that image instead of pushing a second one over it (#227).
- `Tests with code` and `Diff size` count a `test-*` file as a test, as they count `test_*`. Changing an alert rule with its `scripts/test-*.py` test was reported as "Code changed without tests", with the test listed as code. `Diff size` also gets the Swift test paths `Tests with code` already had, and a test holds the two lists together (#225).
- Whole-file deletions count as one summary line in `Diff size`. AI review uses a short deletion summary with the path, mode, old blob ID and removed line count when available, so a large deletion can pass both checks and still receive a finding (#212).
- `Tests with code` counts Swift tests: a Swift package's `Tests/` directory, and a `*Tests.swift` or `*Test.swift` file as an Xcode test target keeps them. Directory and file names still match exactly, case included, so `Testing/` or `TestKit/` stay code. An iOS change shipping its tests was reported as "Code changed without tests", with the test files listed as code (#207).
- Ready for the gitea-mq merge queue: `tests.yml` also runs on pushes to `gitea-mq/**`, where the queue requires its jobs under `(push)`, and Renovate labels its patch, minor and digest updates `merge-queue` instead of merging them itself, leaving the held shellcheck and gitleaks pins unlabelled (#209).

## [0.3.2] - 2026-12-07

- The shell scripts no longer pipe into `grep -q`, which ShellCheck 0.12.0 flags as SC2337 (under `pipefail` grep exits early and the upstream command can die of SIGPIPE, so the test can misreport): the vendored `build-bottles.sh`, `check-rc-install-matrix.sh`, `prune-rcs.sh`, `publish-registry.sh` and `wait-for-release.sh` and this repo's own shell tests read from a here-string or process substitution instead. `shellcheck-all.sh` now pins 0.12.0, the release macOS jobs install from Homebrew, so the Linux gate fails on what macOS fails on. Every consumer revendors (#203).
- CI queues a PR's runs instead of cancelling the older one (`cancel-in-progress: false`, same group). Forgejo re-posts a cancelled job's `Has been cancelled` failure each time its runner reports, onto the same head the newer run reports on, so two quick events on a PR (two description edits, or a label and a push) could leave it red after the newer run passed, and a queued PR stalled. Queued runs finish oldest first, so the newest run's statuses are the last word; the cost is that a superseded run finishes instead of stopping. Every repo re-copies `ci.yml` (#183).
- A repo joining the merge queue replaces Renovate's `automerge` with an `addLabels: ["merge-queue"]` rule on the same update types and exclusions, and the queue trusts the Renovate account as a labeller, so dependency updates still merge with no person adding the label; rule 18 says so (`docs/adopting.md`, #200).
- The shared `archive.yml` job runs on `${{ vars.LIGHT_RUNNER || 'ubuntu-latest' }}` like the other shared jobs, so an owner with a light runner pool can run the nightly archive there; with the variable unset nothing changes. It runs no architecture-specific binary. `hygiene` stays on `ubuntu-latest` because its shellcheck needs Docker (#198).
- The `Secrets` job downloads the gitleaks build for the runner's architecture (`uname -m`: x64 or arm64, anything else fails) with a pinned checksum for each, since the amd64 Go binary crashes under qemu-user on arm64 runners. Renovate still only bumps `GITLEAKS_VERSION`; a person sets both checksums, as the bump PR's note says (#196).
- A queued release PR that another PR overtakes is still merged, and Publish Release then refuses to tag it; the merge is reverted on `main` (against its mainline parent), the release issue reopened, and the release prepared again. A release PR is labelled when no other open PR carries `merge-queue` (`docs/releasing.md`, #192).
- A release PR is merged while `main` has not moved since qualification and its branch is never brought up to date, since that moves its head off the qualified candidate; if `main` moved it is prepared again, and on a queued repo it is labelled when nothing else is queued (`docs/releasing.md`, #190).
- A repo can merge through the house merge queue (gitea-mq): rules 15, 18, 19 and 20 say what changes for a queued repo (the `gitea-mq` required check, merging by the `merge-queue` label, no up-to-date requirement, and break-glass when the queue is down), and `docs/adopting.md` how a repo joins. The copied callers do not change (#187).
- The `Owners` workflow checks the new `casa` owner: its manifest, its agreement with the other owners on this git host, and its repos' visibility (#185).
- AI review and `issue-archive.py` stop paginating when Forgejo ignores `limit`/`page` on `/issues/{n}/comments` (returning all comments on every page), deduplicating by item ID and bounding the page walk so issues or PRs with 50+ comments no longer infinite-loop and OOM the runner (#181).

- The AI review has an optional strong route: an owner may set the Actions variables `LLM_URL_STRONG` and `MODEL_STRONG` (both or neither, checked like the other host variables), a keyless proxy to a subscription model. A PR labelled with one of the six high-risk kinds in the new `risk-kinds.json` (security, auth, data-loss, migration, backup, destructive-infra, one `risk:` label each) is reviewed there, and every other PR moves there when the primary model has not sent a first token within `FIRST_TOKEN_SECONDS` (300 by default, and never so late that the strong route lacks 10 minutes), so a required review no longer waits out a saturated Studio. The first token is read from the streamed primary answer (#166's stream); before it, the primary is held to `FIRST_TOKEN_SECONDS` rather than the 15-minute stall limit, since a deep queue's keepalives are no answer. Once it arrives the primary keeps the review, its restate included, under #166's stall limit and outer deadline, and a stream that ends without a finish reason or the server's `[DONE]` fails as unreadable. A stall on either route fails as `Review stalled`. On every route, a stream that breaks after verdict text fails closed instead of being restated, since a restate could drop a finding the lost text held. The strong route sends long prompts in text parts under 100,000 characters and waits out a busy gateway's 503 while one more call still fits. The comment and the status name the route. Rule 15 says who sets the labels, and `docs/adopting.md` that every repo gets them; an owner without the variables is unchanged (#169).
- AI review: a review is ended by a stall, not by a 40-minute wall clock. The model call now streams, any output (a token or a keepalive) counts as progress, and a review that receives nothing for 15 minutes (`MODEL_STALL_SECONDS`, at least 60) fails with `Review stalled: no output for 15 minutes`. A slow but progressing review runs on; the outer bound is 150 minutes (`MODEL_DEADLINE_SECONDS` can shorten it) under a 165-minute job limit, so the required status is still posted before the job's kill. The 40-minute deadline failed three reviews on a busy Studio with no finding (#166).
- Workflow convention: a pull request runs a costly or scarce-runner job only when it changes what that job tests, through a first job that recomputes the merge base, because Forgejo's `paths:` filter uses a stale one and sent web-only dependency PRs to a Mac runner for 35 minutes each (#164).
- `llm_url`, `package_index` and `release_mirror` are unknown manifest keys again, now that every owner's `env.json` has dropped them for the Actions variables, so a manifest that brings one back fails the read, and the visibility check no longer looks for them (#170).
- The git host's addresses (`LLM_URL`, `PACKAGE_INDEX`, `RELEASE_MIRROR`) are owner-level Actions variables instead of manifest keys, so a public owner's `.project-rules` can be public and names no internal host. The shared read step maps them in as `HOST_*`, `manifest.py env` checks them against the same URL patterns and hands them on, and a job fails closed when one it needs is unset (`LLM_URL` only when AI review is required); the AI review also errors on a missing `LLM_URL` rather than call nothing. The drift check compares only `ai_review`, skipping an owner with a recorded exemption, so an exempt owner stays in `Owners`. The visibility check allows a public manifest repo under a public owner, unless its `env.json` still has a host key; a manifest that still has them reads, with their values ignored, until every owner drops them (#168).
- The jobs in `gate.yml`, `gate-lint.yml` and `review.yml`, which mostly wait, run on `${{ vars.LIGHT_RUNNER || 'ubuntu-latest' }}`: a git host with a light runner pool sets the Actions variable `LIGHT_RUNNER` to its label, and a host without one is unchanged (#160).
- Every shared script with a shebang is executable, and a test holds it. `verify-release-pr.py`, `verify-release-qualification.py` and `bottle-block.py` were mode 644, so a repo that vendored them failed ruff's EXE001 in Lint (#158).
- `Copies match` is a required check, and a change to a copied file ships with its rollout to every repo (#155).
- The AI review clips the PR description to 20,000 characters, keeping its start and end, as it already does each reply. A Renovate group PR with a megabyte of release notes overran the model's context and failed the review with HTTP 400 before it began. Issue references are still read from the whole description; the linked issues together are capped at 40,000, however many it names; and a refused model request now names its HTTP code and the server's message in the check (#153).
- Every `Fetch the gate scripts` step clones project-rules with the job token, sent as a header on that one command so it stays out of the URL, the log and `.git/config`. The anonymous clone failed on a git host that requires sign-in to view, before any check could start (#151).
- The Tests workflow compiles main's copies-match.py with the other gate scripts (#149).
- The gate gains a `Copies match` check: each PR fails when the repo's copied callers, issue templates or mirror-lockdown.yml have fallen behind main, or it still carries a retired copy. Each repo checks only its own files, so no token or other repo is involved (#141).
- The gate jobs read the PR description from the event payload instead of the environment, so a body over 128 KB, such as a Renovate PR's release notes across many versions, no longer fails Issue link, Tests with code and Diff size before they start (#147).
- issue-archive runs from main as `archive.yml`: repos keep a small `issue-archive.yml` caller and drop their copy of the script, which fell behind whenever main changed it (#144).
- The shared jobs read their host-specific settings from the owner's manifest (`<owner>/.project-rules/env.json`, private, cloned from its `main` with the owner's read-only `PROJECT_RULES_TOKEN`, which the callers now map in) instead of naming house hosts: `Lint`'s package index, `Secrets`' gitleaks mirror, the AI review's model endpoint and `issue-archive.yml`'s bot address. A missing or invalid manifest fails the job, and the `AI review` check turns to an error saying so. An owner whose manifest exempts AI review gets a passing check naming the cited issue. The rules' scope is every repository whose owner keeps a manifest; rule 21 takes the backup mirror from it and rule 15 allows the exemption. The manifest carries owner keys (`visibility`, `mirrors`, `decided_by`, `bot_email`) and host keys (`llm_url`, `ai_review`, `package_index`, `release_mirror`); rule 2 takes the deciders from it and rule 21 the mirrors and visibility. A test fails on any instance hostname in `.forgejo/` or `tools/`, and a new `Owners` workflow reads the real manifests, checks their values reach later steps, that the owners on this git host agree on the host keys, and nightly that every repo follows its owner's visibility policy; no error message prints a manifest value or a private repo's name. An exemption may cite an issue in a dot-leading repo such as `<owner>/.project-rules`, which `manifest.py` had refused. Existing copies of `issue-archive.yml` keep working until they are re-copied (#136).
- Rules 6 and 19: a repo may name a preview branch in its `CONTRIBUTING.md`; changes land there through pull requests and the required checks, the branch is protected like `main`, and `main` takes only promotion pull requests of a commit that passed the preview checks and was approved. Rule 15 says the checks run the workflow on the protected branch a PR targets, which for a preview PR is the preview branch. The template has a `Preview branch` section. Rule 20 says git host, not forge (#137).
- main requires the four `Tests` checks too, since every repo runs the gate from it (#132).
- `.forgejo/scripts/manifest.py` validates an owner's `.project-rules` manifest (`env.json`), prints its values as job env lines, and fails when owners on one git host disagree on a setting they share. Nothing calls it yet (#134).
- The caller headers name SisyphusMD/project-rules#78 in full, since a bare #78 in a copy points at that repo's own issue (#78).
- `ci.yml` and `ai-review.yml` only call `gate.yml`, `gate-lint.yml` and `review.yml` from main, so a repo copies a caller of about twenty lines instead of the jobs. Check names are unchanged; each calling job adds one check of its own (`CI / shared-gate` and so on), which nothing requires. Proven in homebrew-tap first (#78).
- `gate.yml`, `gate-lint.yml` and `review.yml` hold the gate and AI review jobs for repos to call from project-rules main instead of copying them (#78).
- AI review reads `RULES.md` from project-rules main, with its script, so a rule change applies when
  it merges. A repo drops its `.forgejo/RULES.md` in the change that moves it to the fetched scripts,
  not before: an older reviewer copy still reads it (rule 22, #78).
- `mirror-lockdown.yml` says it is a copy of project-rules' file, as the other copied workflows do (#78).
- The gate jobs (`Issue link`, `Tests with code`, `Diff size`, `AI review`) fetch their scripts from
  project-rules main on every run instead of running the repo's own copy, so a fix reaches every
  repo when it merges and a copy cannot drift. A fetch that fails fails the check (#78).
- `Diff size` reads `.gitattributes` from the base commit only, so a PR cannot mark its own files
  binary to make them count nothing. `Tests with code` also counts tracked executables and `.zsh`
  files as code, and no longer skips a file whose path git quotes (#123).
- AI review: an answer cut off at the output cap before the model wrote any of it (all reasoning)
  is asked once more for the whole review under the answer schema, which bounds the reasoning,
  instead of failing the check with "split the PR or raise MAX_OUTPUT_TOKENS". A second cut-off
  answer fails the check and says so in the comment; one cut off mid-answer still fails closed at
  once, so a finding it had already written cannot be lost (#121).
- AI review: a finding from the first answer that the retry leaves out still counts, a retry cut off
  at its token cap fails the check with the first answer's findings shown instead of an error, and a
  pass after a retry says so in the status (#119).
- AI review: replies on the PR are bounded like the rest of the prompt (each kept to about 4,000
  characters of its start and end, about 30,000 in all, oldest dropped first with a note); a
  blocking finding's line must be a real integer, not `true`, including one carried over from an
  earlier review; the workflow checks out the base commit explicitly without saving credentials,
  and passes `BOT_LOGIN` with the same login its job condition skips (#58).
- AI review: a PR comment starts a review only when its author can push to the repo or wrote the
  PR, so an outside account's comments on PRs no longer queue runs on the review model (#116).
- AI review: the retry of an unreadable answer is now a restate under a strict `json_schema`
  matching what the review accepts, quoting the first answer's text and the end of its reasoning,
  so its shape cannot be wrong; the first review stays unconstrained, since the schema caps
  reasoning near 4,096 tokens. A server that refuses `response_format` gets the free re-ask, and
  an error body without `choices` is retried too (#114).
- AI review: an answer with no JSON or a malformed finding is put back to the model once with the
  error; if the second answer is still bad the check fails, and the comment names what was
  malformed and keeps the well-formed findings of both answers instead of discarding the review.
  An unreadable response envelope gets the same one retry, a retry that succeeds is noted in the
  comment, and the saved state is read from the comment's last marker (#110).
- AI review: a model request that never reached the server (failed name lookup, refused or
  unroutable connection) is retried after 5, 15 and 30 seconds before the review fails closed;
  timeouts and HTTP errors still fail at once (#109).

- AI review: a review now has a 40-minute deadline from its start (`MODEL_DEADLINE_SECONDS`
  can shorten it) and the job a 45-minute limit, so a slow model ends with an error status instead
  of the job being killed with the required check left pending. Any unexpected error, including a
  bad response to the comment write, also sets an error status, and a final status that cannot be
  set fails the job. (#55)
- AI review: the model may generate up to 40,000 tokens (`MAX_OUTPUT_TOKENS` overrides it), since its
  hidden reasoning alone ran past the old 16,000 cap on long reviews; a cut-off answer now fails
  with a status that says to split the PR or raise the cap, and every run logs the model's token
  usage. Reasoning that leaks past a `</think>` the model quoted no longer breaks the verdict
  parse. (#103, #104)
- `RULES.md` allows one scoped sync identity to commit memory notes and indexes
  directly to the designated private memory repository. (#101)
- Provide a shared verifier for the exact commit qualified by Prepare Release. (#99)

## [0.3.1] - 2026-11-17

- Document the two-step stable release flow and verify and tag the exact merged release PR. (#86)
- Tests reject weakened AGit and fork workflow conditions. The CONTRIBUTING template tells
  maintainers how to run the full suite on a branch PR after reviewing the change (#90).
- Release-helper comments describe the current Forgejo build and publication flow (#91).
- `.github/workflows/mirror-lockdown.yml`: a public repo's GitHub copy closes new pull requests
  with a pointer to Forgejo, since GitHub cannot turn them off (#88).
- CI `Secrets` scans only the PR head's history, so issue text copied into the nightly
  `issue-archive` branch no longer fails every PR (#69).
- `SECURITY.md`: vulnerabilities are reported privately to security@bryantserver.com, and
  `templates/SECURITY.md` is the copy every repo carries (#62).
- Rule 9: no AI attribution in commits, pull requests or comments, and the CONTRIBUTING
  template says so (#80). Repos pick it up when they next copy `RULES.md`; an existing
  `CONTRIBUTING.md` takes the line by hand.
- `RULES.md` links to the conventions and the CONTRIBUTING template by absolute URL, so a
  repo's `.forgejo/RULES.md` copy no longer fails its doc-link check (#77).
- `LICENSE` (MIT), this changelog, and SPDX licence metadata and project URLs in
  `pyproject.toml`.
- A Renovate config, so the pins here are updated at all, with every update PR naming the
  standing dependency-updates issue (#67) the issue-link check requires.
- `ci.yml`'s ruff, yamllint and gitleaks pins carry `# renovate:` annotations, and the workflows'
  Python is pinned to an exact `3.15.2`. Repos that copy `ci.yml` pick these up on their next copy.

## [0.3.0] - 2026-11-16

### Changed

- The shared release helpers gate releases on Forgejo's macOS run, and the GitHub-runner helpers
  are gone (#53).
- The gate scripts' comments name this repository as the canonical copy (#52).
- The rules record that projects take contributions on Forgejo (#45).

## [0.2.0] - 2026-11-16

### Added

- The rules, conventions and shared tooling in one public repository, replacing
  bryantserver/project-rules and project-standard.

### Security

- AGit pull requests no longer run on the self-hosted runner: they report this repository as
  their head, so the fork gate let them through (#46).

[Unreleased]: https://forgejo.bryantserver.com/SisyphusMD/project-rules/compare/v0.3.2...main
[0.3.2]: https://forgejo.bryantserver.com/SisyphusMD/project-rules/compare/v0.3.1...v0.3.2
[0.3.1]: https://forgejo.bryantserver.com/SisyphusMD/project-rules/compare/v0.3.0...v0.3.1
[0.3.0]: https://forgejo.bryantserver.com/SisyphusMD/project-rules/compare/v0.2.0...v0.3.0
[0.2.0]: https://forgejo.bryantserver.com/SisyphusMD/project-rules/src/tag/v0.2.0
