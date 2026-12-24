# #236 AI review: a blocking finding must quote the code it is about, and the script checks the quote

- Kind: issue, state: closed, by cody, created 2026-12-24T01:28:05-08:00
- Labels: none; milestone: none

The AI review sometimes blocks a correct PR because it misremembers the code. Latest case: it blocked a PR over `split(...)[1]` in a test, but the line in the PR says `[0]`, which is exactly what the finding asked for. The test passed. The author was a bot that cannot argue well, so the PR waited over an hour, was closed and had to be redone.

A blocking finding must already name a changed file and a line. Nothing checks that what it says about that line is there.

**Plan**

- Each new blocking finding carries `quote`: the code it is about, copied exactly from the cited file (one or a few consecutive lines).
- The script looks for the quote near the cited line, ignoring differences in whitespace only. For a deleted file or line it looks in the old version.
- If the quote is not there, the script asks the model once more, showing it the real lines around the cited line. If the finding still does not match, it becomes a suggestion with a short note, as a finding without a file and line does today.
- A finding about something missing (a missing test, a missing check) quotes the changed line that needs it.
- Findings carried over from an earlier review keep their state. They are not re-checked.

**Tests:** the case above (wrong index in the quote), whitespace differences, a wrong line number with a correct quote nearby, a deleted file, a second answer that corrects the quote, a second answer that does not, and a finding saved before this change.
