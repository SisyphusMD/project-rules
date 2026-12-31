# #255 fix(secrets): find a secret the pull request hides from the scan (.gitattributes, a zero byte, a merge or an allow comment did, #87)

- Kind: pull, state: closed, by cody, created 2026-12-30T10:22:56-08:00
- Labels: merge-queue; milestone: none
- refs/pull/255/head -> main, merged: True

Refs #87

The Secrets check could be blinded by the pull request it judges. This closes the ways I found; the ruff half of #87 comes separately.

**Proven with the real scanner:** each of these hid a made-up token, and the check passed.

- a `.gitattributes` file that calls the file binary (the case in the issue)
- one zero byte in the file
- the token added in a merge commit itself
- gitleaks' own allow comment on the same line
- a commit that git cannot find, where gitleaks scans nothing and exits 0 (from the issue's comment)

**Now** the scan is a script, `secrets-scan.sh`, run from this repo's main like the other gate scripts.

- It scans files as text, looks inside merges, and ignores allow comments.
- It fails when git fails. gitleaks only logs that, and exits 0.
- It first hides a made-up token in each of those ways, and fails if the scanner misses one. So a scanner update that changes how options work cannot pass quietly.
- Allowlists still come from the base only.

**Effect on repos:** none today. I ran it with CI's scanner version (8.28.0) over the full history of all 56 repos that use this job, and all pass. An exception now goes in `.gitleaksignore` or `.gitleaks.toml` on main first.

**Known limit:** in a repo that has an allowlisted finding, a merge of three or more branches can report it again under the merge's commit. It then needs a line in `.gitleaksignore` on main. gitleaks cannot read the diff format that would avoid this, and no house repo has such a merge.

Not done from the issue's comment: `fetch-depth: 0` stays, because the scan needs the whole history of the head.


## forgejo-actions, 2026-12-30T10:24:56-08:00

<!-- ai-review -->
**AI review** of `cc29ee64c6`: Well-crafted fix for #87: the new `secrets-scan.sh` closes every identified bypass (binary attributes, NUL bytes, merge-only secrets, allow comments, silent git failure) with positive controls that fail the check if the scanner regresses, and the test suite exercises each path with a faithful mock scanner. No blocking issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
