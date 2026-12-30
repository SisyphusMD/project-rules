"""Every pinned version is one Renovate can see, and every update PR it opens can pass the gates.

Renovate here only reads what .renovaterc.json describes, and a pin it cannot see is never bumped
and never reported; an update PR the required checks refuse is never merged. These checks are the
only thing that notices either.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = sorted((ROOT / ".forgejo/workflows").glob("*.yml"))
CONFIG = json.loads((ROOT / ".renovaterc.json").read_text())


def python_regex(js):
    return re.compile(js.replace("(?<", "(?P<"))


def managed(path):
    rel = path.relative_to(ROOT).as_posix()
    return [python_regex(m["matchStrings"][0]) for m in CONFIG["customManagers"]
            if any(re.search(p.strip("/"), rel) for p in m["managerFilePatterns"])]


class RenovatePinsTest(unittest.TestCase):
    def test_sha_pinned_actions_name_their_version(self):
        for wf in WORKFLOWS:
            for n, line in enumerate(wf.read_text().splitlines(), 1):
                if re.search(r"uses: \S+@[0-9a-f]{40}", line):
                    self.assertRegex(line, r"@[0-9a-f]{40} # v\d", f"{wf.name}:{n}")

    def test_setup_python_pins_an_exact_interpreter(self):
        for wf in WORKFLOWS:
            for n, line in enumerate(wf.read_text().splitlines(), 1):
                if "python-version:" in line:
                    self.assertRegex(line, r'python-version: "\d+\.\d+\.\d+"', f"{wf.name}:{n}")

    def test_every_version_pin_carries_a_matching_annotation(self):
        files = [*WORKFLOWS, *sorted((ROOT / "shared/packaging").glob("*.sh"))]
        pin = re.compile(r'^\s*[A-Z][A-Z0-9_]*[:=] *"?v?\d+\.\d+|==\d')
        for f in files:
            lines = f.read_text().splitlines()
            matched = set()
            for rx in managed(f):
                for m in rx.finditer(f.read_text()):
                    matched.add(f.read_text()[:m.end()].count("\n"))
            for n, line in enumerate(lines):
                if pin.search(line) and "SHA256" not in line and "$" not in line.split("==")[-1]:
                    self.assertIn(n, matched, f"{f.relative_to(ROOT)}:{n + 1} has no annotation "
                                  "Renovate reads")

    def test_the_lock_lists_are_managed_and_every_package_has_a_hash(self):
        folder = ROOT / ".forgejo/requirements"
        self.assertEqual(sorted(p.name for p in folder.iterdir()), ["lint.in", "lint.txt", "tests.in", "tests.txt"])
        self.assertIn("pip-compile", CONFIG["enabledManagers"])
        patterns = [p.strip("/") for p in CONFIG["pip-compile"]["managerFilePatterns"]]
        waits = [r["minimumReleaseAge"] for r in CONFIG["packageRules"] if r.get("matchManagers") == ["pip-compile"]]
        self.assertEqual(waits, ["1 day"])
        self.assertIs(CONFIG["pip-compile"]["lockFileMaintenance"]["enabled"], False)
        for name, tools in (("lint", {"ruff", "yamllint"}), ("tests", {"pytest"})):
            text = (folder / f"{name}.txt").read_text()
            self.assertTrue(any(re.search(p, f".forgejo/requirements/{name}.txt") for p in patterns), name)
            # Renovate reads this command and repeats it. It refuses other spellings of the same options.
            # exclude-newer holds the wait however an update came about, and for a package that is new here.
            self.assertEqual(text.splitlines()[1], "#    uv pip compile --generate-hashes --universal "
                                                   "--python-version=3.11 --exclude-newer=1d "
                                                   f"{name}.in --output-file={name}.txt")
            packages = re.split(r"(?m)^(?=[A-Za-z0-9])", text)[1:]
            for package in packages:
                self.assertRegex(package, r"\A[\w.-]+==[^\n]*\\\n +--hash=sha256:[0-9a-f]{64}\b", name)
            locked = {p.splitlines()[0].removesuffix(" \\").lower() for p in packages}  # with its platform condition
            wanted = {line.lower() for line in (folder / f"{name}.in").read_text().splitlines()
                      if line and line[0] != "#"}
            self.assertLessEqual(tools, {w.split("==")[0] for w in wanted})
            # uv picks the newest version of a package only the lock file names, whatever its age.
            # Named with its version in the .in file, each one is an update of its own, after the wait.
            self.assertEqual(wanted, locked, f"{name}.in has to pin everything in {name}.txt")

    def test_tools_are_installed_from_the_lock_lists_only(self):
        installs = []
        for wf in WORKFLOWS:
            text = re.sub(r"\\\n\s*", " ", wf.read_text())
            text = re.sub(r"(?m)>-\n((?: {10}.*\n)+)", lambda m: " ".join(m[1].split()) + "\n", text)
            for line in text.splitlines():
                if line.lstrip().startswith("#") or not re.search(r"\bpip3?\b[^|;&]*\sinstall\b|\b(?:pipx|uvx|uv\s+(?:pip|run|tool|sync))\s", line):
                    continue
                self.assertIn("--require-hashes --only-binary :all:", line, wf.name)
                self.assertNotIn("==", line, wf.name)
                installs.append((wf.name, re.findall(r"-r (\S+)", line)))
        # The Lint job takes the gate's list from main. A path in the checkout would be the PR's own.
        self.assertEqual(installs, [
            ("gate-lint.yml", ["/tmp/gate/.forgejo/requirements/lint.txt"]),
            ("tests.yml", [".forgejo/requirements/lint.txt", ".forgejo/requirements/tests.txt"])])

    def test_code_file_pins_pass_tests_with_code_and_never_automerge(self):
        # A pin in a code file makes its update PR change code without tests, which the
        # tests-with-code gate refuses unless the body says why, and the job that exercises the
        # new pin is not a required check, so a person labels it for the merge queue.
        gate = re.compile(r"(?im)^[ \t]*No tests:[ \t]*(\S.*)$")
        for f in sorted((ROOT / "shared/packaging").glob("*.sh")):
            text = f.read_text()
            for rx in managed(f):
                for m in rx.finditer(text):
                    dep = m.group("depName")
                    rules = [r for r in CONFIG["packageRules"]
                             if dep in r.get("matchDepNames", [])]
                    body = "\n\n".join(n for r in rules for n in r.get("prBodyNotes", []))
                    self.assertTrue(gate.search(body), f"{dep} in {f.name}: no 'No tests:' note")
                    last = [r["automerge"] for r in CONFIG["packageRules"]
                            if "automerge" in r and ("matchDepNames" not in r
                                                     or dep in r["matchDepNames"])]
                    self.assertIs(last[-1], False, f"{dep} in {f.name} would automerge")

    def test_pr_footer_names_an_issue(self):
        self.assertRegex(CONFIG.get("prFooter", ""), r"^Refs #\d+")


if __name__ == "__main__":
    unittest.main()
