"""The stops and refusals of tools/vendor.py and tools/check.py, run on the real files so that coverage sees them.

test_vendor.py reaches the ones here, if at all, only on a copy of the tool inside a miniature standard.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def standard(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """.ship({path: text}) sets what the standard holds, and .vendor() runs the tool on .consumer."""
    spec = importlib.util.spec_from_file_location("vendor", ROOT / "tools/vendor.py")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    shared, consumer = tmp_path / "standard/shared", tmp_path / "consumer"
    shared.mkdir(parents=True)
    consumer.mkdir()
    monkeypatch.setattr(tool, "HERE", shared.parent)
    monkeypatch.setattr(tool, "SHARED", shared)

    def ship(files: dict[str, str]) -> None:
        for old in sorted(shared.rglob("*"), reverse=True):
            old.rmdir() if old.is_dir() else old.unlink()
        for rel, text in files.items():
            (shared / rel).parent.mkdir(parents=True, exist_ok=True)
            (shared / rel).write_text(text)

    def vendor(*args: str) -> int:
        monkeypatch.setattr(sys, "argv", ["vendor.py", *(args or [str(consumer)])])
        return tool.main()

    return SimpleNamespace(tool=tool, ship=ship, vendor=vendor, consumer=consumer, root=shared.parent)


def lock(consumer: Path) -> dict:
    return json.loads((consumer / "STANDARD.lock").read_text())


def test_it_needs_one_folder_that_exists(standard, tmp_path, capsys) -> None:
    assert standard.vendor("a", "b") == 2
    assert "tools/vendor.py <consumer-repo-path>" in capsys.readouterr().err
    assert standard.vendor(str(tmp_path / "gone")) == 2
    assert "not a directory" in capsys.readouterr().err


def test_a_standard_without_files_stops_it(standard) -> None:
    with pytest.raises(SystemExit, match="holds no files"):
        standard.vendor()
    assert list(standard.consumer.iterdir()) == []


def test_a_file_the_consumer_already_had_is_replaced_and_named(standard, capsys) -> None:
    (standard.consumer / "a.sh").write_text("mine")
    standard.ship({"a.sh": "a"})
    assert standard.vendor() == 0
    assert "ADOPTED a.sh" in capsys.readouterr().err
    assert (standard.consumer / "a.sh").read_text() == "a"


def test_a_locked_path_that_resolves_outside_the_consumer_is_not_deleted(standard, tmp_path, capsys) -> None:
    standard.ship({"a.sh": "a"})
    (tmp_path / "outside").mkdir()
    (tmp_path / "outside/keep.sh").write_text("mine")
    (standard.consumer / "linked").symlink_to(tmp_path / "outside")
    (standard.consumer / "STANDARD.lock").write_text(json.dumps(
        {"files": {"linked/keep.sh": hashlib.sha256(b"mine").hexdigest()}}))
    assert standard.vendor() == 0
    assert "REFUSED linked/keep.sh: lock entry resolves outside" in capsys.readouterr().err
    assert (tmp_path / "outside/keep.sh").read_text() == "mine"


def test_a_retired_file_that_is_already_gone_needs_nothing(standard, capsys) -> None:
    standard.ship({"a.sh": "a", "b.sh": "b"})
    standard.vendor()
    (standard.consumer / "b.sh").unlink()
    standard.ship({"a.sh": "a"})
    capsys.readouterr()
    assert standard.vendor() == 0
    assert "b.sh" not in "".join(capsys.readouterr())
    assert list(lock(standard.consumer)["files"]) == ["a.sh"]


def test_a_folder_of_retired_files_makes_way_and_one_with_anything_else_stops_it(standard) -> None:
    standard.ship({"thing/inner.sh": "a", "thing/deep/more.sh": "b"})
    standard.vendor()
    (standard.consumer / "thing/empty").mkdir()
    (standard.consumer / "thing/note.txt").write_text("mine")
    standard.ship({"thing": "now a file"})
    with pytest.raises(SystemExit, match=r"thing \(holds empty, note.txt\)"):
        standard.vendor()
    assert (standard.consumer / "thing/inner.sh").exists()
    (standard.consumer / "thing/empty").rmdir()
    (standard.consumer / "thing/note.txt").unlink()
    assert standard.vendor() == 0
    assert (standard.consumer / "thing").read_text() == "now a file"


def test_a_file_where_a_folder_has_to_be_stops_it(standard) -> None:
    (standard.consumer / "thing").write_text("mine")
    standard.ship({"thing/inner.sh": "a"})
    with pytest.raises(SystemExit, match=r"thing/inner.sh \(blocked by the file at thing\)"):
        standard.vendor()
    assert (standard.consumer / "thing").read_text() == "mine"


def test_a_folder_that_fills_up_during_the_run_is_not_written_into(standard, monkeypatch) -> None:
    # Too late to stop with nothing touched: inner.sh is gone, and the old lock still names it.
    standard.ship({"thing/inner.sh": "a"})
    standard.vendor()
    standard.ship({"thing": "now a file"})
    monkeypatch.setattr(standard.tool, "prune_empty_dirs",
                        lambda consumer, removed: (consumer / "thing/late.txt").write_text("mine"))
    with pytest.raises(SystemExit, match=r"cannot vendor thing: .*late.txt"):
        standard.vendor()
    assert (standard.consumer / "thing/late.txt").read_text() == "mine"


def test_the_lock_names_the_tag_only_for_a_clean_tree_that_git_can_read(standard, monkeypatch) -> None:
    def git(*args: str) -> None:
        subprocess.run(["git", "-C", standard.root, "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                        "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args], check=True,
                       capture_output=True)

    def tag() -> str:
        standard.vendor()
        return lock(standard.consumer)["source_tag"]

    standard.ship({"a.sh": "a"})
    git("init", "-q")
    assert tag() == "(untagged working tree)"
    assert lock(standard.consumer)["source_commit"] == "(no commit)"
    git("add", "shared")
    git("commit", "-q", "-m", "c")
    git("tag", "v1.0.0")
    assert tag() == "v1.0.0"
    (standard.root / "shared/a.sh").write_text("edited")
    assert tag() == "v1.0.0 (dirty working tree)"
    # A status git cannot give is not a clean one.
    real = standard.tool.git
    monkeypatch.setattr(standard.tool, "git", lambda *args: None if args[0] == "status" else real(*args))
    assert tag() == "v1.0.0 (dirty working tree)"


def test_check_passes_on_what_vendor_wrote_and_fails_once_a_copy_is_edited(tmp_path) -> None:
    def run(tool: str, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(ROOT / "tools" / tool), *args], cwd=tmp_path,
                              capture_output=True, text=True, check=False)

    assert run("vendor.py", str(tmp_path)).returncode == 0
    checked = run("check.py")
    assert checked.returncode == 0, checked.stderr
    with (tmp_path / "packaging/retry.sh").open("a") as copy:
        copy.write("# edited\n")
    checked = run("check.py")
    assert checked.returncode != 0
    assert "packaging/retry.sh" in checked.stdout + checked.stderr


def test_check_points_at_the_file_consumers_hold() -> None:
    spec = importlib.util.spec_from_file_location("check", ROOT / "tools/check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.TARGET.is_file()
