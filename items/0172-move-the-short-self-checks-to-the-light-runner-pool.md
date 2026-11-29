# #172 Move the short self-checks to the light runner pool

- Kind: issue, state: closed, by cody, created 2026-11-28T19:11:27-08:00
- Labels: none; milestone: none

Part of bryantserver/k8s#2956: only short, light jobs go to the light runner pool (Cody, 2026-11-28: "only light jobs should go to light runners").

Move the short, light checks of this repo to `runs-on: ${{ vars.LIGHT_RUNNER || 'ubuntu-latest' }}`, the pattern the gate jobs already use. A job moves only if it is under about 2 minutes in its recent runs and uses no Docker, `services:`, `container:` or image build.
