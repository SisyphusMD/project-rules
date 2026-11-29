# #174 Lint and Secrets fail to parse: an apostrophe in the ${VAR:?message} words

- Kind: issue, state: closed, by cody, created 2026-11-28T19:16:35-08:00
- Labels: none; milestone: none

Lint and Secrets fail on every pull request since #171 merged. Both jobs' bash scripts contain `"${PACKAGE_INDEX:?from the owner's Actions variable}"` (and the same for `RELEASE_MIRROR`); bash reads the apostrophe inside the `${...:?}` word as an unterminated quote ("unexpected EOF while looking for matching `'`"), so the step never runs. Seen on SisyphusMD/archiver#400 and SisyphusMD/project-rules#173.

Fix: drop the apostrophe from both messages.
