"""The drift check must notice a changed or missing file, and a lock that would check nothing."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

CHECK = Path(__file__).resolve().parent.parent / "shared" / "packaging" / "check-standard-sync.py"


def check(consumer: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CHECK), str(consumer)], capture_output=True, text=True, check=False
    )


def lock(consumer: Path, files: object) -> None:
    (consumer / "STANDARD.lock").write_text(json.dumps({"source_tag": "v1", "files": files}))


def test_an_unchanged_file_is_in_sync_and_an_edited_or_missing_one_is_not(tmp_path: Path) -> None:
    shared = tmp_path / "shared.sh"
    shared.write_text("echo one\n")
    lock(tmp_path, {"shared.sh": hashlib.sha256(shared.read_bytes()).hexdigest()})
    result = check(tmp_path)
    assert (result.returncode, result.stdout) == (0, "standard in sync: 1 files match v1\n")

    shared.write_text("echo two\n")
    result = check(tmp_path)
    assert result.returncode == 1
    assert "DRIFTED  shared.sh" in result.stderr

    shared.unlink()
    result = check(tmp_path)
    assert result.returncode == 1
    assert "MISSING  shared.sh" in result.stderr


@pytest.mark.parametrize("files", [{}, [], None, "", ["shared.sh"]])
def test_a_lock_that_names_no_files_is_malformed_not_in_sync(tmp_path: Path, files: object) -> None:
    lock(tmp_path, files)
    result = check(tmp_path)
    assert (result.returncode, result.stdout) == (2, "")
    assert "malformed STANDARD.lock" in result.stderr


@pytest.mark.parametrize("content", [b"{", b"\xff\xfe", b'{"source_tag": "v1"}', b"[]"])
def test_a_lock_that_cannot_be_read_is_malformed(tmp_path: Path, content: bytes) -> None:
    (tmp_path / "STANDARD.lock").write_bytes(content)
    result = check(tmp_path)
    assert (result.returncode, result.stdout) == (2, "")
    assert "malformed STANDARD.lock" in result.stderr


def test_a_missing_lock_fails(tmp_path: Path) -> None:
    result = check(tmp_path)
    assert result.returncode == 2
    assert "no STANDARD.lock" in result.stderr
