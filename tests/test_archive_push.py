"""The nightly export's git steps, run against real git servers: who gets the token, and what is pushed."""

from __future__ import annotations

import base64
import os
import subprocess
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import yaml

WORKFLOWS = Path(__file__).resolve().parents[1] / ".forgejo" / "workflows"
EXPORT = "Export to the issue-archive branch"
SCRIPT = "/tmp/gate/.forgejo/scripts/issue-archive.py"
AUTH = "Basic " + base64.b64encode(b"x:job-token").decode()


@contextmanager
def git_server(root: Path, *, needs: str | None = None, redirect_reads_to: str | None = None):
    """Serve the bare repos under `root` with git's own HTTP backend; yields (url, seen headers)."""
    seen: list[str | None] = []

    class Handler(BaseHTTPRequestHandler):
        def answer(self) -> None:
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            seen.append(self.headers.get("Authorization"))
            if needs and seen[-1] != needs:
                self.send_error(401)
                return
            if redirect_reads_to and self.command == "GET":
                self.send_response(302)
                self.send_header("Location", redirect_reads_to + self.path)
                self.end_headers()
                return
            path, _, query = self.path.partition("?")
            env = {"PATH": os.environ["PATH"], "GIT_PROJECT_ROOT": str(root), "GIT_HTTP_EXPORT_ALL": "1",
                   "PATH_INFO": path, "QUERY_STRING": query, "REQUEST_METHOD": self.command,
                   "CONTENT_TYPE": self.headers.get("Content-Type", ""), "CONTENT_LENGTH": str(len(body)),
                   "HTTP_CONTENT_ENCODING": self.headers.get("Content-Encoding", ""), "REMOTE_USER": "job",
                   "GIT_PROTOCOL": self.headers.get("Git-Protocol", ""), "GIT_CONFIG_NOSYSTEM": "1"}
            out = subprocess.run(["git", "http-backend"], input=body, env=env, capture_output=True, check=True).stdout
            head, _, content = out.partition(b"\r\n\r\n")
            headers = dict(line.split(": ", 1) for line in head.decode().split("\r\n"))
            self.send_response(int(headers.pop("Status", "200").split()[0]))
            for name, value in headers.items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(content)

        do_GET = do_POST = answer

        def log_message(self, *args: object) -> None:
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", seen
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture
def remote(tmp_path: Path) -> Path:
    repo = tmp_path / "host" / "o" / "r.git"
    subprocess.run(["git", "init", "--quiet", "--bare", str(repo)], check=True)
    return repo


def run_export(tmp_path: Path, url: str, text: str) -> subprocess.CompletedProcess[str]:
    steps = yaml.safe_load((WORKFLOWS / "archive.yml").read_text())["jobs"]["archive"]["steps"]
    run = next(step["run"] for step in steps if step["name"] == EXPORT)
    assert run.count(SCRIPT) == 1
    export = tmp_path / "export.py"
    export.write_text(f"import pathlib, sys\npathlib.Path(sys.argv[1], 'issues.md').write_text({text!r})\n")
    home, work = tmp_path / "home", tmp_path / text
    home.mkdir(exist_ok=True)
    work.mkdir()
    env = {"PATH": os.environ["PATH"], "HOME": str(home), "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0",
           "TOKEN": "job-token", "FORGEJO_URL": url, "REPO": "o/r", "BOT_EMAIL": "bot@example.invalid"}
    done = subprocess.run(["bash", "-c", run.replace(SCRIPT, str(export))], cwd=work, env=env,
                          capture_output=True, text=True, check=False)
    assert not (home / ".gitconfig").exists(), "nothing may outlive the step"
    assert "job-token" not in done.stdout + done.stderr
    assert AUTH not in done.stdout + done.stderr
    return done


def test_the_branch_is_made_and_then_extended_with_the_token(tmp_path: Path, remote: Path) -> None:
    with git_server(tmp_path / "host", needs=AUTH) as (url, seen):
        for text in ("first", "second"):
            done = run_export(tmp_path, url, text)
            assert done.returncode == 0, done.stderr
    assert set(seen) == {AUTH}
    log = subprocess.run(["git", "-C", str(remote), "log", "--format=%an <%ae>", "issue-archive"],
                         capture_output=True, text=True, check=True).stdout.splitlines()
    assert log == ["issue-archive <bot@example.invalid>"] * 2


def test_a_redirect_never_takes_the_token_to_another_host(tmp_path: Path, remote: Path) -> None:
    with (git_server(tmp_path / "host") as (other_url, other_seen),
          git_server(tmp_path / "host", needs=AUTH, redirect_reads_to=other_url) as (url, seen)):
        done = run_export(tmp_path, url, "text")
    assert done.returncode != 0
    assert seen
    assert other_seen == []


@pytest.mark.parametrize("path", sorted(WORKFLOWS.glob("*.yml")), ids=lambda path: path.name)
def test_no_workflow_writes_a_global_git_setting(path: Path) -> None:
    assert "config --global" not in path.read_text()
