"""Unit tests for checkout baseline snapshot, physical scope reconciliation, and path guard invariants.

Covers Task 1.2 and Task 1.3:
- Baseline capture and serialization
- Fast path (inode+mtime+size) and slow path (sha256)
- External runner scope violation rejection (deny)
- Whitelisted modifications allowance (allow)
- Budget timeout fail-closed circuit breaker (degraded)
- Path traversal defense (../../), NUL byte injection, and cross-platform case normalization
"""

from __future__ import annotations

import inspect
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import pytest

server_dir = str(Path(__file__).resolve().parent.parent)
if server_dir not in sys.path:
    sys.path.insert(0, server_dir)

from manifest import (
    BaselineSnapshot,
    FileFingerprint,
    capture_baseline,
    get_baseline_path,
    load_baseline_snapshot,
    reconcile_workspace_against_whitelist,
    save_baseline_snapshot,
)
from path_guard import (
    PathTraversalError,
    canonicalize_path,
    check_whitelist_subset,
    comparison_key,
    is_within_whitelist,
)
from state_machine import (
    STATUS_COMPLETED,
    SLOW_PATH_HASH_QUOTA_DEFAULT,
    ScopeViolationError,
    transition_task,
)


@pytest.fixture
def workspace_with_baseline(tmp_path):
    """Setup a mock workspace with a task file and source files."""
    ws = tmp_path / "mock_repo"
    ws.mkdir()
    (ws / ".agents" / ".quorch" / "baselines").mkdir(parents=True)
    (ws / "docs" / "dev_tasks").mkdir(parents=True)
    (ws / "src").mkdir(parents=True)

    # Source files
    (ws / "src" / "app.py").write_text("print('original')", encoding="utf-8")
    (ws / "src" / "helper.py").write_text("def help(): pass", encoding="utf-8")
    (ws / "README.md").write_text("# Readme", encoding="utf-8")

    task_file = ws / "docs" / "dev_tasks" / "2026-09-24_task.md"
    task_content = """# Dev Tasks
### 任务 1.1 🔨 执行中 — Test Task
#### 【涉及文件】
```
[MODIFY] src/app.py
```
"""
    task_file.write_text(task_content, encoding="utf-8")

    snapshot = capture_baseline(str(ws), task_id="1.1", session_id="test_sess")
    return ws, task_file, snapshot


def test_baseline_capture_and_serialization(tmp_path):
    """Test capturing baseline snapshot and reloading from disk."""
    ws = tmp_path / "repo"
    ws.mkdir()
    (ws / "a.py").write_text("hello world", encoding="utf-8")

    snapshot = capture_baseline(str(ws), task_id="2.1", session_id="sess_123")
    assert snapshot.task_id == "2.1"
    assert snapshot.session_id == "sess_123"
    assert "a.py" in snapshot.fingerprints
    assert snapshot.fingerprints["a.py"].size > 0
    assert snapshot.snapshot_digest.startswith("sha256:")

    baseline_file = get_baseline_path(str(ws), "2.1")
    assert os.path.exists(baseline_file)

    loaded = load_baseline_snapshot(baseline_file)
    assert loaded.task_id == snapshot.task_id
    assert loaded.snapshot_digest == snapshot.snapshot_digest
    assert loaded.fingerprints["a.py"].digest == snapshot.fingerprints["a.py"].digest


def test_reconciliation_whitelisted_modification_allowed(workspace_with_baseline):
    """Test that modifying whitelisted files returns verdict='allow'."""
    ws, _, snapshot = workspace_with_baseline

    # Modify whitelisted file
    (ws / "src" / "app.py").write_text("print('modified')", encoding="utf-8")

    report = reconcile_workspace_against_whitelist(
        workspace_root=str(ws),
        snapshot=snapshot,
        whitelist_paths=["src/app.py"],
        unmanaged_patterns=["docs/**", "*.md"],
    )

    assert report.verdict == "allow"
    assert report.violating_files == ()
    assert report.checked_count > 0


def test_reconciliation_unmanaged_modification_allowed(workspace_with_baseline):
    """Test that modifying unmanaged files (e.g. docs, readme) is allowed."""
    ws, task_file, snapshot = workspace_with_baseline

    # Modify unmanaged file
    (ws / "README.md").write_text("# Updated Readme", encoding="utf-8")
    (ws / "docs" / "notes.md").write_text("Dev notes", encoding="utf-8")

    report = reconcile_workspace_against_whitelist(
        workspace_root=str(ws),
        snapshot=snapshot,
        whitelist_paths=["src/app.py"],
        unmanaged_patterns=["docs/**", "*.md"],
    )

    assert report.verdict == "allow"
    assert report.violating_files == ()


def test_reconciliation_out_of_scope_modification_denied(workspace_with_baseline):
    """Test that modifying files outside whitelist triggers verdict='deny'."""
    ws, _, snapshot = workspace_with_baseline

    # Rogue external runner modifies helper.py which is NOT in whitelist
    (ws / "src" / "helper.py").write_text("def rogue(): pass", encoding="utf-8")

    report = reconcile_workspace_against_whitelist(
        workspace_root=str(ws),
        snapshot=snapshot,
        whitelist_paths=["src/app.py"],
        unmanaged_patterns=["docs/**", "*.md"],
    )

    assert report.verdict == "deny"
    assert "src/helper.py" in report.violating_files


def test_reconciliation_new_rogue_file_denied(workspace_with_baseline):
    """Test that creating a new unwhitelisted code file triggers verdict='deny'."""
    ws, _, snapshot = workspace_with_baseline

    # Create new rogue file
    (ws / "src" / "rogue.py").write_text("import os; os.system('bad')", encoding="utf-8")

    report = reconcile_workspace_against_whitelist(
        workspace_root=str(ws),
        snapshot=snapshot,
        whitelist_paths=["src/app.py"],
        unmanaged_patterns=["docs/**", "*.md"],
    )

    assert report.verdict == "deny"
    assert "src/rogue.py" in report.violating_files


def test_reconciliation_fast_path_hits(workspace_with_baseline):
    """Test fast path hits when no files are modified."""
    ws, _, snapshot = workspace_with_baseline

    report = reconcile_workspace_against_whitelist(
        workspace_root=str(ws),
        snapshot=snapshot,
        whitelist_paths=["src/app.py"],
        unmanaged_patterns=["docs/**", "*.md"],
    )

    assert report.verdict == "allow"
    assert report.fast_path_hits > 0


def test_reconciliation_budget_timeout_degrades(workspace_with_baseline):
    """Test that exceeding slow path hash quota triggers deterministic verdict='degraded'."""
    ws, _, snapshot = workspace_with_baseline

    # Modify whitelisted file to trigger slow path hashing
    (ws / "src" / "app.py").write_text("print('needs slow path')", encoding="utf-8")

    # Pass max_slow_path_hashes=0 to force degraded verdict
    report = reconcile_workspace_against_whitelist(
        workspace_root=str(ws),
        snapshot=snapshot,
        whitelist_paths=["src/app.py"],
        unmanaged_patterns=["docs/**", "*.md"],
        max_slow_path_hashes=0,
    )

    assert report.verdict == "degraded"
    assert report.degraded_reason is not None
    assert "Slow path hash quota exceeded" in report.degraded_reason
    assert report.violating_files == ()
    assert isinstance(report.elapsed_ms, float)
    assert report.elapsed_ms >= 0.0


def test_state_machine_transition_blocks_on_scope_violation(workspace_with_baseline):
    """Test state_machine transition_task throws ScopeViolationError on out-of-scope modifications."""
    ws, task_file, _ = workspace_with_baseline

    # Make out-of-scope edit
    (ws / "src" / "helper.py").write_text("# unexpected change", encoding="utf-8")

    with pytest.raises(ScopeViolationError) as exc_info:
        transition_task(
            filepath=str(task_file),
            task_id="1.1",
            new_status=STATUS_COMPLETED,
            workspace_root=str(ws),
        )

    assert "src/helper.py" in str(exc_info.value)

    # Now revert rogue change and only modify whitelisted file
    (ws / "src" / "helper.py").write_text("def help(): pass", encoding="utf-8")
    (ws / "src" / "app.py").write_text("print('valid change')", encoding="utf-8")

    updated = transition_task(
        filepath=str(task_file),
        task_id="1.1",
        new_status=STATUS_COMPLETED,
        workspace_root=str(ws),
    )
    assert updated.status == STATUS_COMPLETED


def test_quota_pass_through_and_override(workspace_with_baseline):
    """Verify SLOW_PATH_HASH_QUOTA_DEFAULT pass-through and explicit override behavior."""
    ws, task_file, snapshot = workspace_with_baseline
    assert SLOW_PATH_HASH_QUOTA_DEFAULT == 100

    # Modify whitelisted file
    (ws / "src" / "app.py").write_text("print('quota override test')", encoding="utf-8")

    # With quota=0, transition_task should fail-closed with ScopeViolationError due to degraded
    with pytest.raises(ScopeViolationError) as exc_info:
        transition_task(
            filepath=str(task_file),
            task_id="1.1",
            new_status=STATUS_COMPLETED,
            workspace_root=str(ws),
            max_slow_path_hashes=0,
        )
    assert "物理对账降级阻断" in str(exc_info.value) or "degraded" in str(exc_info.value)

    # With default quota (100) or explicit override (e.g. 50), it passes
    updated = transition_task(
        filepath=str(task_file),
        task_id="1.1",
        new_status=STATUS_COMPLETED,
        workspace_root=str(ws),
        max_slow_path_hashes=SLOW_PATH_HASH_QUOTA_DEFAULT,
    )
    assert updated.status == STATUS_COMPLETED


def test_reconciliation_mtime_spoofing_tampering_caught(workspace_with_baseline):
    """Test adversarial mtime spoofing (content tampered, mtime restored, size changed).

    Asserts fast path is bypassed due to size mismatch, and slow path sha256 catches the rogue change.
    """
    ws, _, snapshot = workspace_with_baseline

    rogue_file = ws / "src" / "helper.py"
    orig_stat = os.stat(rogue_file)
    orig_mtime_ns = getattr(orig_stat, "st_mtime_ns", int(orig_stat.st_mtime * 1e9))

    # Tamper with content (changing size from 17 bytes to larger)
    rogue_file.write_text("def help(): pass  # rogue injected payload", encoding="utf-8")

    # Spoof mtime back to original mtime
    os.utime(rogue_file, ns=(orig_mtime_ns, orig_mtime_ns))
    spoofed_stat = os.stat(rogue_file)
    spoofed_mtime_ns = getattr(spoofed_stat, "st_mtime_ns", int(spoofed_stat.st_mtime * 1e9))
    assert spoofed_mtime_ns == orig_mtime_ns
    assert spoofed_stat.st_size != orig_stat.st_size

    report = reconcile_workspace_against_whitelist(
        workspace_root=str(ws),
        snapshot=snapshot,
        whitelist_paths=["src/app.py"],
        unmanaged_patterns=["docs/**", "*.md"],
    )

    # Fast path misses because size differs; slow path catches hash change and rejects helper.py
    assert report.verdict == "deny"
    assert "src/helper.py" in report.violating_files
    assert isinstance(report.elapsed_ms, float)
    assert report.elapsed_ms >= 0.0


def test_reconciliation_windows_network_inode_zero_fallback(workspace_with_baseline):
    """Verify that when st_ino is 0 (Windows FAT/exFAT/network shares), fast path correctly falls back without false drift."""
    ws, _, snapshot = workspace_with_baseline

    # Create a synthetic snapshot where inode == 0
    zero_inode_fingerprints = {
        k: FileFingerprint(
            rel_path=fp.rel_path,
            size=fp.size,
            mtime_ns=fp.mtime_ns,
            digest=fp.digest,
            inode=0,
        )
        for k, fp in snapshot.fingerprints.items()
    }
    zero_inode_snapshot = BaselineSnapshot(
        schema_version=snapshot.schema_version,
        task_id=snapshot.task_id,
        session_id=snapshot.session_id,
        head_commit=snapshot.head_commit,
        fingerprints=zero_inode_fingerprints,
        created_at_utc=snapshot.created_at_utc,
        snapshot_digest=snapshot.snapshot_digest,
    )

    report = reconcile_workspace_against_whitelist(
        workspace_root=str(ws),
        snapshot=zero_inode_snapshot,
        whitelist_paths=["src/app.py"],
        unmanaged_patterns=["docs/**", "*.md"],
    )

    assert report.verdict == "allow"
    assert report.fast_path_hits > 0
    assert report.violating_files == ()
    assert isinstance(report.elapsed_ms, float)
    assert report.elapsed_ms >= 0.0


def test_reconcile_signature_param_names_are_pinned():
    """Verify that reconcile_workspace_against_whitelist parameter names are strictly pinned (F4/G-4)."""
    sig = inspect.signature(reconcile_workspace_against_whitelist)
    assert set(sig.parameters.keys()) == {
        "workspace_root",
        "snapshot",
        "whitelist_paths",
        "unmanaged_patterns",
        "max_slow_path_hashes",
    }, f"Signature mismatch: {set(sig.parameters.keys())}"


def test_reconciliation_budget_ms_raises_type_error(workspace_with_baseline):
    """Negative contract: budget_ms is completely eliminated, passing it raises TypeError."""
    ws, _, snapshot = workspace_with_baseline
    with pytest.raises(TypeError) as exc_info:
        reconcile_workspace_against_whitelist(
            workspace_root=str(ws),
            snapshot=snapshot,
            whitelist_paths=["src/app.py"],
            unmanaged_patterns=["docs/**", "*.md"],
            budget_ms=500.0,  # type: ignore
        )
    assert "unexpected keyword argument 'budget_ms'" in str(exc_info.value) or "budget_ms" in str(exc_info.value)


def test_budget_ms_has_zero_callers_including_kwargs_splat():
    """Assert across production code that budget_ms has zero callers across direct, kwargs, getattr channels."""
    server_dir = Path(__file__).resolve().parent.parent
    for py_file in server_dir.rglob("*.py"):
        if "tests" in py_file.parts or any(p.startswith(".") or p == "venv" for p in py_file.parts):
            continue
        code = py_file.read_text(encoding="utf-8")
        assert not re.search(r"\bbudget_ms\b", code), f"Found residual budget_ms in {py_file}"


def test_reconciliation_elapsed_ms_telemetry_only(workspace_with_baseline):
    """Verify elapsed_ms is purely telemetry and never affects verdict."""
    ws, _, snapshot = workspace_with_baseline

    report = reconcile_workspace_against_whitelist(
        workspace_root=str(ws),
        snapshot=snapshot,
        whitelist_paths=["src/app.py"],
        unmanaged_patterns=["docs/**", "*.md"],
    )
    assert report.verdict == "allow"
    assert isinstance(report.elapsed_ms, float)
    assert report.elapsed_ms >= 0.0


# ---------------------------------------------------------------------------
# Task 1.3: Path Guard, Canonicalization, and Whitelist Subset Tests
# ---------------------------------------------------------------------------

def test_canonicalize_path_normal_and_redundant(tmp_path):
    """Test collapsing ./ and ../ within base directory."""
    ws = tmp_path / "repo"
    ws.mkdir()
    (ws / "src" / "a").mkdir(parents=True)
    target = ws / "src" / "a" / "b.py"
    target.write_text("test", encoding="utf-8")

    p1 = canonicalize_path("src/a/./b.py", base_dir=str(ws))
    p2 = canonicalize_path("src/a/../a/b.py", base_dir=str(ws))
    assert p1 == "src/a/b.py"
    assert p2 == "src/a/b.py"
    assert comparison_key(p1, case_sensitive=True) == comparison_key(p2, case_sensitive=True)


def test_canonicalize_path_traversal_rejection(tmp_path):
    """Test that escaping paths raise PathTraversalError."""
    ws = tmp_path / "repo"
    ws.mkdir()

    with pytest.raises(PathTraversalError):
        canonicalize_path("../../etc/passwd", base_dir=str(ws))

    with pytest.raises(PathTraversalError):
        canonicalize_path("..\\..\\windows\\system32", base_dir=str(ws))


def test_canonicalize_path_nul_byte_rejection(tmp_path):
    """Test that NUL bytes raise PathTraversalError."""
    ws = tmp_path / "repo"
    ws.mkdir()

    with pytest.raises(PathTraversalError):
        canonicalize_path("src/app.py\x00.evil", base_dir=str(ws))

    with pytest.raises(PathTraversalError):
        canonicalize_path("", base_dir=str(ws))


def test_comparison_key_case_sensitivity():
    """Test platform-aware casefold."""
    p_upper = "Src/App.Py"
    p_lower = "src/app.py"

    assert comparison_key(p_upper, case_sensitive=True) != comparison_key(p_lower, case_sensitive=True)
    assert comparison_key(p_upper, case_sensitive=False) == comparison_key(p_lower, case_sensitive=False)


def test_check_whitelist_subset_basic(tmp_path):
    """Test checking touched paths against whitelist."""
    ws = tmp_path / "repo"
    ws.mkdir()

    whitelist = ["src/app.py", "plugins/**", "*.md"]
    touched_allowed = ["src/./app.py", "plugins/foo/bar.py", "README.md"]

    result = check_whitelist_subset(touched_allowed, whitelist, base_dir=str(ws))
    assert result.is_subset is True
    assert result.violating_paths == ()

    touched_disallowed = ["src/app.py", "scripts/deploy.sh"]
    result2 = check_whitelist_subset(touched_disallowed, whitelist, base_dir=str(ws))
    assert result2.is_subset is False
    assert "scripts/deploy.sh" in result2.violating_paths


def test_check_whitelist_subset_traversal_attack(tmp_path):
    """Test that traversal candidates are caught as violating paths in check_whitelist_subset."""
    ws = tmp_path / "repo"
    ws.mkdir()

    whitelist = ["src/**"]
    candidates = ["../../etc/shadow", "src/good.py"]

    result = check_whitelist_subset(candidates, whitelist, base_dir=str(ws))
    assert result.is_subset is False
    assert len(result.violating_paths) == 1
    assert "../../etc/shadow" in result.violating_paths


def test_windows_drive_and_case_heterogeneity(tmp_path):
    """Test case insensitivity and drive mixing on Windows vs Linux."""
    ws = tmp_path / "repo"
    ws.mkdir()
    (ws / "src").mkdir()
    (ws / "src" / "App.py").write_text("code", encoding="utf-8")

    # Lowercase in whitelist, mixed case in candidate
    whitelist = ["src/app.py"]
    candidate = "src/App.py"

    # When case_sensitive=False (Windows semantics), they must match
    res_win = check_whitelist_subset([candidate], whitelist, base_dir=str(ws), case_sensitive=False)
    assert res_win.is_subset is True

    # When case_sensitive=True (Linux semantics), they differ
    res_nix = check_whitelist_subset([candidate], whitelist, base_dir=str(ws), case_sensitive=True)
    assert res_nix.is_subset is False


def test_wildcard_glob_matching(tmp_path):
    """Test recursive glob (**) and single level (*) matching."""
    ws = tmp_path / "repo"
    ws.mkdir()

    whitelist = ["plugins/**", "scripts/*.py"]

    assert is_within_whitelist("plugins/a/b/c.py", whitelist) is True
    assert is_within_whitelist("plugins/server.py", whitelist) is True
    assert is_within_whitelist("scripts/test.py", whitelist) is True
    assert is_within_whitelist("scripts/sub/test.py", whitelist) is False
    assert is_within_whitelist("other/foo.py", whitelist) is False


def test_reconciliation_legacy_absolute_and_mixed_paths(workspace_with_baseline):
    """Legacy task files with in-workspace absolute/mixed/./backtick paths reconcile cleanly,
    while out-of-workspace absolute paths remain denied (verdict='deny')."""
    ws, _, snapshot = workspace_with_baseline

    # Modify src/app.py (whitelisted via legacy absolute path in task file)
    (ws / "src" / "app.py").write_text("print('legacy abs edit')", encoding="utf-8")

    abs_app_win = str(ws / "src" / "app.py")
    abs_app_posix = abs_app_win.replace("\\", "/")
    outside_abs = str((ws.parent / "outside_secret.py").resolve())

    # 1. Direct reconcile_workspace_against_whitelist with in-workspace absolute path -> allow
    rep_ok = reconcile_workspace_against_whitelist(
        workspace_root=str(ws),
        snapshot=snapshot,
        whitelist_paths=[abs_app_win, "./src\\app.py"],
        unmanaged_patterns=["docs/**", "*.md"],
    )
    assert rep_ok.verdict == "allow"

    # 2. Out-of-workspace absolute path in whitelist -> dropped, so helper.py edit is denied
    (ws / "src" / "helper.py").write_text("def rogue(): pass", encoding="utf-8")
    rep_deny = reconcile_workspace_against_whitelist(
        workspace_root=str(ws),
        snapshot=snapshot,
        whitelist_paths=[abs_app_posix, outside_abs, "."],
        unmanaged_patterns=["docs/**", "*.md"],
    )
    assert rep_deny.verdict == "deny"
    assert "src/helper.py" in rep_deny.violating_files

    # Revert helper.py and verify transition_task(..., STATUS_COMPLETED) with legacy task markdown
    (ws / "src" / "helper.py").write_text("def help(): pass", encoding="utf-8")
    legacy_task_file = ws / "docs" / "dev_tasks" / "2026-12-01_legacy_task.md"
    legacy_task_file.write_text(
        f"""# Legacy Task
### 任务 1.1 🔨 执行中 — Legacy Abs Path Task
#### 【涉及文件】
```
- `[MODIFY] {abs_app_win}`
- `[MODIFY] {outside_abs}`
```
""",
        encoding="utf-8",
    )
    updated = transition_task(
        filepath=str(legacy_task_file),
        task_id="1.1",
        new_status=STATUS_COMPLETED,
        workspace_root=str(ws),
    )
    assert updated.status == STATUS_COMPLETED


def test_capture_baseline_prunes_agents_plugins_by_default(tmp_path):
    """capture_baseline default-prunes .agents/plugins/** so plugin files never enter fingerprints."""
    ws = tmp_path / "repo"
    ws.mkdir()
    (ws / "src").mkdir()
    (ws / "src" / "app.py").write_text("print('app')", encoding="utf-8")
    plugin_dir = ws / ".agents" / "plugins" / "dev_plugin"
    plugin_dir.mkdir(parents=True)
    (plugin_dir / "plugin_code.py").write_text("print('plugin')", encoding="utf-8")

    snapshot = capture_baseline(str(ws), task_id="38.2", session_id="sess_prune")
    assert "src/app.py" in snapshot.fingerprints
    assert not any(".agents/plugins" in k for k in snapshot.fingerprints)
    assert not any("plugin_code.py" in k for k in snapshot.fingerprints)


def test_reconciliation_escape_files_and_state_machine_diagnostics(tmp_path):
    """ReconciliationReport.escape_files and ScopeViolationError distinguish escapes vs in-repo violations."""
    ws = tmp_path / "repo"
    outside = tmp_path / "outside_other"
    ws.mkdir()
    outside.mkdir()
    (ws / ".agents" / ".quorch" / "baselines").mkdir(parents=True)
    (ws / "docs" / "dev_tasks").mkdir(parents=True)
    (ws / "src").mkdir()
    (ws / "src" / "app.py").write_text("print('ok')", encoding="utf-8")
    (ws / "src" / "helper.py").write_text("print('orig')", encoding="utf-8")
    (outside / "secret.py").write_text("secret", encoding="utf-8")

    snapshot = capture_baseline(str(ws), task_id="38.2", session_id="sess_diag")

    # Inject a non-plugin legacy escape key + modify in-repo non-whitelisted helper.py
    rogue_fps = dict(snapshot.fingerprints)
    rogue_fps["../outside_other/secret.py"] = FileFingerprint(
        rel_path="../outside_other/secret.py",
        size=6,
        mtime_ns=1,
        digest="sha256:0000",
        inode=0,
    )
    rogue_snapshot = BaselineSnapshot(
        schema_version=snapshot.schema_version,
        task_id=snapshot.task_id,
        session_id=snapshot.session_id,
        head_commit=snapshot.head_commit,
        fingerprints=rogue_fps,
        created_at_utc=snapshot.created_at_utc,
        snapshot_digest=snapshot.snapshot_digest,
    )
    save_baseline_snapshot(str(ws), rogue_snapshot)

    (ws / "src" / "helper.py").write_text("print('rogue edit')", encoding="utf-8")

    report = reconcile_workspace_against_whitelist(
        workspace_root=str(ws),
        snapshot=rogue_snapshot,
        whitelist_paths=["src/app.py"],
        unmanaged_patterns=["docs/**", "*.md"],
    )
    assert report.verdict == "deny"
    assert "../outside_other/secret.py" in report.violating_files
    assert "src/helper.py" in report.violating_files
    assert report.escape_files == ("../outside_other/secret.py",)

    task_file = ws / "docs" / "dev_tasks" / "2026-12-02_diag.md"
    task_file.write_text(
        """# Task
### 任务 38.2 🔨 执行中 — Diag Test
#### 【涉及文件】
```
[MODIFY] src/app.py
```
""",
        encoding="utf-8",
    )
    with pytest.raises(ScopeViolationError) as exc_info:
        transition_task(
            filepath=str(task_file),
            task_id="38.2",
            new_status=STATUS_COMPLETED,
            workspace_root=str(ws),
        )
    msg = str(exc_info.value)
    assert "受管目录软链逃逸" in msg
    assert "仓库内越界改动" in msg
    assert "../outside_other/secret.py" in msg
    assert "src/helper.py" in msg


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


def test_symlinked_plugin_mount_pruned_at_baseline_and_reconcile(tmp_path: Path):
    """External plugin mount under .agents/plugins is pruned at baseline & exempt across 150+ file edits."""
    target_repo = tmp_path / "target_repo"
    plugin_repo = tmp_path / "plugin_repo"

    (target_repo / "src").mkdir(parents=True)
    (target_repo / "docs" / "dev_tasks").mkdir(parents=True)
    (target_repo / "src" / "app.py").write_text("print('v1')", encoding="utf-8")

    task_file = target_repo / "docs" / "dev_tasks" / "2026-12-02_t.md"
    task_file.write_text(
        """# Task
### 任务 T2.1 🔨 执行中 — Symlinked Plugin Isolation
#### 【涉及文件】
```
[MODIFY] src/app.py
```
""",
        encoding="utf-8",
    )

    (plugin_repo / "server").mkdir(parents=True)
    for i in range(5):
        (plugin_repo / "server" / f"m_{i}.py").write_text(f"# initial {i}", encoding="utf-8")

    _create_dir_mount(target_repo / ".agents" / "plugins" / "quench-dev-tasks", plugin_repo)

    snapshot = capture_baseline(str(target_repo), task_id="T2.1", session_id="s1")
    assert "src/app.py" in snapshot.fingerprints
    assert not any("plugin_repo" in k for k in snapshot.fingerprints)
    assert not any(k.startswith("..") for k in snapshot.fingerprints)
    assert not any(".agents/plugins" in k for k in snapshot.fingerprints)

    # Modify, delete, and add 150+ files in external plugin_repo (exceeds max_slow_path_hashes=100)
    (plugin_repo / "server" / "m_0.py").write_text("# modified", encoding="utf-8")
    (plugin_repo / "server" / "m_1.py").unlink()
    for i in range(160):
        (plugin_repo / "server" / f"extra_{i}.py").write_text(f"# extra {i}", encoding="utf-8")

    # Modify whitelisted target_repo file
    (target_repo / "src" / "app.py").write_text("print('v2')", encoding="utf-8")

    report = reconcile_workspace_against_whitelist(
        workspace_root=str(target_repo),
        snapshot=snapshot,
        whitelist_paths=["src/app.py"],
        unmanaged_patterns=[".agents/**", "docs/**", "*.md"],
        max_slow_path_hashes=100,
    )
    assert report.verdict == "allow"
    assert report.degraded_reason is None
    assert report.violating_files == ()

    updated = transition_task(
        filepath=str(task_file),
        task_id="T2.1",
        new_status=STATUS_COMPLETED,
        workspace_root=str(target_repo),
    )
    assert updated.status == STATUS_COMPLETED


def test_legacy_snapshot_external_plugin_drift_compatibility(tmp_path: Path):
    """Legacy snapshots with ../plugin_repo/... drift keys pass cleanly, while non-plugin ../other/... denies."""
    target_repo = tmp_path / "target_repo"
    plugin_repo = tmp_path / "plugin_repo"
    other_outside = tmp_path / "other_outside"

    (target_repo / "src").mkdir(parents=True)
    (target_repo / "src" / "app.py").write_text("print('app')", encoding="utf-8")
    (plugin_repo / "server").mkdir(parents=True)
    (plugin_repo / "server" / "manifest.py").write_text("# old", encoding="utf-8")
    (plugin_repo / "server" / "deleted_old.py").write_text("# to delete", encoding="utf-8")
    other_outside.mkdir(parents=True)
    (other_outside / "secret.py").write_text("# secret", encoding="utf-8")

    _create_dir_mount(target_repo / ".agents" / "plugins" / "quench-dev-tasks", plugin_repo)

    base_snap = capture_baseline(str(target_repo), task_id="T2.1", session_id="s_legacy")
    legacy_fps = dict(base_snap.fingerprints)
    legacy_fps["../plugin_repo/server/manifest.py"] = FileFingerprint(
        rel_path="../plugin_repo/server/manifest.py",
        size=5,
        mtime_ns=1,
        digest="sha256:1111",
        inode=0,
    )
    legacy_fps["../plugin_repo/server/deleted_old.py"] = FileFingerprint(
        rel_path="../plugin_repo/server/deleted_old.py",
        size=11,
        mtime_ns=1,
        digest="sha256:2222",
        inode=0,
    )
    legacy_snapshot = BaselineSnapshot(
        schema_version=base_snap.schema_version,
        task_id=base_snap.task_id,
        session_id=base_snap.session_id,
        head_commit=base_snap.head_commit,
        fingerprints=legacy_fps,
        created_at_utc=base_snap.created_at_utc,
        snapshot_digest=base_snap.snapshot_digest,
    )

    # Drift and delete inside external plugin_repo
    (plugin_repo / "server" / "manifest.py").write_text("# updated plugin", encoding="utf-8")
    (plugin_repo / "server" / "deleted_old.py").unlink()

    report = reconcile_workspace_against_whitelist(
        workspace_root=str(target_repo),
        snapshot=legacy_snapshot,
        whitelist_paths=["src/app.py"],
        unmanaged_patterns=["docs/**", "*.md"],
    )
    assert report.verdict == "allow"
    assert report.violating_files == ()

    # Non-plugin ../other_outside/... key in snapshot must still fail-closed with deny
    bad_fps = dict(legacy_fps)
    bad_fps["../other_outside/secret.py"] = FileFingerprint(
        rel_path="../other_outside/secret.py",
        size=8,
        mtime_ns=1,
        digest="sha256:3333",
        inode=0,
    )
    bad_snapshot = BaselineSnapshot(
        schema_version=base_snap.schema_version,
        task_id=base_snap.task_id,
        session_id=base_snap.session_id,
        head_commit=base_snap.head_commit,
        fingerprints=bad_fps,
        created_at_utc=base_snap.created_at_utc,
        snapshot_digest=base_snap.snapshot_digest,
    )
    report_bad = reconcile_workspace_against_whitelist(
        workspace_root=str(target_repo),
        snapshot=bad_snapshot,
        whitelist_paths=["src/app.py"],
        unmanaged_patterns=["docs/**", "*.md"],
    )
    assert report_bad.verdict == "deny"
    assert "../other_outside/secret.py" in report_bad.violating_files
    assert "../other_outside/secret.py" in report_bad.escape_files


def test_managed_dir_symlink_escape_still_denied(tmp_path: Path):
    """Symlink/junction escape inside managed src/ is strictly denied even for .md targets."""
    target_repo = tmp_path / "target_repo"
    outside_dir = tmp_path / "outside_dir"
    outside_new = tmp_path / "outside_new"

    (target_repo / "src").mkdir(parents=True)
    (target_repo / "docs" / "dev_tasks").mkdir(parents=True)
    (target_repo / "src" / "app.py").write_text("print('ok')", encoding="utf-8")
    outside_dir.mkdir(parents=True)
    (outside_dir / "payload.py").write_text("x = 1", encoding="utf-8")
    (outside_dir / "note.md").write_text("# external md", encoding="utf-8")

    task_file = target_repo / "docs" / "dev_tasks" / "2026-12-02_escape.md"
    task_file.write_text(
        """# Task
### 任务 38.3 🔨 执行中 — Escape Guard
#### 【涉及文件】
```
[MODIFY] src/app.py
```
""",
        encoding="utf-8",
    )

    # Case 1: Pre-existing mount inside src/ before baseline capture, modified afterwards
    _create_dir_mount(target_repo / "src" / "evil_link", outside_dir)
    snapshot = capture_baseline(str(target_repo), task_id="38.3", session_id="s_esc")
    (outside_dir / "payload.py").write_text("x = 2 # tampered", encoding="utf-8")
    (outside_dir / "note.md").write_text("# tampered md", encoding="utf-8")

    rep1 = reconcile_workspace_against_whitelist(
        workspace_root=str(target_repo),
        snapshot=snapshot,
        whitelist_paths=["src/app.py"],
        unmanaged_patterns=["docs/**", "*.md"],
    )
    assert rep1.verdict == "deny"
    assert len(rep1.escape_files) > 0
    assert any("outside_dir" in p for p in rep1.escape_files)

    with pytest.raises(ScopeViolationError) as exc_info:
        transition_task(
            filepath=str(task_file),
            task_id="38.3",
            new_status=STATUS_COMPLETED,
            workspace_root=str(target_repo),
        )
    assert "受管目录软链逃逸" in str(exc_info.value)

    # Case 2: Newly added mount inside src/ after baseline capture
    outside_new.mkdir(parents=True)
    (outside_new / "rogue.py").write_text("print('rogue')", encoding="utf-8")
    (outside_new / "note.md").write_text("# rogue md", encoding="utf-8")
    _create_dir_mount(target_repo / "src" / "new_evil_link", outside_new)

    rep2 = reconcile_workspace_against_whitelist(
        workspace_root=str(target_repo),
        snapshot=snapshot,
        whitelist_paths=["src/app.py"],
        unmanaged_patterns=["docs/**", "*.md"],
    )
    assert rep2.verdict == "deny"
    assert any("outside_new/rogue.py" in p for p in rep2.escape_files)
    assert any("outside_new/note.md" in p for p in rep2.escape_files)


def test_self_hosted_plugin_repo_scope_not_relaxed(tmp_path: Path):
    """Self-hosted repo with .agents/plugins.json pointing to in-repo 'plugins' keeps strict scope."""
    plugin_repo = tmp_path / "plugin_repo"
    srv_dir = plugin_repo / "plugins" / "quench-dev-tasks" / "server"
    srv_dir.mkdir(parents=True)
    (plugin_repo / ".agents").mkdir(parents=True)
    (plugin_repo / ".agents" / "plugins.json").write_text(
        json.dumps({"entries": [{"path": "plugins"}]}),
        encoding="utf-8",
    )
    (srv_dir / "manifest.py").write_text("# orig manifest", encoding="utf-8")
    (srv_dir / "other.py").write_text("# orig other", encoding="utf-8")

    snapshot = capture_baseline(str(plugin_repo), task_id="38.3", session_id="s_self")
    (srv_dir / "manifest.py").write_text("# unauthorized edit", encoding="utf-8")

    report = reconcile_workspace_against_whitelist(
        workspace_root=str(plugin_repo),
        snapshot=snapshot,
        whitelist_paths=["plugins/quench-dev-tasks/server/other.py"],
        unmanaged_patterns=[".agents/**", "docs/**", "*.md"],
    )
    assert report.verdict == "deny"
    assert "plugins/quench-dev-tasks/server/manifest.py" in report.violating_files

