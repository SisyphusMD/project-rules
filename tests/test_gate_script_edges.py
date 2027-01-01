"""What the gate scripts' own tests leave out: each run as a program, and the paths an ordinary PR never takes."""

from __future__ import annotations

import importlib.util
import io
import json
import runpy
import subprocess
import sys
import urllib.error
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / ".forgejo/scripts"
API = {"FORGEJO_URL": "https://forgejo.example", "REPO": "example/rules", "TOKEN": "job"}


@pytest.fixture
def load(monkeypatch: pytest.MonkeyPatch):
    def loaded(name: str):
        for key, value in API.items():
            monkeypatch.setenv(key, value)
        spec = importlib.util.spec_from_file_location(name.replace("-", "_"), SCRIPTS / f"{name}.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    return loaded


@pytest.fixture
def program(monkeypatch: pytest.MonkeyPatch):
    """Runs a script as its job does, in this process so that coverage sees it."""
    def run(name: str, *args: str, **env: str) -> None:
        for key, value in {**API, **env}.items():
            monkeypatch.setenv(key, value)
        monkeypatch.setattr(sys, "argv", [name, *args])
        runpy.run_path(str(SCRIPTS / f"{name}.py"), run_name="__main__")
    return run


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A repository with one commit, as the current folder."""
    subprocess.run(["git", "init", "-q", tmp_path], check=True)
    (tmp_path / "app.py").write_text("x = 1\n")
    subprocess.run(["git", "-C", tmp_path, "add", "app.py"], check=True)
    subprocess.run(["git", "-C", tmp_path, "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                    "commit", "-q", "-m", "c"], check=True)
    monkeypatch.chdir(tmp_path)
    return tmp_path


def answers(monkeypatch: pytest.MonkeyPatch, reply) -> list[str]:
    asked = []

    def urlopen(req, timeout):
        asked.append(req.full_url)
        body = io.BytesIO(json.dumps(reply(req.full_url)).encode())
        body.headers = {}
        return body

    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    return asked


def test_copies_match_compares_the_two_folders_it_is_given(program, capsys) -> None:
    root = str(SCRIPTS.parents[1])
    with pytest.raises(SystemExit) as done:
        program("copies-match", root, root, PRIVATE="false")
    assert done.value.code == 0
    assert "every copied file matches" in capsys.readouterr().out


def test_diff_size_and_tests_with_code_read_the_two_commits_they_are_given(program, repo, capsys) -> None:
    program("diff-size", "HEAD", "HEAD", PR_BODY="")
    assert "0 changed lines" in capsys.readouterr().out
    program("tests-with-code", "HEAD", "HEAD", PR_BODY="")
    assert "No code changed." in capsys.readouterr().out


def test_no_ai_credit_reads_the_pull_request_of_its_event(program, monkeypatch, tmp_path, capsys) -> None:
    # As a program: only this reaches the call under `__main__`.
    (tmp_path / "event.json").write_text(json.dumps({"pull_request": {
        "number": 3, "title": "a fix", "body": "Closes #2", "user": {"login": "cody"}}}))
    person = {"name": "Cody", "email": "cody@example.invalid"}
    asked = answers(monkeypatch, lambda url: [
        {"sha": "a" * 40, "commit": {"message": "a fix", "author": person, "committer": person}}])
    program("no-ai-credit", GITHUB_EVENT_PATH=str(tmp_path / "event.json"))
    assert "/repos/example/rules/pulls/3/commits?" in asked[-1]
    assert "No AI credit" in capsys.readouterr().out


def test_issue_link_reads_the_issue_the_description_names(program, monkeypatch, capsys) -> None:
    asked = answers(monkeypatch, lambda url: {"private": True, "title": "a bug", "state": "open"})
    program("issue-link", PR_BODY="Closes #2")
    assert asked[-1] == "https://forgejo.example/api/v1/repos/example/rules/issues/2"
    assert "#2: a bug (open)" in capsys.readouterr().out


def test_issue_link_does_not_take_a_server_error_for_a_missing_issue(program, monkeypatch) -> None:
    def reply(url: str) -> dict:
        if "/issues/" in url:
            raise urllib.error.HTTPError(url, 502, "Bad Gateway", {}, None)
        return {"private": True}

    answers(monkeypatch, reply)
    with pytest.raises(urllib.error.HTTPError, match="502"):
        program("issue-link", PR_BODY="Closes #2")


def test_the_archive_of_an_empty_repo_makes_its_own_folder(program, monkeypatch, tmp_path) -> None:
    answers(monkeypatch, lambda url: [])
    program("issue-archive", str(tmp_path / "new"))
    assert json.loads((tmp_path / "new/json/items.json").read_text()) == []


def test_archive_entries_without_an_id_are_all_kept(load, monkeypatch) -> None:
    archive = load("issue-archive")
    replies = iter([[{"name": "a"}, {"name": "a"}], []])
    monkeypatch.setattr(archive, "get", lambda path, check: next(replies))
    assert list(archive.pages("/labels", None)) == [{"name": "a"}, {"name": "a"}]


def test_the_archive_stops_asking_after_a_thousand_pages(load, monkeypatch) -> None:
    archive, asked = load("issue-archive"), []
    monkeypatch.setattr(archive, "get", lambda path, check: asked.append(path) or [{"id": len(asked)}])
    assert len(list(archive.pages("/issues", None))) == len(asked) == 1000


def test_lines_before_the_first_job_belong_to_none(load) -> None:
    head, jobs = load("copies-match").jobs(["name: CI", "jobs:", "  # why", "  a:", "    uses: x"])
    assert (head, jobs) == (["name: CI", "jobs:"], {"a": ["    uses: x"]})


def test_drift_names_the_manifests_on_each_side(load, monkeypatch) -> None:
    # A stand-in key: the real one, ai_review, is compared only where it is "required", so it cannot differ.
    manifest = load("manifest")
    monkeypatch.setattr(manifest, "HOST_KEYS", ("visibility",))
    sides = {"a": {"visibility": "public"}, "b": {"visibility": "private"}, "c": {"visibility": "public"}}
    assert manifest.drift(sides) == ["visibility differs between a, c | b"]
    monkeypatch.setattr(manifest, "load", sides.get)
    with pytest.raises(SystemExit, match="visibility differs"):
        manifest.main(["drift", "a", "b"])
