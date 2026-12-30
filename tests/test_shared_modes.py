import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SharedModes(unittest.TestCase):
    def test_every_shebang_file_is_executable(self):
        # Repos vendor these byte for byte, and Lint (ruff EXE001) fails a shebang file without +x.
        listing = subprocess.run(["git", "ls-files", "-s", "-z", "shared"], cwd=ROOT, check=True,
                                 capture_output=True, text=True).stdout
        missing = []
        for entry in filter(None, listing.split("\0")):
            meta, path = entry.split("\t", 1)
            if meta.split()[0] == "100644" and (ROOT / path).read_bytes().startswith(b"#!"):
                missing.append(path)
        self.assertEqual(missing, [])

    def test_shared_python_passes_ruff_without_a_config(self):
        # Lint runs ruff with the repo's own config, and a repo may have none (#85).
        ruff = Path(sys.executable).with_name("ruff")
        found = subprocess.run([ruff, "check", "--isolated", "--no-cache", "--output-format=concise", "shared"],
                               cwd=ROOT, capture_output=True, text=True, check=False)
        self.assertEqual(found.returncode, 0, found.stdout + found.stderr)


if __name__ == "__main__":
    unittest.main()
