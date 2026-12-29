# #243 feat(gate): add a shared script that runs a command in a container

- Kind: pull, state: closed, by cody, created 2026-12-28T10:52:48-08:00
- Labels: merge-queue; milestone: none
- refs/pull/243/head -> main, merged: True

Closes #242

Adds `.forgejo/scripts/run-boxed.sh`. It runs a command in a container with this commit's files, without a network unless asked, and hands back the output and the exit code. Packages come from hash-locked lists and are downloaded in a separate container that gets only the lists.

- A repo that wants it copies the file to the same path and puts its image into `.forgejo/box-image`, where its own Renovate updates it.
- `Copies match` compares the copy byte for byte. A repo without one needs nothing, and nothing changes for it.

**Checked:**
- 48 tests for the script: what each container gets, wrong calls, exit codes, cancelling, clean-up.
- Real containers: a Python test suite with one package, a program and a folder handed in, with and without a network, and the time limit.
- `Copies match` gives the same answer as before for every repo that calls it.

**Way back:** revert this PR. No repo uses the script yet.


## forgejo-actions, 2026-12-28T10:56:38-08:00

<!-- ai-review -->
**AI review** of `eac7ebe50e`: The new run-boxed.sh script is well-structured with strong container isolation, thorough input validation, and 48 tests covering the safety-critical paths. The copies-match.py OPTIONAL handling and its tests are correct. One minor ordering issue in the duplicate-name check could produce a confusing error message.

### Open

- **F1** (suggestion, `.forgejo/scripts/run-boxed.sh:103`) Duplicate-name check runs after tar creation, wasting work on failure: The `same` duplicate-name check (line 103) runs after `tar -cf "$work/in/files.tar" .` (line 100) has already archived the entire commit tree. When the check fails and the script exits, the tar work is wasted. More importantly, if the commit tree is very large, the user waits for the full archive before learning their `--tool`/`--input` names collide. Moving the `same` computation and check above the `tar -C "$work/tree" -cf "$work/in/files.tar" .` line would fail fast with the same error message and no wasted I/O.

(The model's first answer was rejected (the model's answer was cut off at 40000 output tokens); this is its second, with any finding the first had that it left out.)


Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W3siaWQiOiAiRjEiLCAiZmlsZSI6ICIuZm9yZ2Vqby9zY3JpcHRzL3J1bi1ib3hlZC5zaCIsICJsaW5lIjogMTAzLCAic2V2ZXJpdHkiOiAic3VnZ2VzdGlvbiIsICJzdGF0dXMiOiAib3BlbiIsICJ0aXRsZSI6ICJEdXBsaWNhdGUtbmFtZSBjaGVjayBydW5zIGFmdGVyIHRhciBjcmVhdGlvbiwgd2FzdGluZyB3b3JrIG9uIGZhaWx1cmUiLCAiZGV0YWlsIjogIlRoZSBgc2FtZWAgZHVwbGljYXRlLW5hbWUgY2hlY2sgKGxpbmUgMTAzKSBydW5zIGFmdGVyIGB0YXIgLWNmIFwiJHdvcmsvaW4vZmlsZXMudGFyXCIgLmAgKGxpbmUgMTAwKSBoYXMgYWxyZWFkeSBhcmNoaXZlZCB0aGUgZW50aXJlIGNvbW1pdCB0cmVlLiBXaGVuIHRoZSBjaGVjayBmYWlscyBhbmQgdGhlIHNjcmlwdCBleGl0cywgdGhlIHRhciB3b3JrIGlzIHdhc3RlZC4gTW9yZSBpbXBvcnRhbnRseSwgaWYgdGhlIGNvbW1pdCB0cmVlIGlzIHZlcnkgbGFyZ2UsIHRoZSB1c2VyIHdhaXRzIGZvciB0aGUgZnVsbCBhcmNoaXZlIGJlZm9yZSBsZWFybmluZyB0aGVpciBgLS10b29sYC9gLS1pbnB1dGAgbmFtZXMgY29sbGlkZS4gTW92aW5nIHRoZSBgc2FtZWAgY29tcHV0YXRpb24gYW5kIGNoZWNrIGFib3ZlIHRoZSBgdGFyIC1DIFwiJHdvcmsvdHJlZVwiIC1jZiBcIiR3b3JrL2luL2ZpbGVzLnRhclwiIC5gIGxpbmUgd291bGQgZmFpbCBmYXN0IHdpdGggdGhlIHNhbWUgZXJyb3IgbWVzc2FnZSBhbmQgbm8gd2FzdGVkIEkvTy4iLCAicmVzcG9uc2UiOiAiIn1d -->
