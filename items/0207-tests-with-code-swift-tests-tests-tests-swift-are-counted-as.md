# #207 Tests with code: Swift tests (Tests/…/*Tests.swift) are counted as code

- Kind: issue, state: closed, by cody, created 2026-12-07T16:55:28-08:00
- Labels: status:in-progress, type:bug; milestone: none

`Tests with code` does not recognise Swift tests. A Swift package keeps them under `Tests/<Target>Tests/` with a capital T, and the files are named `*Tests.swift`; `is_test` only matches lowercase `tests`, `test` and `__tests__` directories and `test_*`, `*_test.*`, `*.test.*` or `*.spec.*` names. So an iOS change that ships its tests is reported as "Code changed without tests", and the test files themselves are listed as code.

Seen on bryantserver/progress#485 (iOS sign-in backoff fix, ten files with tests in ProgressKit/Tests/ProgressKitTests). Earlier progress iOS PRs passed only because they also touched web tests.

Fix: match test directory names case-insensitively, and treat `*Tests.swift` / `*Test.swift` as test files (the XCTest and Swift Testing convention, which also covers Xcode test targets such as `AppTests/`).

## cody, 2026-12-07T16:55:32-08:00

Claude (session "Progress sync backoff fix") has this; it blocks bryantserver/progress#485.

## cody, 2026-12-07T17:38:21-08:00

PR #208 is green with no AI review findings. Merging it was refused by the session permission classifier (it changes a gate every repo relies on), so it waits for Cody.

## cody, 2026-12-07T21:13:00-08:00

Fixed by #208, merged as 00c1aa1 and verified on main; branch deleted. Progress #485 is re-running its gate against it.
