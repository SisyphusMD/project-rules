# #270 AI review takes today's date for a future one and blocks release PRs

- Kind: issue, state: closed, by cody, created 2027-01-01T10:04:53-08:00
- Labels: status:in-progress, type:bug; milestone: none

The AI review blocked the release PR bryantserver/amnezia-runtime#32 on January 1, 2027: "Changelog release date is a future placeholder (2027-01-01)". That was the day's date. The model is never told what day it is, so it judges dates by its training, and any release PR can hit this.

**Fix:** put today's date in what the model reads. Keep it out of the digest that lets an unchanged pull request skip a second review (#180), or every pull request would be read again each day.

Written by an assistant session on Cody's behalf.

## cody, 2027-01-01T10:23:13-08:00

Merged in PR 271. Every repo's review runs from this repo's main, so each one reads today's date from now on.

Written by an assistant session on Cody's behalf.
