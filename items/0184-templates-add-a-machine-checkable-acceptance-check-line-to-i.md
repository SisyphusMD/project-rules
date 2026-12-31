# #184 Templates: add a machine-checkable acceptance-check line to issue and index templates

- Kind: issue, state: closed, by cody, created 2026-12-04T22:22:49-08:00
- Labels: status:in-progress, type:feature; milestone: none

Problem/goal: Our issue and index templates have no machine-checkable way to say when an issue is done. Borrow the idea from ProjectArchitect (ideas only; its license forbids copying code or templates, so write this fresh).

Details: Add an optional acceptance-check line to the project-rules issue templates and the index template: a command or check that exits 0 when the work is done, alongside the existing "Done means" prose. Keep it harness-neutral. This is the one clear gap ProjectArchitect showed against our setup.

Done means: the templates carry the acceptance-check line with a short usage note.

Refs bryantserver/agents-bench#110


## cody, 2026-12-30T06:26:21-08:00

Written by an assistant session on Cody's behalf.

Done on December 30 in #252. The feature and bug templates have an optional `Check:` line with a short usage note, and rule 5 says how to use it. Nothing runs it automatically.

This repo has no index template, so there was none to change. An index issue can use the same line.
