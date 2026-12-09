# #208 Tests with code: count Swift tests

- Kind: pull, state: closed, by cody, created 2026-12-07T17:25:28-08:00
- Labels: none; milestone: none
- refs/pull/208/head -> main, merged: True

Closes #207

`Tests with code` failed bryantserver/progress#485, an iOS fix that ships ten test changes, with "Code changed without tests" and its own test files listed as code. `is_test` knew only lowercase `tests/`, `test/` and `__tests__/` directories and `test_*`, `*_test.*`, `*.test.*` or `*.spec.*` names. A Swift package keeps its tests in `Tests/<Target>Tests/`, and XCTest and Swift Testing files are named `*Tests.swift`.

Now a `Tests/` directory and a `*Test.swift` or `*Tests.swift` file are test paths. Names still match exactly, case included, so `Testing/`, `TestKit/` or `Test/` stay code.

New tests: a Swift package's `Tests/` directory, an Xcode `AppTests/ModelTests.swift` and a singular `ModelTest.swift` each satisfy the gate; all three fail on main (code reported without tests). `Testing/main.swift`, `TestKit/Kit.swift` and `Test/app.py` still need tests, which an any-case directory match would have let through.


## forgejo-actions, 2026-12-07T17:26:36-08:00

<!-- ai-review -->
**AI review** of `2f4981eafb`: Clean, well-scoped fix that adds Swift test recognition (Tests/ directory and *Tests.swift / *Test.swift file names) to the Tests-with-code gate, with positive and negative tests covering all new code paths. No issues found.

No findings.

Disagree? Reply on this PR with your reasoning; the reviewer re-reads every reply.
<!-- ai-review-state W10= -->
