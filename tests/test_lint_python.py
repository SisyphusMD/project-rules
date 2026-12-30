"""The Lint job judges a pull request by the rules on main too, not only by the ones it brings (#87)."""

from __future__ import annotations

import importlib.util
import os
import runpy
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".forgejo" / "scripts" / "lint-python.py"
RUFF = str(Path(sys.executable).with_name("ruff"))
spec = importlib.util.spec_from_file_location("lint_python", SCRIPT)
lint_python = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint_python)
IDENTITY = ("-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false")
STRICT, LOOSE = 'lint.select = ["F"]\n', 'lint.select = ["E9"]\n'
BAD = "import os\n"  # F401


class Repo:
    def __init__(self, tmp: Path) -> None:
        self.dir = tmp / "repo"
        subprocess.run(["git", "init", "-q", "-b", "main", self.dir], check=True)
        self.base = self.save({"ruff.toml": STRICT, "ok.py": "X = 100\n"})

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *IDENTITY, *args], cwd=self.dir, check=True,
                              capture_output=True, text=True).stdout.strip()

    def save(self, files: dict[str, str | None]) -> str:
        for name, content in files.items():
            path = self.dir / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if content is None:
                path.unlink()
            else:
                path.write_text(content)
        self.git("add", "-f", "--", *files)
        self.git("commit", "-q", "-m", "change")
        return self.git("rev-parse", "HEAD")

    def lint(self) -> subprocess.CompletedProcess:
        self.patch.chdir(self.dir)
        code = lint_python.main(RUFF, self.base, self.git("rev-parse", "HEAD"))
        out, err = self.capfd.readouterr()
        return subprocess.CompletedProcess([], code, out, err)


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture) -> Repo:
    for name in [n for n in os.environ if n.startswith("GIT_")]:
        monkeypatch.delenv(name)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_SYSTEM", os.devnull)
    repo = Repo(tmp_path)
    repo.patch, repo.capfd = monkeypatch, capfd
    return repo


def test_clean_code_passes_and_bad_code_fails(repo: Repo) -> None:
    assert repo.lint().returncode == 0
    repo.save({"bad.py": BAD})
    result = repo.lint()
    assert (result.returncode, "F401" in result.stdout, "on main" in result.stderr) == (1, True, False)


@pytest.mark.parametrize("files", [
    {"ruff.toml": LOOSE},
    {"ruff.toml": None},
    {".ruff.toml": LOOSE},
    {"d/ruff.toml": LOOSE},
    {"d/pyproject.toml": '[tool.ruff]\nlint.select = ["E9"]\n'},
    {"ruff.toml": STRICT + 'extend-exclude = ["d"]\n'},
], ids=["loosened", "removed", "outranked", "nested", "nested pyproject", "excluded"])
def test_new_rules_do_not_excuse_the_code_that_comes_with_them(repo: Repo, files: dict[str, str | None]) -> None:
    if files == {"ruff.toml": None}:
        files = {**files, "pyproject.toml": '[tool.ruff]\nlint.select = ["E9"]\n'}
    repo.save({**files, "d/bad.py": BAD})
    result = repo.lint()
    assert (result.returncode, "on its own" in result.stderr) == (1, True), result.stdout


def test_a_file_the_rules_take_in_counts_as_rules(repo: Repo) -> None:
    repo.base = repo.save({"ruff.toml": 'extend = "rules.inc"\n', "rules.inc": STRICT})
    repo.save({"rules.inc": LOOSE, "bad.py": BAD})
    assert "on its own" in repo.lint().stderr


@pytest.mark.parametrize("setting", ["fix = true", "fix-only = true"])
def test_rules_that_repair_the_code_do_not_hide_what_was_wrong(repo: Repo, setting: str) -> None:
    repo.save({"ruff.toml": f"{setting}\n{STRICT}", "bad.py": BAD})
    assert repo.lint().returncode == 1
    assert (repo.dir / "bad.py").read_text() == BAD


def test_the_checkout_and_what_its_links_point_to_stay_as_they_are(repo: Repo, tmp_path: Path) -> None:
    repo.base = repo.save({"d/a.toml": "a = 1\n", "d/old.py": "import os\n"})
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "a.toml").write_text("mine\n")
    (outside / "link.py").write_text("X = 1\n")
    repo.git("rm", "-q", "-r", "d")
    (repo.dir / "d").symlink_to(outside)
    (repo.dir / "link.py").symlink_to(outside / "link.py")
    repo.git("add", "d", "link.py")
    repo.save({"ruff.toml": STRICT + "line-length = 99\n"})
    assert repo.lint().returncode == 0
    assert (outside / "a.toml").read_text() == "mine\n"
    assert repo.git("status", "--porcelain") == ""


def test_a_directory_that_becomes_a_file_is_still_judged(repo: Repo) -> None:
    repo.base = repo.save({"component.py/ruff.toml": LOOSE})
    repo.git("rm", "-q", "component.py/ruff.toml")
    repo.save({"component.py": BAD, "ruff.toml": LOOSE})
    assert "on its own" in repo.lint().stderr


def test_rules_cannot_be_displaced_by_a_directory(repo: Repo) -> None:
    repo.base = repo.save({"ruff.toml": 'lint.select = ["E501"]\nline-length = 9\n'})
    repo.git("rm", "-q", "ruff.toml")
    repo.save({"ruff.toml/helper.py": "Y = 1\n", "bad.py": "LONG = 123456789\n"})
    result = repo.lint()
    assert (result.returncode, "'ruff.toml/helper.py' is under" in result.stderr) == (1, True)


@pytest.mark.parametrize("kind", ["a link", "a file"])
def test_rules_whose_directory_is_replaced_are_missed(repo: Repo, kind: str) -> None:
    repo.base = repo.save({"ruff.toml": 'extend = "config/base.toml"\n', "config/base.toml": STRICT,
                           "loose/base.toml": LOOSE})
    repo.git("rm", "-q", "config/base.toml")
    if kind == "a link":
        (repo.dir / "config").symlink_to("loose")
    else:
        (repo.dir / "config").write_text("")
    repo.git("add", "config")
    repo.save({"ruff.toml": 'extend = "loose/base.toml"\n', "bad.py": BAD})
    result = repo.lint()
    assert (result.returncode, "'config/base.toml' holds rules on main" in result.stderr) == (1, True)


def test_a_rules_file_cannot_turn_into_code(repo: Repo) -> None:
    repo.base = repo.save({"ruff.toml": 'extend = "config.py"\nextend-exclude = ["config.py"]\n', "config.py": STRICT})
    repo.save({"ruff.toml": LOOSE, "config.py": BAD})
    result = repo.lint()
    assert (result.returncode, "rules use 'config.py'" in result.stderr) == (1, True)


def test_a_broken_fixture_that_ruff_never_reads_does_not_matter(repo: Repo) -> None:
    repo.base = repo.save({"ruff.toml": STRICT + 'extend-exclude = ["fixtures"]\n',
                           "fixtures/pyproject.toml": "{{ name }}\n",
                           "fixtures/example/ruff.toml": 'extend = "../common.toml"\n'})
    repo.save({"new.py": "X = 1\n"})
    assert repo.lint().returncode == 0


def test_a_repair_may_move_the_rules_to_another_file(repo: Repo) -> None:
    repo.base = repo.save({"ruff.toml": 'required-version = "==0.0.1"\n' + STRICT})
    repo.save({"ruff.toml": 'extend = "base.toml"\n', "base.toml": STRICT})
    assert repo.lint().returncode == 0


def test_a_repository_that_is_a_package_keeps_its_name(repo: Repo) -> None:
    repo.git("rm", "-q", "ruff.toml")
    repo.base = repo.save({"pyproject.toml": '[tool.ruff]\nlint.select = ["I"]\n', "__init__.py": "",
                           "a.py": f"import requests\n\nfrom {repo.dir.name} import foo\n"})
    repo.save({"pyproject.toml": '[tool.ruff]\nlint.select = ["I"]\n[project]\nversion = "2"\n', "CHANGELOG.md": "2\n"})
    assert repo.lint().returncode == 0


def test_a_file_type_that_main_adds_is_judged(repo: Repo) -> None:
    repo.base = repo.save({"ruff.toml": STRICT + 'extension = {rpy = "python"}\ninclude = ["*.rpy"]\n', "a.rpy": BAD})
    repo.save({"ruff.toml": STRICT, "a.rpy": "X = 1\n"})
    assert repo.lint().returncode == 0
    repo.save({"b.rpy": BAD})
    assert "on its own" in repo.lint().stderr


def test_rules_in_a_file_that_looks_like_code_count_as_rules(repo: Repo) -> None:
    config = 'extend = "config.py"\nextend-exclude = ["config.py"]\n'
    repo.base = repo.save({"ruff.toml": config, "config.py": STRICT})
    repo.save({"config.py": LOOSE, "bad.py": BAD})
    assert "on its own" in repo.lint().stderr


def test_code_behind_a_link_is_judged(repo: Repo) -> None:
    (repo.dir / "tool.py").symlink_to("bin/tool")
    repo.git("add", "tool.py")
    repo.base = repo.save({"bin/tool": "X = 1\n"})
    repo.save({"bin/tool": BAD, "ruff.toml": STRICT + 'extend-exclude = ["tool.py"]\n'})
    assert "on its own" in repo.lint().stderr


def rules(repo: Repo) -> tuple[set[str], set[str]]:
    repo.patch.chdir(repo.dir)
    return lint_python.rules_files(lint_python.tree("HEAD"))


def test_the_rules_are_followed_from_file_to_file(repo: Repo) -> None:
    repo.git("rm", "-q", "ruff.toml")
    repo.save({"pyproject.toml": '[tool.ruff]\nextend = "a/x.toml"\n', "a/x.toml": 'extend = "../b.toml"\n',
               "b.toml": STRICT, "c/pyproject.toml": "tool = 1\n", "d/pyproject.toml": "[tool]\n", "other.toml": ""})
    assert rules(repo) == ({"pyproject.toml", "a/x.toml", "b.toml", "c/pyproject.toml", "d/pyproject.toml"}, set())


def test_rules_that_extend_each_other_end(repo: Repo) -> None:
    repo.save({"ruff.toml": 'extend = "b.toml"\n', "b.toml": 'extend = "ruff.toml"\n'})
    assert rules(repo) == ({"ruff.toml", "b.toml"}, set())


@pytest.mark.parametrize("config", [
    'extend = "$HOME/rules.toml"\n', 'extend = "../rules.toml"\n', 'extend = "/etc/rules.toml"\n', 'extend = "~/rules.toml"\n',
    'extend = "a.py/rules.toml"\n',
    "\ufeffextend = 'rules.toml'\n", None,
], ids=["a variable", "outside", "absolute", "the home folder", "under a file or link", "TOML that Python cannot read", "a link"])
def test_rules_that_cannot_be_followed_stop_the_check_until_a_rules_change_corrects_them(
        repo: Repo, config: str | None) -> None:
    if config is None:
        repo.git("mv", "ruff.toml", "shared.cfg")
        (repo.dir / "ruff.toml").symlink_to("shared.cfg")
        repo.git("add", "ruff.toml")
        repo.git("commit", "-q", "-m", "link")
        repo.base = repo.git("rev-parse", "HEAD")
    else:
        repo.base = repo.save({"ruff.toml": config, "a.py": "A = 1\n"})
    assert rules(repo)[1] == {"ruff.toml"}
    repo.patch.setattr(lint_python, "check", lambda ruff, where: 0)
    (repo.dir / "ruff.toml").unlink()
    repo.save({"ruff.toml": STRICT})
    assert repo.lint().returncode == 0
    repo.save({"new.py": "X = 1\n"})
    result = repo.lint()
    assert (result.returncode, "which rules main has: 'ruff.toml'" in result.stderr) == (1, True)


def test_rules_that_cannot_be_followed_do_not_reach_main(repo: Repo) -> None:
    (repo.dir.parent / "rules.toml").write_text(STRICT)
    repo.save({"ruff.toml": 'extend = "../rules.toml"\n'})
    result = repo.lint()
    assert (result.returncode, "which rules this pull request has: 'ruff.toml'" in result.stderr) == (1, True)


def test_rules_that_no_longer_run_can_be_repaired_on_their_own(repo: Repo) -> None:
    repo.base = repo.save({"ruff.toml": 'required-version = "==0.0.1"\n' + STRICT})
    repo.save({"ruff.toml": STRICT})
    assert repo.lint().returncode == 0


def test_a_tab_at_the_start_of_a_name_is_kept(repo: Repo) -> None:
    repo.save({"\tok.py": BAD, "ruff.toml": LOOSE})
    assert "on its own" in repo.lint().stderr


def test_the_file_is_a_command(repo: Repo) -> None:
    repo.patch.chdir(repo.dir)
    repo.patch.setattr(sys, "argv", ["lint-python.py", RUFF, repo.base, repo.base])
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(str(SCRIPT), run_name="__main__")
    assert stop.value.code == 0


def test_a_python_file_the_pull_request_removes_is_not_judged(repo: Repo) -> None:
    repo.base = repo.save({"old.py": BAD, "old.ipynb": "{}", "stub.pyi": BAD})
    repo.save({"old.py": None, "old.ipynb": None, "stub.pyi": None})
    assert repo.lint().returncode == 0


def test_a_repo_without_python_passes(repo: Repo) -> None:
    repo.save({"ok.py": None, "ruff.toml": None})
    assert repo.lint().returncode == 0


def test_loosening_a_rule_on_its_own_passes_and_then_the_code_does(repo: Repo) -> None:
    repo.base = repo.save({"ruff.toml": LOOSE})
    assert repo.lint().returncode == 0
    repo.save({"bad.py": BAD})
    assert repo.lint().returncode == 0


def test_stricter_rules_apply_to_the_pull_request_that_brings_them(repo: Repo) -> None:
    repo.save({"ruff.toml": 'lint.select = ["F", "E501"]\nline-length = 5\n'})
    assert repo.lint().returncode == 1


def test_a_pull_request_behind_main_is_not_judged_by_rules_it_has_not_seen(repo: Repo) -> None:
    repo.git("checkout", "-q", "-b", "pr")
    repo.save({"other.toml": "a = 1\n", "long.py": "Y = 123456789\n"})
    repo.git("checkout", "-q", "main")
    repo.base = repo.save({"ruff.toml": 'lint.select = ["E501"]\nline-length = 5\n'})
    repo.git("checkout", "-q", "pr")
    assert repo.lint().returncode == 0


def test_a_tracked_file_is_read_although_gitignore_names_it(repo: Repo) -> None:
    repo.save({".gitignore": "bad.py\n", "bad.py": BAD})
    assert repo.lint().returncode == 1


def test_an_odd_file_name_is_handled(repo: Repo) -> None:
    repo.save({"a b\n/ruff.toml": LOOSE, "a b\n/bad.py": BAD})
    assert "on its own" in repo.lint().stderr


def test_the_job_runs_the_fetched_script_with_the_history_it_needs() -> None:
    steps = yaml.safe_load((ROOT / ".forgejo/workflows/gate-lint.yml").read_text())["jobs"]["lint"]["steps"]
    step = next(s for s in steps if s.get("name") == "Python")
    assert 'python3 -I /tmp/gate/.forgejo/scripts/lint-python.py /tmp/lint/bin/ruff "$BASE_SHA" "$HEAD_SHA"' in step["run"]
    assert step["env"] == {"BASE_SHA": "${{ github.event.pull_request.base.sha }}",
                           "HEAD_SHA": "${{ github.event.pull_request.head.sha }}"}
    checkout = next(s for s in steps if "checkout" in s.get("uses", ""))
    assert checkout["with"]["fetch-depth"] == 0
