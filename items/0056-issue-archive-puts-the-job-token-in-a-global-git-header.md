# #56 issue-archive puts the job token in a global git header

- Kind: issue, state: closed, by cody, created 2026-11-16T19:37:17-08:00
- Labels: status:in-progress, type:bug; milestone: none

From a house-model review on 2026-11-16, confirmed on main: issue-archive.yml:26 runs `git config --global http.extraHeader "Authorization: Basic ..."`, so the token rides on every host git contacts for the life of that runner home, and user.name/email stay set. ci.yml already scopes it per command (`git -c http.extraHeader=...`); do the same here, or scope it to the Forgejo URL.

## cody, 2026-12-30T05:03:25-08:00

Written by an assistant session on Cody's behalf.

Checked live after the merge (#247): the archive of bryantserver/homebrew-tap, started once by hand on December 30, pushed its new export at 5:03 AM Pacific. Tonight's nightly runs in all repos use the same job.
