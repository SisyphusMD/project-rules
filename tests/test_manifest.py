"""The owner manifest the gate jobs read: its schema, the env lines they get, drift and visibility (#133).
The host addresses are the owner's Actions variables, handed in as HOST_<name> (#168)."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / ".forgejo/scripts/manifest.py"
GOOD = {
    "visibility": "private",
    "mirrors": ["https://backup.example"],
    "decided_by": "Cody and Anna",
    "bot_email": "issue-archive+acme@noreply.example.com",
    "ai_review": "required",
}
EXEMPT = {**GOOD, "ai_review": {"exempt": "acme/.project-rules#7"}}
# The three keys the Actions variables replaced, as a manifest not yet migrated still has them.
LEGACY = {
    "llm_url": "http://llm.example:8080/v1/chat/completions",
    "package_index": "https://mirror.example/pypi.org/simple/",
    "release_mirror": "https://mirror.example/github.com",
}
HOST = {
    "HOST_LLM_URL": "http://llm.example:8080/v1/chat/completions",
    "HOST_PACKAGE_INDEX": "https://mirror.example/pypi.org/simple/",
    "HOST_RELEASE_MIRROR": "https://mirror.example/github.com",
}
SECRET = "https://internal.example/very-private-path"
STRONG = {"HOST_LLM_URL_STRONG": "http://review-gateway.example:8080/v1/chat/completions",
          "HOST_MODEL_STRONG": "codex/sol"}


def run(tmp_path: Path, command: str, *files: object, host: dict | None = None) -> subprocess.CompletedProcess[str]:
    paths = []
    for i, data in enumerate(files):
        path = tmp_path / f"m{i}.json"
        path.write_text(data if isinstance(data, str) else json.dumps(data))
        paths.append(str(path))
    clean = {k: v for k, v in os.environ.items() if not k.startswith("HOST_")}
    return subprocess.run([sys.executable, "-I", SCRIPT, command, *paths],
                          capture_output=True, text=True, check=False,
                          env={**clean, **(HOST if host is None else host)})


EXPECTED = [
    "AI_REVIEW=required", "AI_REVIEW_EXEMPT=",
    "VISIBILITY=private",
    "BOT_EMAIL=issue-archive+acme@noreply.example.com",
    "LLM_URL=http://llm.example:8080/v1/chat/completions",
    "PACKAGE_INDEX=https://mirror.example/pypi.org/simple/",
    "RELEASE_MIRROR=https://mirror.example/github.com",
]


def test_a_valid_manifest_and_the_host_variables_become_env_lines_for_the_job(tmp_path: Path) -> None:
    result = run(tmp_path, "env", GOOD)
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == EXPECTED


def test_a_manifest_still_holding_the_host_keys_reads_the_same_and_its_values_are_ignored(tmp_path: Path) -> None:
    # Between the variables landing and each owner's manifest dropping the keys, nothing breaks.
    stale = dict.fromkeys(LEGACY, "https://stale.example/x")
    for manifest in ({**GOOD, **LEGACY}, {**GOOD, **stale}):
        result = run(tmp_path, "env", manifest)
        assert result.returncode == 0, result.stderr
        assert result.stdout.splitlines() == EXPECTED


def test_the_strong_route_is_optional_and_reaches_the_job_as_a_pair(tmp_path: Path) -> None:
    result = run(tmp_path, "env", GOOD, host={**HOST, **STRONG})
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [*EXPECTED, "LLM_URL_STRONG=http://review-gateway.example:8080/v1/chat/completions",
                                          "MODEL_STRONG=codex/sol"]
    assert run(tmp_path, "env", GOOD).stdout.splitlines() == EXPECTED


@pytest.mark.parametrize(("host", "problem"), [
    ({"HOST_LLM_URL_STRONG": STRONG["HOST_LLM_URL_STRONG"]}, "LLM_URL_STRONG and MODEL_STRONG come together"),
    ({"HOST_MODEL_STRONG": "codex/sol"}, "LLM_URL_STRONG and MODEL_STRONG come together"),
    ({**STRONG, "HOST_LLM_URL_STRONG": "file:///x"}, "LLM_URL_STRONG is not a URL"),
    ({**STRONG, "HOST_MODEL_STRONG": "codex/sol\nLD_PRELOAD=/tmp/x"}, "MODEL_STRONG is not a model name"),
    ({**STRONG, "HOST_MODEL_STRONG": "codex sol"}, "MODEL_STRONG is not a model name"),
    ({**STRONG, "HOST_MODEL_STRONG": "/sol"}, "MODEL_STRONG is not a model name"),
], ids=lambda value: str(value)[:40])
def test_a_bad_strong_route_fails_closed_without_echoing_it(tmp_path: Path, host: dict, problem: str) -> None:
    result = run(tmp_path, "env", GOOD, host={**HOST, **host})
    assert result.returncode != 0
    assert problem in result.stderr
    assert "review-gateway" not in result.stderr and "LD_PRELOAD" not in result.stderr
    assert result.stdout == ""


def test_an_exempt_owner_names_the_issue_and_needs_no_model(tmp_path: Path) -> None:
    host = {k: v for k, v in HOST.items() if k != "HOST_LLM_URL"}
    result = run(tmp_path, "env", EXEMPT, host=host)
    assert result.returncode == 0, result.stderr
    lines = result.stdout.splitlines()
    assert lines[:2] == ["AI_REVIEW=exempt", "AI_REVIEW_EXEMPT=acme/.project-rules#7"]
    assert not any(line.startswith("LLM_URL=") for line in lines)
    assert "PACKAGE_INDEX=https://mirror.example/pypi.org/simple/" in lines


@pytest.mark.parametrize(("manifest", "drop", "problem"), [
    (GOOD, "HOST_LLM_URL", "the owner's Actions variable LLM_URL is not set"),
    (GOOD, "HOST_PACKAGE_INDEX", "the owner's Actions variable PACKAGE_INDEX is not set"),
    (EXEMPT, "HOST_PACKAGE_INDEX", "the owner's Actions variable PACKAGE_INDEX is not set"),
    (EXEMPT, "HOST_RELEASE_MIRROR", "the owner's Actions variable RELEASE_MIRROR is not set"),
], ids=lambda value: str(value)[:30])
def test_a_missing_host_variable_fails_closed(tmp_path: Path, manifest: dict, drop: str, problem: str) -> None:
    # Forgejo hands an unset variable in as an empty string.
    for host in ({k: v for k, v in HOST.items() if k != drop}, {**HOST, drop: ""}):
        result = run(tmp_path, "env", manifest, host=host)
        assert result.returncode != 0
        assert result.stderr.strip() == problem
        assert result.stdout == ""


@pytest.mark.parametrize(("name", "value", "problem"), [
    ("HOST_PACKAGE_INDEX", "https://mirror.example/simple/\nLD_PRELOAD=/tmp/x", "PACKAGE_INDEX is not a URL"),
    ("HOST_PACKAGE_INDEX", "https://mirror.example/simple/ --extra", "PACKAGE_INDEX is not a URL"),
    ("HOST_LLM_URL", "file:///etc/passwd", "LLM_URL is not a URL"),
    ("HOST_LLM_URL", "http://llm.example:99999/v1", "LLM_URL is not a URL"),
    ("HOST_RELEASE_MIRROR", "https://mirror..example", "RELEASE_MIRROR is not a URL"),
    ("HOST_RELEASE_MIRROR", "https://mirror.example/github.com/", "RELEASE_MIRROR must not end in /"),
    ("HOST_RELEASE_MIRROR", SECRET + " x", "RELEASE_MIRROR is not a URL"),
], ids=lambda value: str(value)[:40])
def test_a_bad_host_variable_fails_and_never_echoes_its_value(tmp_path: Path, name: str, value: str,
                                                              problem: str) -> None:
    result = run(tmp_path, "env", GOOD, host={**HOST, name: value})
    assert result.returncode != 0
    assert result.stderr.strip() == f"the owner's Actions variable {problem}"
    assert "very-private" not in result.stderr and "mirror.example" not in result.stderr
    assert result.stdout == ""


def test_only_env_needs_the_host_variables(tmp_path: Path) -> None:
    assert run(tmp_path, "check", GOOD, host={}).returncode == 0
    assert run(tmp_path, "drift", GOOD, GOOD, host={}).returncode == 0


@pytest.mark.parametrize(("change", "problem"), [
    ({"bot_email": None}, "missing key 'bot_email'"),
    ({"mirrors": None}, "missing key 'mirrors'"),
    ({"visibility": None}, "missing key 'visibility'"),
    ({"decided_by": None}, "missing key 'decided_by'"),
    ({"ai_review": None}, "ai_review must be"),
    ({"ai_review": "off"}, "ai_review must be"),
    ({"ai_review": {"exempt": "a reason"}}, "ai_review must be"),
    ({"ai_review": {"exempt": "acme/k8s#9", "until": "x"}}, "ai_review must be"),
    ({"ai_review": {"exempt": 976}}, "ai_review must be"),
    ({"ai_review": {"exempt": "acme/k8s#0"}}, "ai_review must be"),
    ({"ai_review": {"exempt": "acme/..#1"}}, "ai_review must be"),
    ({"ai_review": {"exempt": "../k8s#1"}}, "ai_review must be"),
    ({"mirror_url": "https://backup.example"}, "unknown key 'mirror_url'"),
    ({"visibility": "internal"}, 'visibility must be "public" or "private"'),
    ({"mirrors": "https://backup.example"}, "mirrors must be a list of distinct URLs"),
    ({"mirrors": []}, "mirrors must be a list of distinct URLs"),
    ({"mirrors": ["https://a.example", "https://a.example"]}, "mirrors must be a list of distinct URLs"),
    ({"mirrors": ["https://a.example", "ftp://b.example"]}, "mirrors must be a list of distinct URLs"),
    ({"mirrors": ["https://a.example", 7]}, "mirrors must be a list of distinct URLs"),
    ({"decided_by": "cody"}, "decided_by is not names"),
    ({"decided_by": "Cody\nX=1"}, "decided_by is not names"),
    # A key the variables replaced is still checked while it lingers, so a typo cannot hide there.
    ({"package_index": "https://mirror.example/simple/\nLD_PRELOAD=/tmp/x"}, "package_index is not a URL"),
    ({"llm_url": "file:///etc/passwd"}, "llm_url is not a URL"),
    ({"llm_url": "http://llm.example:0/v1"}, "llm_url is not a URL"),
    ({"llm_url": "https://."}, "llm_url is not a URL"),
    ({"release_mirror": 7}, "release_mirror is not a URL"),
    ({"bot_email": "bot@example\nX=1"}, "bot_email is not an email address"),
], ids=lambda value: str(value)[:40])
def test_an_invalid_manifest_fails_and_says_why(tmp_path: Path, change: dict, problem: str) -> None:
    data = {k: v for k, v in {**GOOD, **change}.items() if v is not None}
    for command in ("env", "check"):
        result = run(tmp_path, command, data)
        assert result.returncode != 0
        assert problem in result.stderr
        assert result.stdout == ""


@pytest.mark.parametrize("key", ["llm_url", "package_index", "release_mirror", "bot_email", "decided_by"])
def test_a_bad_value_is_never_echoed_into_the_log(tmp_path: Path, key: str) -> None:
    result = run(tmp_path, "check", {**GOOD, key: SECRET + " x"})
    assert result.returncode != 0
    assert "very-private" not in result.stderr


@pytest.mark.parametrize("text", ["", "{", "[]", '"required"'])
def test_a_file_that_is_not_a_manifest_fails(tmp_path: Path, text: str) -> None:
    result = run(tmp_path, "env", text)
    assert result.returncode != 0
    assert "m0.json" in result.stderr


def test_a_missing_manifest_fails(tmp_path: Path) -> None:
    result = subprocess.run([sys.executable, "-I", SCRIPT, "env", str(tmp_path / "none.json")],
                            capture_output=True, text=True, check=False)
    assert result.returncode != 0
    assert "cannot read the manifest" in result.stderr


@pytest.mark.parametrize("args", [[], ["env"], ["lint", "x"], ["env", "a", "b"], ["visibility", "a"]])
def test_a_bad_command_line_prints_the_usage(args: list[str]) -> None:
    result = subprocess.run([sys.executable, "-I", SCRIPT, *args], capture_output=True, text=True, check=False)
    assert result.returncode != 0
    assert "Usage:" in result.stderr


def test_check_takes_several_manifests_and_fails_on_any(tmp_path: Path) -> None:
    assert run(tmp_path, "check", GOOD, EXEMPT).stdout.strip() == "2 manifests valid"
    assert run(tmp_path, "check", GOOD, {**GOOD, "ai_review": "no"}).returncode != 0


def test_owners_that_differ_only_in_owner_keys_pass_the_drift_check(tmp_path: Path) -> None:
    public = {**GOOD, "visibility": "public", "mirrors": ["https://backup.example", "https://github.com/acme"],
              "decided_by": "Cody", "bot_email": "issue-archive+other@noreply.example.com"}
    result = run(tmp_path, "drift", GOOD, GOOD, public)
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("3 manifests agree on ai_review")


def test_an_owner_with_a_recorded_exemption_is_no_drift(tmp_path: Path) -> None:
    # An exempt owner shares the git host with the others and keeps its exemption (#168).
    result = run(tmp_path, "drift", GOOD, GOOD, EXEMPT)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("key", ["llm_url", "package_index", "release_mirror"])
def test_a_lingering_host_key_is_never_compared(tmp_path: Path, key: str) -> None:
    # The variables replaced them, so owners that differ there, or only one still has one, agree.
    result = run(tmp_path, "drift", GOOD, {**GOOD, **LEGACY}, {**GOOD, key: "https://other.example"})
    assert result.returncode == 0, result.stderr


def test_drift_validates_every_manifest_first(tmp_path: Path) -> None:
    result = run(tmp_path, "drift", GOOD, {**GOOD, "bot_email": "nope"})
    assert result.returncode != 0
    assert "bot_email is not an email address" in result.stderr


def repo(name: str, private: bool) -> dict:
    return {"name": name, "full_name": f"acme/{name}", "private": private}


def test_repos_that_follow_the_policy_pass(tmp_path: Path) -> None:
    result = run(tmp_path, "visibility", GOOD, [repo(".project-rules", True), repo("app", True)], [repo("b", True)])
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "3 repos match the owner's policy"


def test_a_public_manifest_repo_passes_under_a_public_owner(tmp_path: Path) -> None:
    public = {**GOOD, "visibility": "public"}
    result = run(tmp_path, "visibility", public, [repo(".project-rules", False), repo("tool", False)])
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("visibility", ["public", "private"])
def test_a_private_manifest_repo_passes_under_either_policy(tmp_path: Path, visibility: str) -> None:
    result = run(tmp_path, "visibility", {**GOOD, "visibility": visibility}, [repo(".project-rules", True)])
    assert result.returncode == 0, result.stderr


def test_a_public_manifest_repo_under_a_private_owner_is_named(tmp_path: Path) -> None:
    result = run(tmp_path, "visibility", GOOD, [repo(".project-rules", False)])
    assert result.returncode != 0
    assert result.stderr.strip() == "acme/.project-rules is public, but the owner's policy is private"


def test_a_public_manifest_still_naming_host_addresses_fails(tmp_path: Path) -> None:
    # The keys go before the repo goes public, or the hosts would be public with it.
    public = {**GOOD, "visibility": "public", **LEGACY}
    result = run(tmp_path, "visibility", public, [repo(".project-rules", False)])
    assert result.returncode != 0
    assert result.stderr.strip() == ("acme/.project-rules is public, but its env.json still has "
                                     "llm_url, package_index, release_mirror")
    assert "mirror.example" not in result.stderr


def test_a_public_repo_under_a_private_owner_is_named(tmp_path: Path) -> None:
    result = run(tmp_path, "visibility", GOOD, [repo("app", True), repo("site", False)])
    assert result.returncode != 0
    assert result.stderr.strip() == "acme/site is public, but the owner's policy is private"


def test_a_private_repo_under_a_public_owner_is_counted_not_named(tmp_path: Path) -> None:
    public = {**GOOD, "visibility": "public"}
    repos = [repo(".project-rules", True), repo("tool", False), repo("secret-plans", True)]
    result = run(tmp_path, "visibility", public, repos)
    assert result.returncode != 0
    assert result.stderr.strip() == "1 private repo(s) under an owner whose policy is public"


def test_a_repo_list_that_cannot_be_read_fails(tmp_path: Path) -> None:
    result = run(tmp_path, "visibility", GOOD, "{")
    assert result.returncode != 0
    assert "cannot read the repo list" in result.stderr


def test_importing_the_script_runs_nothing() -> None:
    spec = importlib.util.spec_from_file_location("manifest", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.validate(GOOD) == []


def test_a_repeated_key_fails_rather_than_the_last_one_winning(tmp_path: Path) -> None:
    text = json.dumps(GOOD)[:-1] + ', "ai_review": {"exempt": "acme/k8s#1"}}'
    result = run(tmp_path, "env", text)
    assert result.returncode != 0
    assert "repeated key 'ai_review'" in result.stderr


def test_the_highest_port_is_a_valid_url(tmp_path: Path) -> None:
    assert run(tmp_path, "env", GOOD, host={**HOST, "HOST_LLM_URL": "http://llm.example:65535/v1"}).returncode == 0
