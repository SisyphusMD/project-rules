# #54 AI review reads its saved state from the first marker, so model-echoed text can wipe carried findings

- Kind: issue, state: closed, by cody, created 2026-11-16T19:37:16-08:00
- Labels: status:ready, type:bug; milestone: none

From a house-model review on 2026-11-16, confirmed on main: ai-review.py:243 takes STATE_RE.search (first match), while render() writes the real state line last, after model-supplied finding text that is not escaped. A forged `<!-- ai-review-state ... -->` echoed into a finding comes first and replaces prior, so open blocking findings are forgotten on the next run. Fix: take the last match (or put the state line first) and escape `<!--` in model strings. Test: a body with a forged marker ahead of the real one keeps the real state.

## cody, 2026-12-30T05:18:51-08:00

Written by an assistant session on Cody's behalf.

Already fixed on main, in 9fe514a: the review reads the last state marker in its comment, and `render()` always writes the real one as the last line. An echoed marker in a finding therefore loses.

`test_prior_state_comes_from_the_last_marker_not_one_echoed_in_text` puts a forged marker ahead of the real one and checks that the real findings are kept. It passes on main today. Marker text in findings is not escaped, which is not needed for this: the last one counts, whatever comes before it.
