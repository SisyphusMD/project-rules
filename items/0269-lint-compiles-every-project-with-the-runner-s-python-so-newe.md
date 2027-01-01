# #269 Lint compiles every project with the runner's Python, so newer syntax fails

- Kind: issue, state: open, by cody, created 2027-01-01T00:33:30-08:00
- Labels: status:blocked, type:bug; milestone: none

The shared lint job runs `python3 -m py_compile` over every `.py` file with the runner's own Python (`gate-lint.yml`, step "Python"). A project on a newer Python fails there on valid code.

Seen on January 1, 2027: a project with `target-version = "py315"` used unpacking in a comprehension, which Ruff's own fix had written. Ruff passed it, the compile step stopped with "iterable unpacking cannot be used in comprehension".

**What should happen**
The syntax is judged for the Python the project declares. Ruff already reports syntax errors for its `target-version`, so the likely fix is to drop the compile step where a project sets one, or to compile with that version. Check first what the step catches that Ruff doesn't.

**Until then**
Write such a line in a form the older Python reads too.

Depends on #245.

Written by an assistant session on Cody's behalf.
