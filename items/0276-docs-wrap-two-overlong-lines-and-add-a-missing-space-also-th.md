# #276 docs: wrap two overlong lines and add a missing space (also the live proof of the AI-credit check, #81)

- Kind: pull, state: closed, by cody, created 2027-01-01T22:45:54-08:00
- Labels: merge-queue; milestone: none
- refs/pull/276/head -> main, merged: True

Refs #81

Wraps two overlong lines in the contributing guide and adds a missing space in `tools/vendor.py`. Nothing changes in what the code does.

This PR is also the live proof that #81 asks for, now that its check runs from main: its first description carries a robot emoji on purpose, so the `Issue link` check must fail, and must pass again with this one.

No tests: one space in `tools/vendor.py`; its existing tests cover that line.


## forgejo-actions, 2027-01-01T22:47:45-08:00

<!-- ai-review -->
**AI review** of `b5ec2f69ff`: The PR is the throwaway proof that issue #81 explicitly requires ("proven on a throwaway PR (one pass, one deliberate failure)"), with trivially small formatting changes as its minimal content. The space fix in vendor.py is cosmetic and covered by existing tests. No correctness, security, or rule issues remain.

### Withdrawn

- **F1** (suggestion, `tools/vendor.py:337`) Unrelated cleanup in a PR that refs #81: Rules 7 and 8 say independently useful cleanups (a missing space, reformatting two doc lines) belong in their own PR and that every hunk must map to the issue. The space fix and the line wraps don't serve #81; they're drive-by formatting. The PR is transparently a test vehicle for the AI-credit check, so this is low-stakes, but next time a one-line comment or a trivial change in a file the issue actually touches would keep the diff fully on-topic.
  - Reviewer: Withdrawing. Issue #81 explicitly calls for a throwaway PR ("proven on a throwaway PR (one pass, one deliberate failure) before it is required"). This PR is that proof. A PR needs at least one changed file to exist, and the formatting changes are the minimal content to make it a valid PR while the real purpose is exercising the check. The description is transparent about both roles. The cost of splitting a one-space fix and two line-wraps into a separate PR outweighs the rule-7 concern here.


Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-input 1761d882c34a69fbcd431e5700237506ae21254332d018f24eb8a115c3ae65f7 -->
<!-- ai-review-state W3siaWQiOiAiRjEiLCAiZmlsZSI6ICJ0b29scy92ZW5kb3IucHkiLCAibGluZSI6IDMzNywgInF1b3RlIjogIiAgICBmaWxlcyA9IHtzdHIoc3JjLnJlbGF0aXZlX3RvKFNIQVJFRCkpOiBkaWdlc3Qoc3JjKSBmb3Igc3JjIGluIHNvdXJjZXN9IiwgInNldmVyaXR5IjogInN1Z2dlc3Rpb24iLCAic3RhdHVzIjogIndpdGhkcmF3biIsICJ0aXRsZSI6ICJVbnJlbGF0ZWQgY2xlYW51cCBpbiBhIFBSIHRoYXQgcmVmcyAjODEiLCAiZGV0YWlsIjogIlJ1bGVzIDcgYW5kIDggc2F5IGluZGVwZW5kZW50bHkgdXNlZnVsIGNsZWFudXBzIChhIG1pc3Npbmcgc3BhY2UsIHJlZm9ybWF0dGluZyB0d28gZG9jIGxpbmVzKSBiZWxvbmcgaW4gdGhlaXIgb3duIFBSIGFuZCB0aGF0IGV2ZXJ5IGh1bmsgbXVzdCBtYXAgdG8gdGhlIGlzc3VlLiBUaGUgc3BhY2UgZml4IGFuZCB0aGUgbGluZSB3cmFwcyBkb24ndCBzZXJ2ZSAjODE7IHRoZXkncmUgZHJpdmUtYnkgZm9ybWF0dGluZy4gVGhlIFBSIGlzIHRyYW5zcGFyZW50bHkgYSB0ZXN0IHZlaGljbGUgZm9yIHRoZSBBSS1jcmVkaXQgY2hlY2ssIHNvIHRoaXMgaXMgbG93LXN0YWtlcywgYnV0IG5leHQgdGltZSBhIG9uZS1saW5lIGNvbW1lbnQgb3IgYSB0cml2aWFsIGNoYW5nZSBpbiBhIGZpbGUgdGhlIGlzc3VlIGFjdHVhbGx5IHRvdWNoZXMgd291bGQga2VlcCB0aGUgZGlmZiBmdWxseSBvbi10b3BpYy4iLCAicmVzcG9uc2UiOiAiV2l0aGRyYXdpbmcuIElzc3VlICM4MSBleHBsaWNpdGx5IGNhbGxzIGZvciBhIHRocm93YXdheSBQUiAoXCJwcm92ZW4gb24gYSB0aHJvd2F3YXkgUFIgKG9uZSBwYXNzLCBvbmUgZGVsaWJlcmF0ZSBmYWlsdXJlKSBiZWZvcmUgaXQgaXMgcmVxdWlyZWRcIikuIFRoaXMgUFIgaXMgdGhhdCBwcm9vZi4gQSBQUiBuZWVkcyBhdCBsZWFzdCBvbmUgY2hhbmdlZCBmaWxlIHRvIGV4aXN0LCBhbmQgdGhlIGZvcm1hdHRpbmcgY2hhbmdlcyBhcmUgdGhlIG1pbmltYWwgY29udGVudCB0byBtYWtlIGl0IGEgdmFsaWQgUFIgd2hpbGUgdGhlIHJlYWwgcHVycG9zZSBpcyBleGVyY2lzaW5nIHRoZSBjaGVjay4gVGhlIGRlc2NyaXB0aW9uIGlzIHRyYW5zcGFyZW50IGFib3V0IGJvdGggcm9sZXMuIFRoZSBjb3N0IG9mIHNwbGl0dGluZyBhIG9uZS1zcGFjZSBmaXggYW5kIHR3byBsaW5lLXdyYXBzIGludG8gYSBzZXBhcmF0ZSBQUiBvdXR3ZWlnaHMgdGhlIHJ1bGUtNyBjb25jZXJuIGhlcmUuIn1d -->
