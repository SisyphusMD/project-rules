"""The Secrets job finds a secret whichever way the pull request that adds it tries to hide it (#87)."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".forgejo" / "scripts" / "secrets-scan.sh"
# In two halves, so that the scan of this repo does not find it.
SECRET = "ghp_" + "Z4uYt8Rw2QpL6mNb1VcX9sDf7GhJ3kEa5TiO"
IDENTITY = ("-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false")
# What gitleaks does that matters here: it reads `git log -p` with the options it is given, logs an
# error and exits 0 when git fails, skips a line with its allow comment, takes .gitleaks.toml from the
# scanned repository and .gitleaksignore from the working directory.
SCANNER = """#!/usr/bin/env bash
set -u
code=1 opts= strict=
while [ $# -gt 1 ]; do
  case $1 in
    --exit-code) code=$2; shift ;;
    --log-opts=*) opts=${1#--log-opts=} ;;
    --ignore-gitleaks-allow) strict=yes ;;
  esac
  shift
done
[ "${LOSES:-}" != --ignore-gitleaks-allow ] || strict=
[ -z "${LOSES:-}" ] || opts=${opts//$LOSES/}
[ -z "${OWN_GIT:-}" ] || PATH=${PATH#*:}
log=$(git -C "$1" log -p -U0 $opts 2>/dev/null) || [ -n "${QUIET:-}" ] || echo "1:00PM ERR git failed"
found=$(grep -a '^+.*ghp_' <<< "$log")
[ -n "$strict" ] || found=$(grep -av "gitleaks:allow" <<< "$found")
for list in "$1/.gitleaks.toml" .gitleaksignore; do
  [ ! -e "$list" ] || found=$(grep -avf "$list" <<< "$found")
done
[ -z "$found" ] || { echo "leaks found"; exit "${EXITS:-$code}"; }
"""


class Repo:
    def __init__(self, tmp: Path) -> None:
        self.dir = tmp / "repo"
        self.scanner = tmp / "gitleaks"
        self.scanner.write_text(SCANNER)
        self.scanner.chmod(0o755)
        self.env = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
                    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
        subprocess.run(["git", "init", "-q", "-b", "main", self.dir], check=True, env=self.env)
        self.base = self.save({"readme": b"hi\n"})

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *IDENTITY, *args], cwd=self.dir, check=True, env=self.env,
                              capture_output=True, text=True).stdout.strip()

    def save(self, files: dict[str, bytes]) -> str:
        for name, content in files.items():
            (self.dir / name).parent.mkdir(parents=True, exist_ok=True)
            (self.dir / name).write_bytes(content)
        self.git("add", "--", *files)
        self.git("commit", "-q", "-m", "change")
        return self.git("rev-parse", "HEAD")

    def scan(self, head: str = "", base: str = "", **env: str) -> subprocess.CompletedProcess:
        return subprocess.run(["bash", SCRIPT, self.scanner, base or self.base, head or self.git("rev-parse", "HEAD")],
                              cwd=self.dir, env={**self.env, **env}, capture_output=True, text=True, check=False)


@pytest.fixture
def repo(tmp_path: Path) -> Repo:
    return Repo(tmp_path)


LINE = f'token = "{SECRET}"\n'.encode()


@pytest.mark.parametrize("files", [
    {"a.py": LINE},
    {"a.py": LINE, ".gitattributes": b"* -diff\n"},
    {"d/a.py": LINE, "d/.gitattributes": b"*.py binary\n"},
    {"a.py": LINE, ".gitattributes": b"*.py diff=hidden\n"},
    {"a.py": LINE + b"\0"},
    {"a.py": LINE.rstrip() + b" # gitleaks:" + b"allow\n"},
], ids=["plain", "attributes", "nested attributes", "a diff driver", "nul", "the allow comment"])
def test_a_secret_is_found_however_it_is_hidden(repo: Repo, files: dict[str, bytes]) -> None:
    assert repo.scan().returncode == 0
    repo.save(files)
    assert repo.scan().returncode == 9


def test_a_secret_that_only_a_merge_adds_is_found(repo: Repo) -> None:
    repo.git("checkout", "-q", "-b", "other")
    repo.save({"b": b"b\n"})
    repo.git("checkout", "-q", "main")
    repo.save({"c": b"c\n"})
    repo.git("merge", "-q", "--no-ff", "--no-commit", "other")
    assert repo.scan().returncode == 0
    repo.save({"a.py": LINE})
    assert repo.scan().returncode == 9


def test_a_secret_removed_again_is_still_found(repo: Repo) -> None:
    repo.save({"a.py": LINE})
    repo.save({"a.py": b"gone\n"})
    assert repo.scan().returncode == 9


def test_only_the_heads_own_history_counts(repo: Repo) -> None:
    head = repo.git("rev-parse", "HEAD")
    repo.git("checkout", "-q", "--orphan", "issue-archive")
    repo.save({"issue.md": LINE})
    repo.git("checkout", "-q", "main")
    assert repo.scan(head).returncode == 0


@pytest.mark.parametrize("name", [".gitleaks.toml", ".gitleaksignore"])
def test_the_allowlists_are_the_bases(repo: Repo, name: str) -> None:
    head = repo.save({"a.py": LINE, name: b"token\n"})
    assert repo.scan().returncode == 9
    assert not (repo.dir / name).exists()
    # Merged earlier, the same list counts.
    repo.git("checkout", "-q", "-f", head)
    assert repo.scan(base=head).returncode == 0
    assert (repo.dir / name).read_text() == "token\n"


def test_a_pull_requests_own_ignore_file_does_not_disturb_the_made_up_secrets(repo: Repo) -> None:
    repo.save({".gitleaksignore": b"token\n"})
    assert repo.scan().returncode == 0


def test_a_commit_that_is_not_there_fails(repo: Repo) -> None:
    result = repo.scan("1" * 40)
    assert (result.returncode, "git failed" in result.stdout) == (1, True)


@pytest.mark.skipif(os.geteuid() == 0, reason="root writes to a read-only directory")
def test_a_scan_that_only_fails_in_the_real_repository_fails(repo: Repo) -> None:
    # Comparing a merge with a fresh one needs a temporary directory beside the objects.
    objects = repo.dir / ".git" / "objects"
    objects.chmod(0o500)
    try:
        assert repo.scan().returncode == 1
    finally:
        objects.chmod(0o700)


def test_a_git_that_stops_early_without_a_word_fails(repo: Repo, tmp_path: Path) -> None:
    repo.save({"a.py": LINE})
    repo.save({"a.py": b"gone\n"})
    real = shutil.which("git")
    (tmp_path / "bin").mkdir()
    # Killed after the newest commit, but only in the real repository.
    (tmp_path / "bin/git").write_text(f'''#!/usr/bin/env bash
if [ "$PWD" = "{repo.dir}" ] && [[ " $* " == *" log "* ]]; then "{real}" "$@" -1; exit 137; fi
exec "{real}" "$@"
''')
    (tmp_path / "bin/git").chmod(0o755)
    result = repo.scan(PATH=f"{tmp_path / 'bin'}:{os.environ['PATH']}", QUIET="1")
    assert (result.returncode, "not read to its end" in result.stdout) == (1, True)


@pytest.mark.parametrize("where", ["the pull request", "main"])
def test_a_merge_of_three_branches_is_scanned(repo: Repo, where: str) -> None:
    for name in ("x", "y"):
        repo.git("checkout", "-q", "-b", name, repo.base)
        repo.save({name: b"1\n"})
    repo.git("checkout", "-q", "main")
    repo.save({"z": b"1\n"})
    repo.git("merge", "-q", "--no-ff", "x", "y")
    if where == "main":
        repo.base = repo.git("rev-parse", "HEAD")
        repo.save({"later": b"1\n"})
    assert repo.scan().returncode == 0
    if where == "the pull request":
        (repo.dir / "a.py").write_bytes(LINE)
        repo.git("add", "a.py")
        repo.git("commit", "-q", "--amend", "-m", "merge")
        assert repo.scan().returncode == 9


@pytest.mark.parametrize(("env", "problem"), [
    ({"LOSES": "--text"}, "missed a made-up secret (attributes, exit 0)"),
    ({"LOSES": "--ignore-gitleaks-allow"}, "missed a made-up secret (comment, exit 0)"),
    ({"LOSES": "--diff-merges=remerge"}, "missed a made-up secret (merge, exit 0)"),
    ({"LOSES": "--diff-merges=separate"}, "missed a made-up secret (octopus, exit 0)"),
    ({"EXITS": "1"}, "missed a made-up secret (attributes, exit 1)"),
    ({"OWN_GIT": "1"}, "missed a made-up secret (octopus, exit 1)"),
], ids=["text", "allow comments", "merges", "merges of three", "its own error code", "a git of its own"])
def test_a_scanner_that_fails_the_controls_fails_a_clean_repo(repo: Repo, env: dict[str, str], problem: str) -> None:
    result = repo.scan(**env)
    assert result.returncode == 1
    assert problem in result.stderr


def test_the_job_runs_the_fetched_script_on_the_pull_requests_commits() -> None:
    jobs = yaml.safe_load((ROOT / ".forgejo/workflows/gate-lint.yml").read_text())["jobs"]
    step = jobs["secrets"]["steps"][-1]
    assert step["run"].rstrip().splitlines()[-1] == (
        'bash /tmp/gate/.forgejo/scripts/secrets-scan.sh /tmp/gitleaks "$BASE_SHA" "$HEAD_SHA"')
    assert step["env"]["BASE_SHA"] == "${{ github.event.pull_request.base.sha }}"
    assert step["env"]["HEAD_SHA"] == "${{ github.event.pull_request.head.sha }}"
