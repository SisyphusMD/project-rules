# #254 fix(ai-review): refuse a draft verdict from leaked reasoning (a review that never finished could pass, #107)

- Kind: pull, state: closed, by cody, created 2026-12-30T09:22:13-08:00
- Labels: merge-queue; milestone: none
- refs/pull/254/head -> main, merged: True

Closes #107

The AI review could take a draft from the model's leaked reasoning for its verdict. A draft with no findings would have passed the check, although the review never finished.

- **When:** the model's server sometimes ends the reasoning early, at a `</think>` that the model quotes. The rest of the reasoning then arrives as the answer. The parser looked for the first brace, so reasoning that ended in a draft was accepted, whatever words came before it.
- **Now:** a verdict must be the whole answer, or everything that follows a `</think>`. A code fence around it is still fine. Anything else counts as unreadable, which the review already handles: it asks once more in a strict format, and fails if that is unreadable too.
- **Cost:** a model that puts a sentence before its verdict gets that one extra request. The prompt already asks for one JSON object and nothing else.

The five new cases were accepted by the old parser.

**What it cannot catch:** leaked reasoning whose very last thing is a bare, complete verdict right after a `</think>`. That looks the same as a real answer.


## forgejo-actions, 2026-12-30T09:30:32-08:00

<!-- ai-review -->
**AI review** of `8538d034b6`: The fix correctly requires a verdict to be the whole segment (or all that follows a `</think>`) rather than starting from the first `{`, preventing leaked-reasoning drafts from passing as verdicts. The fence handling, five regression tests, and expanded fenced-verdict tests are well-constructed and cover the new branches.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
