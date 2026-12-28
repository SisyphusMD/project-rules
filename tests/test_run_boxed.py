"""run-boxed.sh: what each container gets, and that every failure reaches the caller."""

from __future__ import annotations

import io
import json
import os
import re
import subprocess
import tarfile
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ".forgejo/scripts/run-boxed.sh"
IMAGE = "example.org/runner:1.2@sha256:" + "a" * 64
# Notes what it was asked and given, then answers. GET and INSIDE say how the two containers end.
DOCKER = """#!/usr/bin/env python3
import json, os, subprocess, sys, time
call = sys.argv[1:]
given = sys.stdin.buffer.read() if call[0] == "run" else b""
with open(os.environ["CALLS"], "a") as log:
    log.write(json.dumps([call, given.hex()]) + "\\n")
if call[0] == "run":
    get = call[call.index("--name") + 1].endswith("-get")
    if get:
        print("wheels")
    print("::error::from the download" if get else "::error::from inside", file=sys.stderr if get else sys.stdout)
    sys.stdout.flush()
    end = os.environ["GET" if get else "INSIDE"]
    if end == "hang":
        open(os.environ["CALLS"] + ".pid", "w").write(str(os.getpid()))
        time.sleep(20)
        print("::error::late", flush=True)
    if end == "really":
        # The container's own part, with a folder in place of its root.
        script, *words = call[call.index("-ec") + 1:]
        root = os.environ["CALLS"] + ".root"
        for name in ("/tmp", "/usr/local/bin"):
            os.makedirs(root + name)
            script = script.replace(name + "/", root + name + "/")
        sys.exit(subprocess.run(["bash", "-ec", script, *words], input=given, check=False).returncode)
    sys.exit(int(end))
"""


class Box:
    """A small repository with the script, and a docker that only takes notes."""

    def __init__(self, folder: Path) -> None:
        self.folder, self.calls, self.repo = folder, folder / "calls", folder / "repo"
        (folder / "docker").write_text(DOCKER)
        (folder / "docker").chmod(0o755)
        (folder / "tmp").mkdir()
        (self.repo / ".forgejo/scripts").mkdir(parents=True)
        (self.repo / "docs").mkdir()
        (self.repo / SCRIPT).write_text((ROOT / SCRIPT).read_text())
        (self.repo / ".forgejo/box-image").write_text(f"# renovate: a comment\n{IMAGE}\n")
        (self.repo / "docs/a.txt").write_text("a")
        (self.repo / "list.txt").write_text("package==1 --hash=sha256:0")
        (self.repo / "more.txt").write_text("other==1 --hash=sha256:0\n")
        for args in (("init", "-q"), ("add", "."),
                     ("-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", "commit", "-qm", "x")):
            subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)
        (self.repo / "not-committed").write_text("x")

    def start(self, *args: str, get: str = "0", inside: str = "0") -> subprocess.Popen[str]:
        # Both outputs in one stream, as the runner sees them. From another folder, with paths as the caller sees them.
        return subprocess.Popen(
            ["bash", self.repo / SCRIPT, *args], cwd=self.folder, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            env={"PATH": f"{self.folder}:{os.environ['PATH']}", "CALLS": str(self.calls), "GET": get, "INSIDE": inside,
                 "SOME_TOKEN": "hush", "TMPDIR": str(self.folder / "tmp")})

    def run(self, *args: str, **ends: str) -> tuple[int, list[str]]:
        process = self.start(*args, **ends)
        log = process.communicate(timeout=30)[0]
        assert not list((self.folder / "tmp").iterdir())
        return process.returncode, [line for line in log.splitlines() if line]

    def seen(self) -> list[tuple[list[str], bytes]]:
        lines = self.calls.read_text().splitlines() if self.calls.exists() else []
        return [(call, bytes.fromhex(given)) for call, given in map(json.loads, lines)]


@pytest.fixture
def box(tmp_path: Path) -> Box:
    return Box(tmp_path)


def options(call: list[str]) -> list[str]:
    return call[:call.index(IMAGE)]


def unpacked(given: bytes) -> dict[str, dict[str, bytes]]:
    """The files in each archive the container was given."""
    found = {}
    with tarfile.open(fileobj=io.BytesIO(given)) as outer:
        for member in filter(tarfile.TarInfo.isfile, outer):
            content = outer.extractfile(member).read()
            name = member.name.removeprefix("./")
            if name in ("files.tar", "tools.tar", "input.tar"):
                with tarfile.open(fileobj=io.BytesIO(content)) as inner:
                    found[name] = {m.name.removeprefix("./"): inner.extractfile(m).read() for m in inner if m.isfile()}
            else:
                found[name] = {name: content}
    return found


def test_the_command_gets_the_commit_and_nothing_else(box: Box) -> None:
    assert box.run("the", "command", "--list")[0] == 0
    (call, given), (removed, _) = box.seen()
    assert call[-3:] == ["the", "command", "--list"]
    assert options(call)[options(call).index("--network") + 1] == "none"
    assert {"--rm", "--cap-drop=ALL", "--security-opt=no-new-privileges:true"} <= set(options(call))
    assert removed[:2] == ["rm", "-fv"] and call[call.index("--name") + 1] in removed
    got = unpacked(given)
    assert set(got["files.tar"]) == {SCRIPT, ".forgejo/box-image", "docs/a.txt", "list.txt", "more.txt"}
    assert got["tools.tar"] == got["input.tar"] == {} and "list" not in got


def test_no_option_opens_the_container(box: Box) -> None:
    assert box.run("--network", "--list", "repo/list.txt", "--tool", "docker", "--input", "repo/docs", "x")[0] == 0
    calls = [call for call, _ in box.seen() if call[0] == "run"]
    assert len(calls) == 2
    known = {"run", "-i", "--rm", "--cap-drop=ALL", "--security-opt=no-new-privileges:true", "--memory=3g", "--memory-swap=3g",
             "--pids-limit=1024"}
    for call in calls:
        name = call.index("--name")
        assert set(options(call[:name] + call[name + 2:])) == known
        assert "hush" not in " ".join(call)


def test_the_download_gets_only_the_lists(box: Box) -> None:
    assert box.run("--list", "repo/list.txt", "--list", "repo/more.txt", "x")[0] == 0
    (get, online), (call, offline), _ = box.seen()
    both = b"package==1 --hash=sha256:0\nother==1 --hash=sha256:0\n\n"
    assert online == both and "--network" not in get
    assert "--require-hashes --only-binary :all:" in " ".join(get)
    got = unpacked(offline)
    assert got["list"] == {"list": both} and got["wheels.tar"] == {"wheels.tar": b"wheels\n"}
    assert "none" in options(call) and "--no-index" in " ".join(call)


def test_only_the_named_files_and_programs(box: Box) -> None:
    (box.repo / "docs/new.txt").write_text("new")
    assert box.run("--network", "--files", "docs", "--tool", "docker", "--input", "repo/docs", "--", "--odd")[0] == 0
    call, given = box.seen()[0]
    assert "--network" not in options(call) and call[-1] == "--odd"
    got = unpacked(given)
    assert got["files.tar"] == {"docs/a.txt": b"a"}
    assert list(got["tools.tar"]) == ["docker"]
    assert got["input.tar"] == {"docs/a.txt": b"a", "docs/new.txt": b"new"}


def test_a_time_limit(box: Box) -> None:
    box.run("x")
    box.run("--timeout", "60", "x")
    assert [re.search(r" timeout -k 30 (\d+) ", " ".join(call))[1] for call, _ in box.seen() if call[0] == "run"] == ["900", "60"]


@pytest.mark.parametrize("args", [
    (), ("--",), ("--network",), ("--list",), ("--list", ""), ("--unknown", "x"), ("--timeout", "0", "x"), ("--timeout", "1h", "x"),
    ("--list", "missing", "x"), ("--tool", "missing", "x"), ("--input", "missing", "x"), ("--files", "missing", "x"),
    ("--tool", "repo", "x"), ("--input", "link", "x"), ("--input", "link/", "x"), ("--input", "line\n", "x"), ("--tool", ".hidden", "x"),
    ("--input", "repo/docs", "--input", "docs", "x"), ("--tool", "docker", "--tool", "docs/docker", "x"),
    ("--list", "empty.txt", "x"), ("--list", "address.txt", "x"), ("--list", "no-hash.txt", "x"),
])
def test_a_mistake_in_the_call_runs_nothing(box: Box, args: tuple[str, ...]) -> None:
    (box.folder / "docs").mkdir()
    for name, text in {"line": "", "line\n": "", ".hidden": "", "docs/docker": "", "empty.txt": "# nothing\n", "no-hash.txt": "a==1\n",
                       "address.txt": "a @ https://example.org/a.whl --hash=sha256:0\n"}.items():
        (box.folder / name).write_text(text)
    (box.folder / "link").symlink_to("repo/docs")
    assert box.run(*args)[0] not in (0, None)
    assert [call for call, _ in box.seen() if call[0] == "run"] == []


@pytest.mark.parametrize("text", ["", "# only a comment\n", "runner:1.2\n", f"{IMAGE}\n{IMAGE}\n", f"--privileged {IMAGE}\n"])
def test_the_image_is_one_with_its_digest(box: Box, text: str) -> None:
    (box.repo / ".forgejo/box-image").write_text(text)
    code, log = box.run("x")
    assert (code, box.seen()) == (2, []) and "needs one image" in log[-2]


def test_without_an_image_file_nothing_runs(box: Box) -> None:
    (box.repo / ".forgejo/box-image").unlink()
    assert (box.run("x")[0], box.seen()) == (2, [])


def test_the_whole_commit_goes_in_whatever_its_attributes_say(box: Box) -> None:
    (box.repo / ".gitattributes").write_text("docs export-ignore\nlist.txt export-subst\n")
    (box.repo / "list.txt").write_text("$Format:%H$\n")
    (box.repo / "docs/link").symlink_to("/etc/hostname")
    subprocess.run(["git", "-C", box.repo, "add", ".gitattributes", "list.txt", "docs"], check=True)
    subprocess.run(["git", "-C", box.repo, "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", "commit", "-qm", "y"], check=True)
    assert box.run("x")[0] == 0
    given = box.seen()[0][1]
    got = unpacked(given)["files.tar"]
    assert got["docs/a.txt"] == b"a" and got["list.txt"] == b"$Format:%H$\n"
    with tarfile.open(fileobj=io.BytesIO(given)) as outer, tarfile.open(fileobj=outer.extractfile("./files.tar")) as files:
        assert files.getmember("./docs/link").linkname == "/etc/hostname"


def test_the_help_shows_from_any_folder(box: Box) -> None:
    (box.repo / ".forgejo/box-image").unlink()
    done = subprocess.run(["bash", "run-boxed.sh", "x"], cwd=box.repo / ".forgejo/scripts", capture_output=True, text=True, check=False)
    assert done.returncode == 2 and "Usage: .forgejo/scripts/run-boxed.sh" in done.stderr


def test_a_program_keeps_the_name_it_was_given_by(box: Box) -> None:
    (box.folder / "tool-v5").write_text("five")
    (box.folder / "tool").symlink_to("tool-v5")
    assert box.run("--tool", "tool", "x")[0] == 0
    assert unpacked(box.seen()[0][1])["tools.tar"] == {"tool": b"five"}


def test_the_containers_part_runs_the_command(box: Box) -> None:
    (box.folder / "--odd").write_text('#!/bin/sh\necho "odd in $(basename "$PWD"): $(ls) + $1 + $(cat)"\nexit 5\n')
    (box.folder / "mytool").write_text("#!/bin/sh\n")
    (box.folder / "--odd").chmod(0o755)
    code, log = box.run("--files", "docs", "--tool", "mytool", "--input", "repo/docs", "--", "--odd", "a  b", inside="really")
    assert code == 5 and "odd in work: docs + a  b + " in log
    root = Path(f"{box.calls}.root")
    assert os.access(root / "usr/local/bin/mytool", os.X_OK)
    assert (root / "tmp/input/docs/a.txt").read_text() == "a"


def test_the_downloads_part_is_valid_shell(box: Box) -> None:
    box.run("--list", "repo/list.txt", "x")
    for call, _ in box.seen()[:2]:
        subprocess.run(["bash", "-n", "-c", call[call.index("-ec") + 1]], check=True)


@pytest.mark.parametrize("code", ["1", "7", "124"])
def test_the_exit_code_comes_through(box: Box, code: str) -> None:
    assert box.run("x", inside=code)[0] == int(code)


def test_a_failed_download_runs_nothing(box: Box) -> None:
    code, log = box.run("--list", "repo/list.txt", "x", get="1")
    assert code == 1
    assert [call[0] for call, _ in box.seen()] == ["run", "rm"]
    assert re.fullmatch(r"::[0-9a-f]{32}::", log[-1])


def test_log_commands_are_off_until_the_end(box: Box) -> None:
    log = box.run("--list", "repo/list.txt", "x", inside="1")[1]
    marker = re.fullmatch(r"::stop-commands::([0-9a-f]{32})", log[0])[1]
    assert log[1:] == ["::error::from the download", "::error::from inside", f"::{marker}::"]


def test_uncommitted_changes_are_named(box: Box) -> None:
    (box.repo / "docs/a.txt").write_text("changed")
    assert "left out" in box.run("x")[1][0]
    assert unpacked(box.seen()[0][1])["files.tar"]["docs/a.txt"] == b"a"


def test_two_runs_have_their_own_names(box: Box) -> None:
    box.run("x")
    box.run("x")
    names = [call[call.index("--name") + 1] for call, _ in box.seen() if call[0] == "run"]
    assert len(set(names)) == 2


@pytest.mark.parametrize("ends", [{"get": "hang"}, {"inside": "hang"}])
def test_a_cancelled_run_cleans_up_at_once(box: Box, ends: dict[str, str]) -> None:
    process = box.start("--list", "repo/list.txt", "x", **ends)
    for _ in range(100):
        if len(box.seen()) == (1 if "get" in ends else 2):
            break
        time.sleep(0.1)
    pid = Path(f"{box.calls}.pid")
    while not (pid.exists() and pid.read_text()):
        time.sleep(0.05)
    process.terminate()
    # Its docker would still hold the log open, so this also waits for that one.
    log = process.communicate(timeout=10)[0].splitlines()
    assert process.returncode == 130
    with pytest.raises(ProcessLookupError):
        os.kill(int(pid.read_text()), 0)
    assert box.seen()[-1][0][:2] == ["rm", "-fv"]
    assert re.fullmatch(r"::[0-9a-f]{32}::", log[-1]) and "::error::late" not in log
    assert not list((box.folder / "tmp").iterdir())


def test_a_link_in_a_folder_stays_a_link(box: Box) -> None:
    (box.folder / "outside").write_text("not given")
    (box.repo / "docs/link").symlink_to(box.folder / "outside")
    assert box.run("--input", "repo/docs", "x")[0] == 0
    given = box.seen()[0][1]
    assert unpacked(given)["input.tar"] == {"docs/a.txt": b"a"} and b"not given" not in given
