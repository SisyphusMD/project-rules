# #158 Vendored release scripts with a shebang are not executable

- Kind: issue, state: closed, by cody, created 2026-11-28T10:00:21-08:00
- Labels: status:in-progress, type:bug; milestone: none

shared/packaging/verify-release-pr.py, verify-release-qualification.py and bottle-block.py start with #!/usr/bin/env python3 but are mode 644, so ruff's default EXE001 fails the shared Lint in every repo that vendors them (found adopting bryantserver/dnsmasq#131, part of #157). Make them executable and test that every shebang file under shared/ is.
