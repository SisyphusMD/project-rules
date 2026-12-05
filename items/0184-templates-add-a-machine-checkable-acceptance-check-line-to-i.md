# #184 Templates: add a machine-checkable acceptance-check line to issue and index templates

- Kind: issue, state: open, by cody, created 2026-12-04T22:22:49-08:00
- Labels: status:ready, type:feature; milestone: none

Problem/goal: Our issue and index templates have no machine-checkable way to say when an issue is done. Borrow the idea from ProjectArchitect (ideas only; its license forbids copying code or templates, so write this fresh).

Details: Add an optional acceptance-check line to the project-rules issue templates and the index template: a command or check that exits 0 when the work is done, alongside the existing "Done means" prose. Keep it harness-neutral. This is the one clear gap ProjectArchitect showed against our setup.

Done means: the templates carry the acceptance-check line with a short usage note.

Refs bryantserver/agents-bench#110
