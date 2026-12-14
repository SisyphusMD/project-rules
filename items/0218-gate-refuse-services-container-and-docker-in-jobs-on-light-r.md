# #218 Gate: refuse services, container and Docker in jobs on LIGHT_RUNNER

- Kind: issue, state: open, by cody, created 2026-12-12T00:05:22-08:00
- Labels: none; milestone: none

Agreed on bryantserver/k8s#2955 (Cody, 2026-11-28: "yes to everything in the plan"): a workflow that runs on `LIGHT_RUNNER` must not use `services:`, `container:`, or Docker/Buildx, because the light pool gives jobs no Docker endpoint and caps each job container at 640 MiB and 0.4 CPU. The runner side lands in bryantserver/k8s (#2955). A mislabeled job still gets services and a custom container from the runner itself, outside the per-job cap, so a gate check here is the part that stops it.

Plan: add a check to the shared gate (alongside the existing workflow lint) that fails when a job whose `runs-on` resolves to the light label declares `services:` or `container:`, or runs `docker`/`buildx` in a step, with a short message pointing at the heavy runner. Include a fixture test for each case.
