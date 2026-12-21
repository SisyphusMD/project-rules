import importlib.util
import os
import pathlib
import subprocess
import tempfile
import unittest
from unittest import mock

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / ".forgejo/scripts/diff-size.py"
spec = importlib.util.spec_from_file_location("diff_size", SCRIPT)
diff_size = importlib.util.module_from_spec(spec)
spec.loader.exec_module(diff_size)


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True,
                          check=True).stdout.strip()


class DiffSizeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = self.tmp.name
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "config", "user.email", "t@example.invalid")
        git(self.repo, "config", "user.name", "t")
        self.write("README", "x\n")
        self.base = self.commit()
        self.cwd = os.getcwd()
        os.chdir(self.repo)

    def tearDown(self):
        os.chdir(self.cwd)
        self.tmp.cleanup()

    def write(self, path, text):
        p = pathlib.Path(self.repo, path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def commit(self):
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "c")
        return git(self.repo, "rev-parse", "HEAD")

    def lines(self, n):
        return "".join(f"line {i}\n" for i in range(n))

    def run_main(self, head, body=""):
        with mock.patch.dict(os.environ, {"PR_BODY": body, "DIFF_LIMIT": "400"}):
            diff_size.main(self.base, head)

    def test_counts_code_but_not_tests_or_lockfiles(self):
        self.write("app/main.py", self.lines(10))
        self.write("tests/test_main.py", self.lines(500))
        self.write("web/package-lock.json", self.lines(500))
        head = self.commit()
        self.assertEqual(diff_size.changed_lines(self.base, head), 10)

    def test_hyphenated_test_scripts_and_swift_tests_do_not_count(self):
        self.write("app/main.py", self.lines(10))
        self.write("scripts/test-alerts.py", self.lines(500))
        self.write("Tests/KitTests/Helpers.swift", self.lines(500))
        self.write("AppTests/ModelTests.swift", self.lines(500))
        head = self.commit()
        self.assertEqual(diff_size.changed_lines(self.base, head), 10)

    def test_test_paths_match_tests_with_code(self):
        spec = importlib.util.spec_from_file_location("tests_with_code", SCRIPT.with_name("tests-with-code.py"))
        tests_with_code = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tests_with_code)
        for path in ("scripts/test-alerts.py", "tests/a.py", "test_a.py", "a_test.go", "a.test.ts", "a.spec.js",
                     "Tests/Kit/A.swift", "App/ModelTests.swift", "App/ModelTest.swift", "Testing/main.swift",
                     "TestKit/Kit.swift", "test/a.py", "__tests__/a.js", "Test/app.py", "contest.py", "app/main.py",
                     "testing.py"):
            with self.subTest(path=path):
                self.assertEqual(diff_size.is_test(path), tests_with_code.is_test(path))

    def test_large_whole_file_deletions_count_one_line_each(self):
        self.write("app/retired patch.py", self.lines(20_000))
        self.write("tests/test_retired.py", self.lines(500))
        self.write("package-lock.json", self.lines(500))
        self.base = self.commit()
        git(self.repo, "rm", "app/retired patch.py", "tests/test_retired.py", "package-lock.json")
        self.write("README", "x\nsmall edit\n")
        head = self.commit()
        self.run_main(head)
        self.assertEqual(diff_size.changed_lines(self.base, head), 2)

    def test_pure_rename_counts_nothing_but_rename_into_tests_counts(self):
        self.write("app/main.py", self.lines(50))
        self.base = self.commit()
        git(self.repo, "mv", "app/main.py", "app/core.py")
        renamed = self.commit()
        self.assertEqual(diff_size.changed_lines(self.base, renamed), 0)
        pathlib.Path(self.repo, "tests").mkdir()
        git(self.repo, "mv", "app/core.py", "tests/core.py")
        pathlib.Path(self.repo, "tests/core.py").write_text(self.lines(50) + "extra\n")
        moved = self.commit()
        self.assertEqual(diff_size.changed_lines(renamed, moved), 1)

    def test_binary_files_count_zero(self):
        pathlib.Path(self.repo, "logo.png").write_bytes(bytes(range(256)) * 10)
        head = self.commit()
        self.assertEqual(diff_size.changed_lines(self.base, head), 0)

    def test_empty_and_binary_deletions_still_count_as_stubs(self):
        self.write("empty", "")
        pathlib.Path(self.repo, "logo.png").write_bytes(bytes(range(256)))
        self.base = self.commit()
        git(self.repo, "rm", "empty", "logo.png")
        self.assertEqual(diff_size.changed_lines(self.base, self.commit()), 2)

    def test_attributes_added_by_the_change_do_not_hide_its_lines(self):
        self.write(".gitattributes", "large.py -diff\n")
        self.write("large.py", self.lines(401))
        head = self.commit()
        self.assertEqual(diff_size.changed_lines(self.base, head), 402)

    def test_base_attributes_still_apply_when_the_change_removes_them(self):
        self.write("data/.gitattributes", "blob.py -diff\n")
        self.base = self.commit()
        os.remove(pathlib.Path(self.repo, "data/.gitattributes"))
        self.write("data/blob.py", self.lines(401))
        head = self.commit()
        self.assertEqual(diff_size.changed_lines(self.base, head), 1)

    def test_user_attributes_are_ignored(self):
        attributes = pathlib.Path(self.repo, ".git/user-attributes")
        attributes.write_text("*.py -diff\n")
        git(self.repo, "config", "core.attributesFile", str(attributes))
        self.write("app.py", self.lines(10))
        head = self.commit()
        self.assertEqual(diff_size.changed_lines(self.base, head), 10)

    def test_at_limit_passes(self):
        self.write("app/main.py", self.lines(400))
        self.run_main(self.commit())

    def test_over_limit_fails_without_reason(self):
        self.write("app/main.py", self.lines(401))
        head = self.commit()
        with self.assertRaises(SystemExit) as e:
            self.run_main(head)
        self.assertIn("401 changed lines", str(e.exception.code))

    def test_removing_most_lines_from_a_kept_file_still_fails(self):
        self.write("app/main.py", self.lines(402))
        self.base = self.commit()
        self.write("app/main.py", self.lines(1))
        head = self.commit()
        with self.assertRaisesRegex(SystemExit, "401 changed lines"):
            self.run_main(head)

    def test_over_limit_passes_with_reason(self):
        self.write("app/main.py", self.lines(401))
        head = self.commit()
        self.run_main(head, body="Closes #1\n\nLarge diff: generated client from the API schema\n")

    def test_empty_reason_does_not_count(self):
        self.write("app/main.py", self.lines(401))
        head = self.commit()
        with self.assertRaises(SystemExit):
            self.run_main(head, body="Large diff:\n")

    def test_symlink_replaced_by_oversized_regular_file_fails(self):
        path = pathlib.Path(self.repo, "app/target.py")
        path.parent.mkdir(parents=True, exist_ok=True)
        os.symlink("other.py", path)
        self.base = self.commit()
        os.unlink(path)
        self.write("app/target.py", self.lines(401))
        head = self.commit()
        self.assertEqual(diff_size.changed_lines(self.base, head), 402)
        with self.assertRaisesRegex(SystemExit, "402 changed lines"):
            self.run_main(head)

    def test_heavy_rewrite_rename_counts_new_file_in_full(self):
        self.write("app/old.py", self.lines(401))
        self.base = self.commit()
        git(self.repo, "rm", "app/old.py")
        self.write("app/new.py", "".join(f"rewritten {i}\n" for i in range(401)))
        head = self.commit()
        self.assertEqual(diff_size.changed_lines(self.base, head), 402)
        with self.assertRaisesRegex(SystemExit, "402 changed lines"):
            self.run_main(head)


if __name__ == "__main__":
    unittest.main()
