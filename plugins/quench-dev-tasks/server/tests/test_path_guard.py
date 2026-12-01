# -*- coding: utf-8 -*-
"""Comprehensive Cross-Platform Path Guard & Workspace Sandboxing Tests.

Verifies host-invariant behavior of sanitize_workspace_path and to_workspace_relative_path
across POSIX and Windows separator semantics, Win32 aliases, and attack vectors.
"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import pytest

# Ensure server directory is in sys.path regardless of execution root
server_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if server_dir not in sys.path:
    sys.path.insert(0, server_dir)

from path_guard import (
    is_external_mount,
    is_within_real_dir,
    logical_relpath,
    sanitize_workspace_path,
    to_workspace_relative_path,
    PathTraversalError,
)

ATTACK_VECTORS = [
    # 1. Backslash Windows-style traversal (the exact vector that bypassed Ubuntu CI)
    "..\\..\\windows\\system32\\cmd.exe",
    # 2. Forward slash POSIX-style traversal
    "../../etc/passwd",
    # 3. Windows drive-relative and drive-absolute paths
    "C:foo",
    "C:\\windows\\system32",
    "d:/work/quorch",
    # 4. UNC network share
    "\\\\srv\\share\\x",
    "//srv/share/x",
    # 5. Root absolute paths
    "/abs/path",
    "/etc/shadow",
    # 6. URL / Percent-encoded traversal attempts
    "%2e%2e%2f",
    "%2e%2e%5c",
    "foo/%2e%2e/bar",
    # 7. NUL byte injection
    "a\x00/..",
    "file.txt\x00.exe",
    # 8. Multi-dot sequences (Win32 evasions)
    "....//....//",
    "..../foo",
    ".../bar",
    # 9. Direct parent references
    "..",
    "../",
    "..\\",
    # 10. Win32 trailing dot / space evasions (causes Win32 alias mutation)
    "a. ",
    "folder. ",
    "file.txt. ",
    "foo.txt.",
    "bar ",
    # 11. Nested traversal bouncing out and back
    "a\\..\\..\\b",
    "a/../../b",
    "sub/../../outside.py",
    # 12. Windows reserved device names
    "CON",
    "con.txt",
    "PRN",
    "aux.log",
    "COM1",
    "com3.py",
    "LPT2",
    "CONIN$",
    "CONOUT$",
    # 13. NTFS Alternate Data Streams (ADS)
    "file.txt:evil.exe",
    "doc.pdf:stream",
    # 14. Empty or null values
    "",
    "   ",
    "  \t\n  ",
]


@pytest.mark.parametrize("vec", ATTACK_VECTORS)
def test_attack_vectors_rejected_host_invariant(tmp_path: Path, vec: str):
    """Every traversal, UNC, drive, or Win32 evasion vector must fail-closed with PathTraversalError."""
    ws = str(tmp_path)
    with pytest.raises(PathTraversalError):
        sanitize_workspace_path(ws, vec)

    with pytest.raises(PathTraversalError):
        to_workspace_relative_path(ws, vec)


def test_none_candidate_rejected(tmp_path: Path):
    """None candidate must raise PathTraversalError."""
    ws = str(tmp_path)
    with pytest.raises(PathTraversalError):
        sanitize_workspace_path(ws, None)  # type: ignore[arg-type]


def test_valid_in_tree_paths(tmp_path: Path):
    """Valid in-tree relative paths with slashes or backslashes must resolve cleanly."""
    ws = str(tmp_path)

    # 1. Forward slash relative path
    p1 = sanitize_workspace_path(ws, "src/components/button.py")
    assert p1 == os.path.realpath(os.path.join(ws, "src", "components", "button.py"))
    assert to_workspace_relative_path(ws, "src/components/button.py") == "src/components/button.py"

    # 2. Backslash relative path (must be normalized to '/' in relative output)
    p2 = sanitize_workspace_path(ws, "docs\\dev_tasks\\task.md")
    assert p2 == os.path.realpath(os.path.join(ws, "docs", "dev_tasks", "task.md"))
    assert to_workspace_relative_path(ws, "docs\\dev_tasks\\task.md") == "docs/dev_tasks/task.md"

    # 3. In-tree parent navigation that stays confined
    p3 = sanitize_workspace_path(ws, "sub/dir/../file.py")
    assert p3 == os.path.realpath(os.path.join(ws, "sub", "file.py"))
    assert to_workspace_relative_path(ws, "sub/dir/../file.py") == "sub/file.py"


def test_must_exist_flag(tmp_path: Path):
    """must_exist=True requires physical presence on disk."""
    ws = str(tmp_path)
    existing_file = tmp_path / "valid.txt"
    existing_file.write_text("hello", encoding="utf-8")

    # Existing file passes both checks
    assert sanitize_workspace_path(ws, "valid.txt", must_exist=False) == str(existing_file.resolve())
    assert sanitize_workspace_path(ws, "valid.txt", must_exist=True) == str(existing_file.resolve())

    # Non-existent file succeeds when must_exist=False, fails when must_exist=True
    assert sanitize_workspace_path(ws, "missing.txt", must_exist=False)
    with pytest.raises(PathTraversalError, match="does not exist"):
        sanitize_workspace_path(ws, "missing.txt", must_exist=True)


def test_workspace_root_resolution_guard(tmp_path: Path):
    """Paths resolving to workspace root itself are rejected unless allow_workspace_root=True."""
    ws = str(tmp_path)

    # By default, pointing to the root itself is rejected
    with pytest.raises(PathTraversalError, match="workspace root itself"):
        sanitize_workspace_path(ws, ".")

    with pytest.raises(PathTraversalError, match="workspace root itself"):
        sanitize_workspace_path(ws, "sub/..")

    # With allow_workspace_root=True, resolves to real_ws
    assert sanitize_workspace_path(ws, ".", allow_workspace_root=True) == str(tmp_path.resolve())
    assert to_workspace_relative_path(ws, ".", allow_workspace_root=True) == "."


def test_dual_engine_posix_and_windows_invariance(tmp_path: Path):
    """Assert that paths with mixed or reversed slashes behave identically regardless of host OS."""
    ws = str(tmp_path)

    # Mixed separators in safe path
    mixed_safe = "a/b\\c/d.py"
    rel_norm = to_workspace_relative_path(ws, mixed_safe)
    assert rel_norm == "a/b/c/d.py"

    # Mixed separators in traversal path
    mixed_evil = "a/..\\..\\evil.py"
    with pytest.raises(PathTraversalError):
        sanitize_workspace_path(ws, mixed_evil)


def test_symlink_escape_defense(tmp_path: Path):
    """Symlink pointing outside workspace root must be caught by realpath + commonpath."""
    outside_dir = tempfile.mkdtemp(prefix="quench_outside_")
    outside_file = os.path.join(outside_dir, "secret.txt")
    with open(outside_file, "w", encoding="utf-8") as f:
        f.write("confidential")

    link_path = tmp_path / "leak_link"
    try:
        os.symlink(outside_dir, str(link_path))
    except (OSError, NotImplementedError):
        # On Windows without developer mode/privileges, symlink creation might fail
        pytest.skip("Symlink creation not supported in this environment")

    # Attempting to access file through symlink pointing outside workspace must be blocked
    with pytest.raises(PathTraversalError):
        sanitize_workspace_path(str(tmp_path), "leak_link/secret.txt")


def test_sibling_prefix_defense(tmp_path: Path):
    """Paths resolving to sibling directories that share a string prefix must be blocked."""
    # E.g. ws is /base/project, sibling is /base/project-evil
    ws = tmp_path / "project"
    ws.mkdir()
    sibling = tmp_path / "project-evil"
    sibling.mkdir()
    evil_file = sibling / "payload.py"
    evil_file.write_text("# evil", encoding="utf-8")

    # Access via traversal from ws to sibling sharing string prefix
    with pytest.raises(PathTraversalError):
        sanitize_workspace_path(str(ws), "../project-evil/payload.py")


def test_canonicalize_path_rejects_win32_drive_relative_ads_trailing_and_reserved(tmp_path: Path):
    from path_guard import canonicalize_path, is_within_whitelist

    ws = str(tmp_path)
    for vec in ("C:foo", "file.txt:stream", "dir/foo. ", "dir/foo.", "CON", "sub/lpt1.log"):
        with pytest.raises(PathTraversalError):
            canonicalize_path(vec, base_dir=ws)

    assert is_within_whitelist("sub/README.md", ["README.md"]) is False
    assert is_within_whitelist("README.md", ["README.md"]) is True
    assert is_within_whitelist("sub/README.md", ["*.md"]) is True


def test_canonicalize_whitelist_entries_and_subset_filtering(tmp_path: Path):
    """In-workspace absolute/mixed/./ paths normalize and deduplicate; '.' and out-of-workspace paths are dropped."""
    from path_guard import canonicalize_whitelist_entries, check_whitelist_subset

    ws = str(tmp_path)
    abs_app = os.path.join(ws, "src", "app.py")
    abs_posix = abs_app.replace("\\", "/")
    outside = os.path.abspath(os.path.join(ws, "..", "outside.py"))

    raw = [
        f"./{os.path.join('src', 'app.py')}",
        abs_app,
        abs_posix,
        "- `src\\util.py`",
        ".",
        "./",
        ws,
        outside,
        "../escape.py",
        "src/*.py",
    ]
    canon = canonicalize_whitelist_entries(raw, base_dir=ws)
    assert canon == ["src/app.py", "src/util.py", "src/*.py"]

    # Out-of-workspace and '.' dropped from whitelist so arbitrary workspace files are NOT authorized
    res = check_whitelist_subset(["src/app.py", "src/util.py"], raw, base_dir=ws)
    assert res.is_subset is True
    res_bad = check_whitelist_subset(["other/secret.py"], [".", outside, "../escape.py"], base_dir=ws)
    assert res_bad.is_subset is False
    assert "other/secret.py" in res_bad.violating_paths


def _create_dir_mount(link_path: Path, target_path: Path) -> None:
    """Create a cross-platform directory junction (Windows) or symlink (POSIX)."""
    link_path.parent.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32":
        try:
            import _winapi

            _winapi.CreateJunction(str(target_path), str(link_path))
            return
        except (OSError, AttributeError):
            pass
        try:
            subprocess.run(
                ["cmd", "/c", "mklink", "/J", str(link_path), str(target_path)],
                capture_output=True,
                check=True,
            )
            return
        except Exception:
            pass
    try:
        os.symlink(str(target_path), str(link_path), target_is_directory=True)
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f"Directory mount/symlink creation unavailable: {exc}")


def test_logical_relpath_and_is_external_mount(tmp_path: Path):
    """Verify logical_relpath preserves mount prefixes and is_external_mount/is_within_real_dir enforce confinement."""
    repo = tmp_path / "repo"
    plugin_repo = tmp_path / "plugin_repo"
    sibling_evil = tmp_path / "repo_evil"

    (repo / "src").mkdir(parents=True)
    (repo / "src" / "app.py").write_text("print('app')", encoding="utf-8")
    (repo / "internal_target").mkdir(parents=True)
    (repo / "internal_target" / "mod.py").write_text("x = 1", encoding="utf-8")
    (plugin_repo / "server").mkdir(parents=True)
    (plugin_repo / "server" / "manifest.py").write_text("# plugin", encoding="utf-8")
    sibling_evil.mkdir(parents=True)
    (sibling_evil / "evil.py").write_text("# evil", encoding="utf-8")

    ext_mount = repo / ".agents" / "plugins" / "quench-dev-tasks"
    internal_mount = repo / "internal_link"
    _create_dir_mount(ext_mount, plugin_repo)
    _create_dir_mount(internal_mount, repo / "internal_target")

    # Normal in-repo paths
    assert logical_relpath(repo / "src" / "app.py", repo) == "src/app.py"
    assert logical_relpath(repo, repo) == "."
    assert is_external_mount(repo / "src", repo) is False
    assert is_external_mount(repo / "nonexistent_dir", repo) is False
    assert is_external_mount(internal_mount, repo) is False

    # External mount preserves logical prefix and is flagged as external mount
    assert (
        logical_relpath(ext_mount / "server" / "manifest.py", repo)
        == ".agents/plugins/quench-dev-tasks/server/manifest.py"
    )
    assert is_external_mount(ext_mount, repo) is True

    # is_within_real_dir checks physical confinement and rejects sibling prefix tricks
    assert is_within_real_dir(repo / "src" / "app.py", repo) is True
    assert is_within_real_dir(repo, repo) is True
    assert is_within_real_dir(sibling_evil / "evil.py", repo) is False
    assert is_within_real_dir(plugin_repo / "server" / "manifest.py", repo) is False

    if sys.platform == "win32":
        other_drive = "Z:\\outside\\a.py" if not str(repo).upper().startswith("Z:") else "Y:\\outside\\a.py"
        assert logical_relpath(other_drive, repo).replace("\\", "/").endswith("outside/a.py")
        assert is_within_real_dir(other_drive, repo) is False

