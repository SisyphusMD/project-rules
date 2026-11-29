"""The shared jobs take every host-specific value from the owner's manifest or its Actions variables,
never their own text (#136, #168)."""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".forgejo" / "workflows"
FETCH = "Fetch the gate scripts"
READ = "Read the owner's manifest"
HANDOFF = "The manifest's values reach later steps"
READERS = [("gate-lint.yml", "lint"), ("gate-lint.yml", "secrets"), ("review.yml", "review"),
           ("archive.yml", "archive")]
GOOD = {
    "visibility": "private",
    "mirrors": ["https://backup.example"],
    "decided_by": "Cody",
    "bot_email": "issue-archive+acme@noreply.example.com",
    "ai_review": "required",
}
# What the read step's env: maps in from ${{ vars.* }}.
HOST = {
    "HOST_LLM_URL": "http://llm.example:8080/v1/chat/completions",
    "HOST_PACKAGE_INDEX": "https://mirror.example/pypi.org/simple/",
    "HOST_RELEASE_MIRROR": "https://mirror.example/github.com",
}
# The strong route's pair (#169) is optional, so the fixture leaves it unset, but every read step maps it in.
VARIABLES = {name: f"${{{{ vars.{name.removeprefix('HOST_')} }}}}"
             for name in [*HOST, "HOST_LLM_URL_STRONG", "HOST_MODEL_STRONG"]}


def steps(workflow: str, job: str) -> list[dict]:
    return yaml.safe_load((WORKFLOWS / workflow).read_text())["jobs"][job]["steps"]


def step(workflow: str, job: str, name: str) -> dict:
    return next(s for s in steps(workflow, job) if s.get("name") == name)


def proven() -> dict:
    return step("owners.yml", "manifests", READ)


@pytest.mark.parametrize("where", READERS)
def test_every_copy_of_the_read_step_is_the_one_the_tests_workflow_proves(where: tuple[str, str]) -> None:
    assert step(*where, READ) == proven()


@pytest.mark.parametrize("where", READERS)
def test_the_manifest_is_read_after_the_fetch_and_before_any_checkout(where: tuple[str, str]) -> None:
    found = steps(*where)
    names = [s.get("name") for s in found]
    checkouts = [i for i, s in enumerate(found) if "checkout" in s.get("uses", "")]
    assert names.index(FETCH) < names.index(READ)
    assert all(names.index(READ) < i for i in checkouts)


@pytest.mark.parametrize(("where", "name", "variable", "source"), [
    (("gate-lint.yml", "lint"), "Install linters", "PACKAGE_INDEX", "the owner Actions variable"),
    (("gate-lint.yml", "secrets"), "gitleaks over the PR head's history", "RELEASE_MIRROR",
     "the owner Actions variable"),
    (("archive.yml", "archive"), "Export to the issue-archive branch", "BOT_EMAIL", "the owner manifest"),
])
def test_a_job_takes_its_host_value_from_the_read_step_or_fails(where: tuple[str, str], name: str,
                                                                variable: str, source: str) -> None:
    found = step(*where, name)
    assert f"${{{variable}:?from {source}}}" in found["run"]
    assert "https://" not in found["run"]
    # Only through the read step, which validated it, never straight from vars.
    assert variable not in found.get("env", {})


@pytest.mark.parametrize("where", [*READERS, ("owners.yml", "manifests")])
def test_the_read_step_takes_the_host_addresses_from_the_owners_actions_variables(where: tuple[str, str]) -> None:
    env = step(*where, READ)["env"]
    assert {k: v for k, v in env.items() if k.startswith("HOST_")} == VARIABLES
    assert "vars." not in step(*where, READ)["run"]


def test_the_handoff_check_re_reads_the_same_variables() -> None:
    assert step("owners.yml", "manifests", HANDOFF)["env"] == VARIABLES


def test_the_review_gets_its_model_endpoint_only_from_the_manifest() -> None:
    env = step("review.yml", "review", "Review the PR")["env"]
    assert not {"LLM_URL", "AI_REVIEW", "AI_REVIEW_EXEMPT"} & set(env)


def run_read(tmp_path: Path, manifest: object | None, token: str = "t",
             host: dict | None = None) -> tuple[subprocess.CompletedProcess[str], str]:
    repos = tmp_path / "host"
    if manifest is not None:
        source = repos / "acme/.project-rules.git"
        source.mkdir(parents=True)
        (source / "env.json").write_text(manifest if isinstance(manifest, str) else json.dumps(manifest))
        git = ["git", "-C", source, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run([*git, "init", "-q", "-b", "main"], check=True)
        subprocess.run([*git, "add", "env.json"], check=True)
        subprocess.run([*git, "commit", "-qm", "m"], check=True)
    # macOS has no timeout(1) and its base64 has no -w; the runner has both. A file:// clone
    # ignores the header anyway.
    shim = tmp_path / "bin/timeout"
    shim.parent.mkdir()
    shim.write_text('#!/bin/sh\nshift\nexec "$@"\n')
    (shim.parent / "base64").write_text("#!/bin/sh\ncat >/dev/null\necho eDp0\n")
    for tool in shim.parent.iterdir():
        tool.chmod(0o755)
    run = proven()["run"].replace("/tmp/gate", str(ROOT)).replace("/tmp/manifest", str(tmp_path / "m"))
    github_env = tmp_path / "github_env"
    github_env.write_text("")
    clean = {k: v for k, v in os.environ.items() if not k.startswith("HOST_")}
    result = subprocess.run(
        ["bash", "-c", run], capture_output=True, text=True, check=False,
        env={**clean, **(HOST if host is None else host), "PATH": f"{shim.parent}:{os.environ['PATH']}",
             "FORGEJO_URL": f"file://{repos}", "OWNER": "acme", "TOKEN": token, "GITHUB_ENV": str(github_env)},
    )
    return result, github_env.read_text()


def test_without_the_owner_token_the_read_fails_before_trying(tmp_path: Path) -> None:
    result, env = run_read(tmp_path, GOOD, token="")
    assert result.returncode != 0
    assert "No PROJECT_RULES_TOKEN" in result.stderr
    assert env == ""


@pytest.mark.parametrize("where", [*READERS, ("owners.yml", "manifests")])
def test_the_manifest_is_read_with_the_owner_token_not_the_job_token(where: tuple[str, str]) -> None:
    # The manifest is private and the job token cannot read another repo, so it must be the
    # bot token the owner keeps as an Actions secret.
    assert step(*where, READ)["env"]["TOKEN"] == "${{ secrets.PROJECT_RULES_TOKEN }}"


def test_the_owners_checks_use_the_owner_token_too() -> None:
    owners = yaml.safe_load((WORKFLOWS / "owners.yml").read_text())
    for job in owners["jobs"].values():
        for s in job["steps"]:
            if "TOKEN" in s.get("env", {}):
                assert s["env"]["TOKEN"] == "${{ secrets.PROJECT_RULES_TOKEN }}", s.get("name")


def test_the_read_step_hands_the_values_to_later_steps(tmp_path: Path) -> None:
    result, env = run_read(tmp_path, GOOD)
    assert result.returncode == 0, result.stderr
    assert re.fullmatch(r"owner manifest: acme/\.project-rules [0-9a-f]{40}\n", result.stdout)
    assert "PACKAGE_INDEX=https://mirror.example/pypi.org/simple/\n" in env
    assert "AI_REVIEW=required\n" in env


EXEMPT = {**GOOD, "ai_review": {"exempt": "acme/.project-rules#1"}}
EXEMPT_HOST = {k: v for k, v in HOST.items() if k != "HOST_LLM_URL"}


NAMES = ("AI_REVIEW", "AI_REVIEW_EXEMPT", "VISIBILITY", "LLM_URL", "PACKAGE_INDEX", "RELEASE_MIRROR", "BOT_EMAIL")


def run_handoff(tmp_path: Path, env_text: str, runner: dict | None = None,
                host: dict | None = None) -> subprocess.CompletedProcess[str]:
    """The handoff step after run_read, with env_text as what $GITHUB_ENV delivered."""
    values = dict(line.split("=", 1) for line in env_text.splitlines())
    clean = {k: v for k, v in os.environ.items() if k not in NAMES and not k.startswith("HOST_")}
    run = (step("owners.yml", "manifests", HANDOFF)["run"].replace("/tmp/gate", str(ROOT))
           .replace("/tmp/manifest", str(tmp_path / "m")).replace("/tmp/expected", str(tmp_path / "expected")))
    return subprocess.run(["bash", "-c", run], capture_output=True, text=True, check=False,
                          env={**clean, **(runner or {}), **(HOST if host is None else host), **values})


@pytest.mark.parametrize(("manifest", "host"), [(GOOD, HOST), (EXEMPT, EXEMPT_HOST)], ids=["required", "exempt"])
def test_the_handoff_check_passes_on_what_the_read_step_writes(tmp_path: Path, manifest: dict, host: dict) -> None:
    result, env = run_read(tmp_path, manifest, host=host)
    assert result.returncode == 0, result.stderr
    check = run_handoff(tmp_path, env, host=host)
    assert check.returncode == 0, check.stderr
    assert "PACKAGE_INDEX arrived" in check.stdout
    assert "mirror.example" not in check.stdout


@pytest.mark.parametrize("runner", [{}, {"BOT_EMAIL": "someone@else.example"}], ids=["unset", "runner-has-one"])
def test_the_handoff_check_names_a_value_that_did_not_arrive(tmp_path: Path, runner: dict) -> None:
    _, env = run_read(tmp_path, GOOD)
    dropped = "\n".join(line for line in env.splitlines() if not line.startswith("BOT_EMAIL="))
    check = run_handoff(tmp_path, dropped, runner)
    assert check.returncode != 0
    assert "BOT_EMAIL was not handed on by the read step" in check.stderr


def test_a_missing_manifest_fails_the_step_and_says_where_to_put_one(tmp_path: Path) -> None:
    result, env = run_read(tmp_path, None)
    assert result.returncode != 0
    assert result.stderr.strip() == "Cannot read acme/.project-rules: every owner keeps its settings in its env.json."
    assert "file:" not in result.stderr
    assert env == ""


def test_an_invalid_manifest_fails_the_step_and_hands_on_nothing(tmp_path: Path) -> None:
    result, env = run_read(tmp_path, {**GOOD, "bot_email": "bot@example\nX=1"})
    assert result.returncode != 0
    assert "bot_email is not an email address" in result.stderr
    assert env == ""


def test_an_unset_or_invalid_host_variable_fails_the_step_and_hands_on_nothing(tmp_path: Path) -> None:
    for host, problem in (({**HOST, "HOST_PACKAGE_INDEX": ""}, "PACKAGE_INDEX is not set"),
                          ({**HOST, "HOST_PACKAGE_INDEX": "https://x.example/ --index-url=evil"},
                           "PACKAGE_INDEX is not a URL")):
        result, env = run_read(tmp_path / problem.split()[-1], host=host, manifest=GOOD)
        assert result.returncode != 0
        assert f"the owner's Actions variable {problem}" in result.stderr
        assert "x.example" not in result.stderr
        assert env == ""


def test_a_manifest_not_yet_migrated_still_reads(tmp_path: Path) -> None:
    legacy = {**GOOD, "llm_url": "http://old.example/v1", "package_index": "https://old.example/simple/",
              "release_mirror": "https://old.example/github.com"}
    result, env = run_read(tmp_path, legacy)
    assert result.returncode == 0, result.stderr
    assert "PACKAGE_INDEX=https://mirror.example/pypi.org/simple/\n" in env
    assert "old.example" not in env


def test_the_visibility_check_lists_repos_signed_out() -> None:
    # The reader bot is restricted and sees only the manifests, so a listing with its token
    # would hide the very public repos the check looks for.
    run = step("owners.yml", "visibility", "Compare each owner's repos with its policy")["run"]
    listing = next(line for line in run.splitlines() if "/repos?limit=" in line)
    assert "Authorization" not in listing and "TOKEN" not in listing
    assert "curl -fsS " in listing and "set -euo pipefail" in run


def test_the_owners_checks_never_run_a_pull_requests_code_with_the_owner_token() -> None:
    # Its token reads every owner's private manifest, so PRs get main's copy (pull_request_target)
    # and the default checkout of main, never the head.
    owners = yaml.safe_load((WORKFLOWS / "owners.yml").read_text())
    assert "pull_request" not in owners[True] and "pull_request_target" in owners[True]
    for job in owners["jobs"].values():
        for s in job["steps"]:
            assert "with" not in s, s


@pytest.mark.parametrize("name", sorted(p.name for p in WORKFLOWS.glob("*.yml")))
def test_every_run_step_parses_as_bash(name: str) -> None:
    # An apostrophe inside a double-quoted ${VAR:?message} is an unterminated quote to bash, and the
    # step then fails before running anything (#174).
    jobs = yaml.safe_load((WORKFLOWS / name).read_text()).get("jobs", {})
    for job in jobs.values():
        for item in job.get("steps", []):
            if "run" in item:
                result = subprocess.run(["bash", "-n"], input=item["run"], capture_output=True, text=True,
                                        check=False)
                assert result.returncode == 0, (item.get("name"), result.stderr)
