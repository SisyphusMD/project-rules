import subprocess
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


if __name__ == "__main__":
    unittest.main()
