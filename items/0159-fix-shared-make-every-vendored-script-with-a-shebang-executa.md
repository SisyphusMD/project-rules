# #159 fix(shared): make every vendored script with a shebang executable

- Kind: pull, state: closed, by cody, created 2026-11-28T10:22:24-08:00
- Labels: none; milestone: none
- refs/pull/159/head -> main, merged: True

Closes #158

verify-release-pr.py, verify-release-qualification.py and bottle-block.py (and the two shared release test scripts) start with a shebang but were mode 644, so a repo that vendors them byte for byte fails ruff EXE001 in the shared Lint (hit adopting bryantserver/dnsmasq, part of #157). Sets +x and adds tests/test_shared_modes.py, which fails on main and passes here.

whiskerless and dreame-valetudo vendor verify-release-pr.py and bottle-block.py as 644 too; they pick up the mode at their next re-vendor.


## forgejo-actions, 2026-11-28T10:34:33-08:00

<!-- ai-review -->
**AI review** of `2cc7285706`: Clean, focused fix: five shebang files under shared/ get mode 755, and a new test (test_shared_modes.py) asserts no 100644 file under shared/ starts with #!. The test would fail on main and passes here, matching rule 12. Scope matches issue #158 exactly.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
