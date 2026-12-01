# 2026-12-01_v1_37_overwrite_hash_and_path_canonicalization Development Tasks / 开发任务单

> **Execution Guidelines for AI Models / 执行模型须知**
> - Strictly follow each task's [Step-by-Step Instructions / 分步改造指引] in sequential order
> - Do not modify files outside the declared task scope / 不得修改任务未涉及的文件
> - Preserve all existing comments and docstrings unless explicitly instructed / 保留所有现有注释和文档字符串
> - **Mandatory Unit Test Assertions / 改逻辑必加单测断言**：Append assertions in the test directory to prevent regressions
> - Upon starting a task, update its status to `🔨 执行中`; upon completion, update to `✔️ 已完成`

- **Created Date / 创建日期**：2026-12-01

---

## Task List & Status / 任务清单与状态

### 任务 37.1 ✔️ 已完成 — Controlled Overwrite Manifest Hash Sync

#### 【涉及文件】
```
[MODIFY] plugins/quench-dev-tasks/server/manifest.py
[MODIFY] plugins/quench-dev-tasks/server/task_writer.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_task_file_write_guarded.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_manifest_lease.py
```

#### 【缺陷根因与修改目标】
```
Fix stale manifest md_sha256 after controlled overwrite/upsert/append in task_writer.py: write_task_file_guarded only called register_proposal when `tid not in existing_blocks`, leaving stale hashes for rewritten EDITABLE_STATES tasks (and untouched same-file siblings) so subsequent dev_tasks_checkout fails with FencedTokenError hash mismatch after reclaim->revoke->overwrite recovery.
```

#### 【目标签名与类型契约】
```
- manifest.sync_proposal_hashes(workspace_root: str, *, md_path: str, task_ids: Sequence[str], expected_prev_hash: Optional[str] = None, sibling_task_ids: Sequence[str] = ()) -> str
- task_writer.write_task_file_guarded(...) preserves existing return dict contract and Markdown -> Manifest lock ordering
```

#### 【分步改造指引】
1. In manifest.py, add `sync_proposal_hashes(workspace_root: str, *, md_path: str, task_ids: Sequence[str], expected_prev_hash: Optional[str] = None, sibling_task_ids: Sequence[str] = ()) -> str` (using single mutate_manifest_under_lock) that updates md_sha256 for `task_ids` (creating/updating TaskRecord while preserving generation/holder_token/released) and updates `sibling_task_ids` ONLY when `existing.md_sha256 == expected_prev_hash` (with expected_prev_hash non-empty).
2. In task_writer.py::write_task_file_guarded, track `editable_or_new_ids` (tasks created or rewritten in EDITABLE_STATES; excluding untouched non-editable tasks in overwrite mode) and compute `orig_md_hash = compute_normalized_md_hash(orig_text)` before writing when `file_exists` is True.
3. After atomic os.replace succeeds (while still holding the Markdown filelock), call `sync_proposal_hashes` with `task_ids=editable_or_new_ids`, `expected_prev_hash=orig_md_hash`, and `sibling_task_ids=[b.task_id for b in doc.blocks if b.task_id not in editable_or_new_ids and b.task_id not in removed_ids]`.
4. Add unit tests in test_task_file_write_guarded.py and test_manifest_lease.py covering: (a) reclaim -> revoke -> propose(overwrite/upsert) -> confirm -> checkout succeeds without FencedTokenError; (b) out-of-band manual edit still raises FencedTokenError on checkout; (c) multi-task file where appending/overwriting 1.2 syncs untampered 1.1 hash while prior out-of-band tamper on 1.1 is NOT laundered.

#### 【防御与边缘校验】
- Only tasks newly created or rewritten in EDITABLE_STATES (pending/rework) may refresh their own manifest hash unconditionally; non-editable blocks must never be rewritten in overwrite/upsert.
- When syncing untouched sibling task records in the same Markdown file, ONLY update a sibling record's md_sha256 if its stored md_sha256 already equaled the pre-write document hash (compute_normalized_md_hash(orig_text)), so any prior out-of-band tampering is never laundered.
- Preserve existing generation, holder_token, and released fields on synced TaskRecord entries, and strictly uphold Markdown -> Manifest lock ordering inside write_task_file_guarded.

#### 【DoD 验证命令】
```bash
pytest plugins/quench-dev-tasks/server/tests/test_task_file_write_guarded.py plugins/quench-dev-tasks/server/tests/test_manifest_lease.py -q
```

---

### 任务 37.2 ✔️ 已完成 — Write-Time Affected Files Path Canonicalization

#### 【涉及文件】
```
[MODIFY] plugins/quench-dev-tasks/server/schema_validator.py
[MODIFY] plugins/quench-dev-tasks/server/task_writer.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_schema_validator.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_task_file_write_guarded.py
```

#### 【缺陷根因与修改目标】
```
Canonicalize in-workspace absolute paths and mixed separators declared in [Affected Files] into workspace-relative POSIX paths at write time (dev_tasks_propose / write_task_file_guarded), and fail-fast on out-of-workspace paths rather than deferring failure until dev_tasks_complete.
```

#### 【目标签名与类型契约】
```
- schema_validator.canonicalize_affected_file_entry(entry: str, workspace_root: str) -> str
- schema_validator.validate_task_schema(task: Dict[str, Any], *, workspace_root: Optional[str] = None) -> ValidationResult
```

#### 【分步改造指引】
1. In schema_validator.py, implement `canonicalize_affected_file_entry(entry: str, workspace_root: str) -> str` using `path_guard.canonicalize_path(..., base_dir=workspace_root)`: strip optional markdown list bullets/backticks, preserve `[MODIFY|NEW|DELETE|RENAME]` prefix and trailing parenthetical notes, canonicalize each path (including both sides of `->` / `➔` for RENAME), and reject `.` or PathTraversalError with an actionable error message.
2. Add optional `workspace_root: Optional[str] = None` parameter to `validate_task_schema(task: Dict[str, Any], *, workspace_root: Optional[str] = None) -> ValidationResult` so when `workspace_root` is provided, valid `affected_files` items are canonicalized in-place (on a normalized list) and invalid/out-of-workspace entries append clear errors to `ValidationResult.errors`.
3. In task_writer.py::write_task_file_guarded, pass `workspace_root=workspace_root` to `validate_task_schema` for all newly added and editable tasks (making a shallow copy `t = dict(t)` so caller dicts aren't mutated unexpectedly if validation fails, and ensuring non-editable verbatim checks in overwrite mode run against uncanonicalized payload before/without altering existing legacy blocks).
4. Add unit tests in test_schema_validator.py and test_task_file_write_guarded.py verifying: Windows/POSIX in-workspace absolute paths normalize to relative POSIX paths in written Markdown; [RENAME] old -> new and globs inside workspace normalize cleanly; out-of-workspace paths, '../escape', and '.' raise ValueError/fail validation at propose time; overwrite of a file containing an untouched legacy non-editable task with an absolute path succeeds.

#### 【防御与边缘校验】
- Preserve backward compatibility for single-argument validate_task_schema(task) callers when workspace_root is None.
- Reject out-of-workspace absolute paths, parent traversal (../), drive-relative paths, NTFS ADS, symlinks escaping workspace_root, and workspace root '.' itself with actionable ValueError / validation error at dev_tasks_propose time.
- Preserve [MODIFY]/[NEW]/[DELETE]/[RENAME] prefixes, arrow syntax ('old -> new' or '➔'), glob patterns (e.g. 'src/*.py'), and trailing parenthetical notes while canonicalizing the path segments into clean workspace-relative POSIX paths.
- Do NOT mutate non-editable task dicts before overwrite verbatim equality check (rendered_norm != old_raw_norm), so existing legacy non-editable blocks with absolute paths do not trigger false NonEditableTaskMutatedError.

#### 【DoD 验证命令】
```bash
pytest plugins/quench-dev-tasks/server/tests/test_schema_validator.py plugins/quench-dev-tasks/server/tests/test_task_file_write_guarded.py -q
```

---

### 任务 37.3 ✔️ 已完成 — Reconcile-Time Whitelist Path Canonicalization

#### 【涉及文件】
```
[MODIFY] plugins/quench-dev-tasks/server/path_guard.py
[MODIFY] plugins/quench-dev-tasks/server/state_machine.py
[MODIFY] plugins/quench-dev-tasks/server/manifest.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_external_runner_scope_reconciliation.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_path_guard.py
```

#### 【缺陷根因与修改目标】
```
Normalize whitelist entries against workspace_root at reconciliation/read time (reconcile_workspace_against_whitelist and _verify_scope_reconciliation) so legacy task files containing in-workspace absolute paths or mixed separators never fail dev_tasks_complete with false-positive ScopeViolationError.
```

#### 【目标签名与类型契约】
```
- path_guard.canonicalize_whitelist_entries(whitelist: Sequence[str], *, base_dir: str | os.PathLike[str], follow_symlinks: bool = True) -> list[str]
- manifest.reconcile_workspace_against_whitelist(...) normalizes whitelist_paths against real_ws before comparison
```

#### 【分步改造指引】
1. In path_guard.py, add `canonicalize_whitelist_entries(whitelist: Sequence[str], *, base_dir: str | os.PathLike[str], follow_symlinks: bool = True) -> list[str]` that normalizes each whitelist entry (stripping leading './' and resolving in-workspace absolute paths via `canonicalize_path`), skips entries equal to '.' or raising `PathTraversalError`, and deduplicates preserving order. Update `check_whitelist_subset` to also canonicalize `whitelist` via `canonicalize_whitelist_entries` when `base_dir` is provided.
2. In state_machine.py::extract_task_whitelist, also strip leading markdown list markers (`- `, `* `) and backticks/quotes around paths (matching other extractors), and in `_verify_scope_reconciliation`, normalize `whitelist` with `canonicalize_whitelist_entries(whitelist, base_dir=ws)` (and handle `extract_task_whitelist` cleanly).
3. In manifest.py::reconcile_workspace_against_whitelist, canonicalize `whitelist_paths` via `canonicalize_whitelist_entries(whitelist_paths, base_dir=real_ws)` before calling `is_within_whitelist(f_rel, normalized_whitelist, case_sensitive=cs)`.
4. Add unit tests in test_path_guard.py and test_external_runner_scope_reconciliation.py verifying: in-workspace absolute Windows/POSIX paths (and mixed separators / `./` / backticks) in legacy task whitelists match Git-relative modified files in `reconcile_workspace_against_whitelist` and `transition_task(..., STATUS_COMPLETED)`, while out-of-workspace absolute paths in whitelist remain denied (`verdict="deny"`).

#### 【防御与边缘校验】
- Any out-of-workspace absolute path or PathTraversalError in legacy whitelist entries must be dropped/ignored (never matched or allowed) during canonicalize_whitelist_entries so assert_dir_contained / symlink escape defenses remain fail-closed.
- Never treat workspace root '.' returned by canonicalize_path as a valid wildcard authorizing workspace files.
- Keep extract_task_whitelist(content, task_id) single-argument signature compatible, and normalize leading bullets ('- ', '* ') and backticks consistently.

#### 【DoD 验证命令】
```bash
pytest plugins/quench-dev-tasks/server/tests/test_path_guard.py plugins/quench-dev-tasks/server/tests/test_external_runner_scope_reconciliation.py plugins/quench-dev-tasks/server/tests/test_state_machine.py -q
```

---

### 任务 37.4 ✔️ 已完成 — Hook Glob & Audit Gate Path Alignment

#### 【涉及文件】
```
[MODIFY] plugins/quench-dev-tasks/server/hooks/file_scope_guard.py
[MODIFY] plugins/quench-dev-tasks/server/server.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_v1_36_batch2_scope_and_config.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_audit_gate.py
```

#### 【缺陷根因与修改目标】
```
Align Tier-1 file_scope_guard.py glob matching and server.py audit-gate scoped file extraction with workspace-relative canonicalization so legacy absolute paths or absolute globs inside workspace_root behave consistently across Hook, Audit Gate, and Complete Reconciliation.
```

#### 【目标签名与类型契约】
```
- file_scope_guard.matches_pattern(target_file: str, pattern: str, workspace_root: str) -> bool
- server._extract_task_scoped_files(task: Any, workspace_root: Optional[str] = None) -> list[str]
- server._extract_batch_scoped_files(filepath: str, tasks: Sequence[Any], workspace_root: Optional[str] = None) -> list[str]
```

#### 【分步改造指引】
1. In hooks/file_scope_guard.py::matches_pattern, when `pattern` is an absolute path inside `workspace_root` (checked via realpath/normcase containment), strip `workspace_root` prefix into a workspace-relative POSIX pattern before matching (leaving external `**/...` patterns untouched and rejecting out-of-workspace absolute patterns).
2. In server.py, update `_extract_task_scoped_files(task, workspace_root: Optional[str] = None)` and `_extract_batch_scoped_files(filepath, tasks, workspace_root: Optional[str] = None)` (and pass `workspace_root` from `_check_audit_gate` / `_inject_harness_next_action` call sites) to canonicalize in-workspace absolute paths using `canonicalize_whitelist_entries` so `_managed_path_matches` accurately classifies managed files even on legacy tasks.
3. Add unit tests in test_v1_36_batch2_scope_and_config.py and test_audit_gate.py covering in-workspace absolute glob patterns in `file_scope_guard.matches_pattern` (plus out-of-workspace rejection) and legacy absolute `[MODIFY]` paths triggering `_check_audit_gate` managed classification properly.

#### 【防御与边缘校验】
- Preserve 100% of v1.34 external brain artifact matching (**/brain/**/*.md) when target is outside workspace_root; only relativize pattern against workspace_root when pattern itself is an in-workspace absolute path.
- Out-of-workspace absolute patterns must never match workspace files in file_scope_guard.matches_pattern or server._check_audit_gate.
- Keep _extract_task_scoped_files backward-compatible when workspace_root is None.

#### 【DoD 验证命令】
```bash
pytest plugins/quench-dev-tasks/server/tests/test_v1_36_batch2_scope_and_config.py plugins/quench-dev-tasks/server/tests/test_audit_gate.py -q
```

---

