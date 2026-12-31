# #107 AI review parser can accept a leaked reasoning draft as the verdict

- Kind: issue, state: closed, by cody, created 2026-11-19T13:43:26-08:00
- Labels: status:in-progress, type:bug; milestone: none

Found by a Codex review of a private repo copy of #105's script (699f6bd). parse_answer falls back to the text after each </think>; when leaked reasoning contains braces, then a quoted </think>, then a schema-valid draft, and no final verdict follows, the suffix fallback can accept the draft. A draft with no findings would post success, so the gate would not fail closed (RULES.md fail-closed requirement). The pre-#105 parser rejected this shape. Next: require a reliable boundary before accepting a suffix and add a regression test for draft-only output.

## cody, 2026-12-30T09:32:56-08:00

Written by an assistant session on Cody's behalf.

**Merged in PR #254**, and in use from the next review in every repo, because the reviews run this script from main.

- **What changed:** a verdict must be the whole answer, or everything that follows a `</think>`. Reasoning that ends in a draft is now asked again and never passes. The simpler case, a draft with no second `</think>` at all, was open too and is closed as well.
- **Checked against the real model** before the merge: six recent changes, six readable verdicts. In one of them the reasoning really did leak, with the tag quoted 12 times, and the real verdict was still found.
- **What it cannot catch:** leaked reasoning whose very last thing is a bare, complete verdict right after a `</think>`. That looks the same as a real answer.
