# 2026-12-02_v1_38_symlinked_plugin_mount_scope_isolation Development Tasks / 开发任务单

> **Execution Guidelines for AI Models / 执行模型须知**
> - Strictly follow each task's [Step-by-Step Instructions / 分步改造指引] in sequential order
> - Do not modify files outside the declared task scope / 不得修改任务未涉及的文件
> - Preserve all existing comments and docstrings unless explicitly instructed / 保留所有现有注释和文档字符串
> - **Mandatory Unit Test Assertions / 改逻辑必加单测断言**：Append assertions in the test directory to prevent regressions
> - Upon starting a task, update its status to `🔨 执行中`; upon completion, update to `✔️ 已完成`

- **Created Date / 创建日期**：2026-12-02

---

## Task List & Status / 任务清单与状态

### 任务 38.1 ✔️ 已完成 — 逻辑相对路径辅助原语与外部插件挂载根发现

#### 【涉及文件】
```
[MODIFY] plugins/quench-dev-tasks/server/path_guard.py
[MODIFY] plugins/quench-dev-tasks/server/manifest.py
```

#### 【缺陷根因与修改目标】
```
根因：`manifest.py` 中的 `_safe_relpath` 对所有路径调用 `os.path.realpath`，且 `os.walk(real_ws)` 仅按 `EXCLUDED_WORKSPACE_DIRS` 过滤并会穿透 Windows NTFS 目录联接（Junction），导致位于 `.agents/plugins/...` 下的外部开发态插件挂载被解析为工作区外 `../...` 路径并被全量遍历。
目标：在 `path_guard.py` 与 `manifest.py` 中引入不穿透软链的逻辑相对路径原语、跨平台外部挂载判定、外部插件挂载根发现函数以及基于逻辑路径的目录剪枝辅助器，实现 `os.walk` 阶段对 `.agents/plugins` 及 `unmanaged` 目录的零递归剪枝，并保持受管目录下软链/联接遍历的环路安全。
```

#### 【目标签名与类型契约】
```
def is_within_real_dir(candidate_real: str | os.PathLike[str], base_real: str | os.PathLike[str]) -> bool: ...
def logical_relpath(target_path: str | os.PathLike[str], base_dir: str | os.PathLike[str]) -> str: ...
def is_external_mount(dir_path: str | os.PathLike[str], base_dir: str | os.PathLike[str]) -> bool: ...
DEFAULT_UNMANAGED_PRUNE_PATTERNS: Final[tuple[str, ...]] = (".agents/**", ".agents/.quorch/**", ".agents/.quorch/baselines/**", ".agents/plugins/**")
def _discover_unmanaged_plugin_mount_roots(workspace_root: str) -> frozenset[str]: ...
def _walk_workspace_files(real_ws: str, prune_patterns: Sequence[str], *, case_sensitive: bool) -> Iterator[tuple[str, str, str]]: ...
```

#### 【分步改造指引】
1. 在 `plugins/quench-dev-tasks/server/path_guard.py` 新增 `is_within_real_dir(candidate_real, base_real)`、`logical_relpath(target_path, base_dir)` 与 `is_external_mount(dir_path, base_dir)` 辅助函数（仅使用 `os.path.abspath` 计算逻辑路径，结合 `is_reparse_point_or_symlink`、`os.path.isjunction` 与 `is_within_real_dir` 覆盖 Windows NTFS Junction 与 POSIX Symlink）。
2. 在 `plugins/quench-dev-tasks/server/manifest.py` 导入上述原语，新增 `DEFAULT_UNMANAGED_PRUNE_PATTERNS` 常量与 `_discover_unmanaged_plugin_mount_roots(workspace_root)` 函数：枚举 `.agents/plugins`（含 `.agents/plugins` 本身或 `.agents/plugins/*`）及 `.agents/plugins.json` 中 `enabled` 不为 `False` 的条目，仅保留 `realpath` 严格位于 `real_ws` 外部的真实目录集合。
3. 在 `manifest.py` 抽取共享遍历器 `_walk_workspace_files(real_ws, prune_patterns, *, case_sensitive)`，在 `dirs[:]` 阶段按逻辑路径剪枝 `EXCLUDED_WORKSPACE_DIRS`、`.tmp_*`、`.agents/.quorch/baselines`、`.agents/plugins` 及匹配 `prune_patterns` 的目录；对未剪枝的受管子目录若为软链则使用 `visited_real_dirs` 防环递归，并确保 `manifest.py` 严格维持 DAG 无环导入约束。

#### 【防御与边缘校验】
- `logical_relpath` 严禁对 `target_path` 调用 `os.path.realpath`，仅使用 `os.path.normpath(os.path.abspath(...))` 保留 `.agents/plugins/...` 逻辑前缀，并捕获 Windows 跨盘符 `ValueError`。
- `is_external_mount` 必须同时覆盖 POSIX Symlink（`is_reparse_point_or_symlink`）与 Windows NTFS Junction（`FILE_ATTRIBUTE_REPARSE_POINT` / `os.path.isjunction`），且仅当真实路径逃逸 `base_dir` 或属于重解析点时正确识别，避免把普通目录误判为外部挂载。
- `_discover_unmanaged_plugin_mount_roots` 仅接纳真实目录位于 `workspace_root` 外部的 `.agents/plugins/*` 与 `.agents/plugins.json` 条目；对于 `quorch` 自托管场景（如 `.agents/plugins.json` 中 `{"path": "plugins"}` 解析仍在工作区内），严禁加入豁免集合。
- 在 `os.walk` 目录剪枝中，使用两级探针 `f"{logical_dir_rel}/__probe__/file"` 配合精确目录名比对，确保 `.agents/**`、`.agents/plugins/**`、`.agents/.quorch/baselines/**` 精确剪枝，同时避免 `*.md` 或单层 `docs/*` 误剪深层目录。
- 若某目录逻辑路径不在 `unmanaged` 范围内且为非豁免 POSIX symlink（`os.path.islink`），`_walk_workspace_files` 必须借助 `visited_real_dirs` 集合防环遍历，使受管目录内的 POSIX 软链与 Windows Junction 均受同等作用域审计。

#### 【DoD 验证命令】
```bash
.venv\Scripts\python.exe -m pytest plugins/quench-dev-tasks/server/tests/test_path_guard.py plugins/quench-dev-tasks/server/tests/test_external_runner_scope_reconciliation.py plugins/quench-dev-tasks/server/tests/test_import_topology_acyclic.py -q
```

---

### 任务 38.2 ✔️ 已完成 — 对账阶段逻辑/物理双视图判定与存量逃逸快照兼容

#### 【涉及文件】
```
[MODIFY] plugins/quench-dev-tasks/server/manifest.py
[MODIFY] plugins/quench-dev-tasks/server/state_machine.py
[MODIFY] plugins/quench-dev-tasks/server/server.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_external_runner_scope_reconciliation.py
```

#### 【缺陷根因与修改目标】
```
根因：`capture_baseline` 未接收或默认应用 `.agents/**` 剪枝策略导致插件仓库文件被写入基线快照；`reconcile_workspace_against_whitelist` 对旧快照中的 `../...` 逃逸键与新建文件仅依赖穿透后的 `_safe_relpath` 匹配 `effective_unmanaged`，既无法豁免 `.agents/plugins/**` 外部改动、耗尽 `max_slow_path_hashes`，也无法对已升级前的历史快照实现无缝闭环。
目标：改造 `capture_baseline`、`reconcile_workspace_against_whitelist`、`_verify_scope_reconciliation` 及 `server.py` 检出调用点，实现：1) 快照捕获期按逻辑路径剪枝 `.agents/plugins/**` 与 `unmanaged_patterns`；2) 对账期结合逻辑/物理双视图与 `_discover_unmanaged_plugin_mount_roots` 安全忽略历史插件 `../...` 漂移键且不消耗慢路径哈希配额；3) 区分「仓库内越界改动」与「受管目录软链逃逸」并维持受管目录 Fail-Closed `deny`。
```

#### 【目标签名与类型契约】
```
@dataclass(frozen=True)
class ReconciliationReport:
    verdict: Literal["allow", "deny", "degraded"]
    violating_files: tuple[str, ...]
    checked_count: int
    fast_path_hits: int
    elapsed_ms: float
    degraded_reason: str | None
    escape_files: tuple[str, ...] = ()

def capture_baseline(
    workspace_root: str,
    task_id: str,
    session_id: str,
    unmanaged_patterns: Optional[Sequence[str]] = None,
) -> BaselineSnapshot: ...

def reconcile_workspace_against_whitelist(
    workspace_root: str,
    snapshot: BaselineSnapshot,
    whitelist_paths: Sequence[str],
    unmanaged_patterns: Sequence[str],
    max_slow_path_hashes: int = 100,
) -> ReconciliationReport: ...
```

#### 【分步改造指引】
1. 扩展 `manifest.py` 中 `ReconciliationReport`（末尾增加 `escape_files: tuple[str, ...] = ()`）与 `capture_baseline(workspace_root, task_id, session_id, unmanaged_patterns=None)`：使用 `_walk_workspace_files` 剪枝 `DEFAULT_UNMANAGED_PRUNE_PATTERNS` 与传入的 `unmanaged_patterns`，同时在 `server.py` 两处 `capture_baseline` 调用点（定向检出与顺序检出）传入 `config.governance_scope.unmanaged_paths` 与默认未受管模式。
2. 改造 `manifest.py` 的 `reconcile_workspace_against_whitelist`：将 `".agents/plugins/**"` 纳入 `effective_unmanaged`，预计算 `plugin_mount_roots = _discover_unmanaged_plugin_mount_roots(real_ws)`；阶段 1 遍历 `snapshot.fingerprints` 时，对逻辑命中 `effective_unmanaged` 的条目免消耗慢路径配额，对工作区外（如 `../...`）键值解析真实路径并严格校验是否属于 `plugin_mount_roots`——命中则记录 debug 日志并安全跳过，否则进入越界/逃逸校验。
3. 改造 `reconcile_workspace_against_whitelist` 阶段 2 与阶段 3：调用 `_walk_workspace_files` 获取新增文件，同时使用逻辑相对路径与物理相对路径——仅当逻辑路径命中 `effective_unmanaged` 时按未受管放行；若非未受管且真实路径逃逸 `real_ws` 或命中 `../`，分类为软链逃逸并列入 `violating_files` 与 `escape_files`；最后在 `state_machine.py` 的 `_verify_scope_reconciliation` 错误信息中清晰区分「仓库内越界改动」与「受管目录软链逃逸」。
4. 在 `plugins/quench-dev-tasks/server/tests/test_external_runner_scope_reconciliation.py` 补充针对双视图对账、`escape_files` 分类及 `state_machine` 差异化诊断信息的基础单元测试断言。

#### 【防御与边缘校验】
- `reconcile_workspace_against_whitelist` 必须严格保留现有 5 个参数名集合（`workspace_root`, `snapshot`, `whitelist_paths`, `unmanaged_patterns`, `max_slow_path_hashes`），严禁破坏 `test_reconcile_signature_param_names_are_pinned`。
- `capture_baseline` 的新增参数 `unmanaged_patterns: Optional[Sequence[str]] = None` 必须保持前 3 个位置参数完全向后兼容。
- 存量快照 `../...` 兼容分支仅当 `os.path.realpath(os.path.abspath(os.path.join(real_ws, rel_path)))` 严格落入 `_discover_unmanaged_plugin_mount_roots(real_ws)` 时才跳过；任何其他 `../` 或绝对路径越界键必须维持 Fail-Closed `deny`（含文件已被删除或修改的情况）。
- `ReconciliationReport` 如新增字段（`escape_files: tuple[str, ...] = ()`）必须放在末尾并提供默认空元组，确保所有既有位置/关键字构造与断言 100% 兼容。
- 当 `workspace_root` 本身为 `quorch` 仓时，`.agents/plugins.json` 指向仓内 `plugins`，不得被视为外部插件挂载，`plugins/**` 越界修改仍严格 `deny`。

#### 【DoD 验证命令】
```bash
.venv\Scripts\python.exe -m pytest plugins/quench-dev-tasks/server/tests/test_external_runner_scope_reconciliation.py plugins/quench-dev-tasks/server/tests/test_path_guard.py plugins/quench-dev-tasks/server/tests/test_v1_36_batch2_scope_and_config.py -q
```

---

### 任务 38.3 ✔️ 已完成 — 跨平台回归测试矩阵与架构契约加固

#### 【涉及文件】
```
[MODIFY] plugins/quench-dev-tasks/server/tests/test_path_guard.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_external_runner_scope_reconciliation.py
```

#### 【缺陷根因与修改目标】
```
根因：当前测试矩阵缺乏针对 `.agents/plugins` 外部目录联接/软链挂载、高并发插件修改超配额（>100 文件）、历史逃逸快照兼容性以及受管目录软链逃逸负向防御的自动化验证用例。
目标：在 `test_path_guard.py` 与 `test_external_runner_scope_reconciliation.py` 中补齐跨平台回归测试矩阵，全面验证 v1.38 的 5 项核心安全与隔离契约。
```

#### 【目标签名与类型契约】
```
def _create_dir_mount(link_path: Path, target_path: Path) -> None: ...
def test_logical_relpath_and_is_external_mount(tmp_path: Path) -> None: ...
def test_symlinked_plugin_mount_pruned_at_baseline_and_reconcile(tmp_path: Path) -> None: ...
def test_legacy_snapshot_external_plugin_drift_compatibility(tmp_path: Path) -> None: ...
def test_managed_dir_symlink_escape_still_denied(tmp_path: Path) -> None: ...
def test_self_hosted_plugin_repo_scope_not_relaxed(tmp_path: Path) -> None: ...
```

#### 【分步改造指引】
1. 在 `plugins/quench-dev-tasks/server/tests/test_path_guard.py` 新增 `logical_relpath` 与 `is_external_mount` 单元测试（覆盖普通子目录、外部 Junction/Symlink 挂载、非联接目录与跨盘符/不存在路径边界）。
2. 在 `plugins/quench-dev-tasks/server/tests/test_external_runner_scope_reconciliation.py` 编写跨平台目录联接/软链夹具（Windows 使用 `_winapi.CreateJunction` / `mklink /J`，POSIX 使用 `os.symlink`），并实现 5 个回归用例：a) `capture_baseline` 零 `plugin_repo` 文件与零 `../` 键；b) `checkout` 后在 `plugin_repo` 新增/修改/删除 150+ 文件仍 `verdict == "allow"` 且 `slow_path_hash_count` 不超配额；c) 含历史 `../plugin_repo/...` 键的旧 `BaselineSnapshot` 顺利通过 `reconcile_workspace_against_whitelist` 闭环（而不在挂载根内的 `../other/...` 键仍被拦截）；d) `src/evil_link` 挂载外部目录并修改其中文件时严格返回 `deny` 且 `escape_files` 非空；e) 以 `plugin_repo` 自身为 `workspace_root` 且 `.agents/plugins.json` 指向仓内 `plugins` 时，未声明白名单的 `plugins/quench-dev-tasks/server/manifest.py` 修改仍严格 `deny`。

#### 【防御与边缘校验】
- 临时目录联接/软链构造辅助函数需支持无管理员权限的 Windows NTFS Junction（`_winapi.CreateJunction` 或 `cmd /c mklink /J`，Windows Python 3.12）与 POSIX `os.symlink`，仅在两者均不可用时显式 skip。
- 确保测试夹具在 `tmp_path` 内隔离创建双仓（`target_repo` + 外部 `plugin_repo` + `outside_dir`），测试结束后自动清理且不污染真实工作区。
- 覆盖正向豁免（150+ 外部插件文件改动不触发 slow-path degraded）、存量旧快照 `../...` 兼容、以及负向安全拦截（受管目录 `src/evil_link` 逃逸与插件仓自托管 `plugins/**` 越界均返回 `deny`）。

#### 【DoD 验证命令】
```bash
.venv\Scripts\python.exe -m pytest plugins/quench-dev-tasks/server/tests/test_external_runner_scope_reconciliation.py plugins/quench-dev-tasks/server/tests/test_path_guard.py plugins/quench-dev-tasks/server/tests/test_v1_36_batch2_scope_and_config.py -q
```

---

