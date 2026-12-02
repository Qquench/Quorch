# 2026-12-02_v1_39_batch2_cli_and_scripts Development Tasks / 开发任务单

> **Execution Guidelines for AI Models / 执行模型须知**
> - Strictly follow each task's [Step-by-Step Instructions / 分步改造指引] in sequential order
> - Do not modify files outside the declared task scope / 不得修改任务未涉及的文件
> - Preserve all existing comments and docstrings unless explicitly instructed / 保留所有现有注释和文档字符串
> - **Mandatory Unit Test Assertions / 改逻辑必加单测断言**：Append assertions in the test directory to prevent regressions
> - Upon starting a task, update its status to `🔨 执行中`; upon completion, update to `✔️ 已完成`

- **Created Date / 创建日期**：2026-12-02

---

## Task List & Status / 任务清单与状态

### 任务 39.3 ✔️ 已完成 — cli.py 主命令扶正与包元数据对齐

#### 【涉及文件】
```
[MODIFY] plugins/quench-dev-tasks/server/cli.py
[MODIFY] plugins/quench-dev-tasks/server/pyproject.toml
[MODIFY] plugins/quench-dev-tasks/server/tests/test_cli.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_dod_guard.py
```

#### 【缺陷根因与修改目标】
```
根因：plugins/quench-dev-tasks/server/cli.py 仍以 prog="quench" 及“Quench 任务状态看板”、“Quench ReviewerEngine 体检报告”等自称输出 CLI 帮助与诊断横幅，pyproject.toml 中也将 quench 置于 quorch 之前，与 v1.39 工具主名定位不符；且 test_cli.py 与 test_dod_guard.py:468 仍硬断言旧 Quench/quench 输出文案。
目标：将 cli.py 主命令 prog 与终端展示文案统一收口为 quorch / Quorch，将 pyproject.toml [project.scripts] 中的 quorch = "cli:main" 置顶并保留 quench = "cli:main" 兼容别名，同时同步更新 test_cli.py 与 test_dod_guard.py 断言并补充验证 quorch 主名输出。
```

#### 【目标签名与类型契约】
```
ArgumentParser(prog="quorch", description="Quorch Dev Orchestrator (quorch) 命令行工具中心", ...)
[project.scripts]: quorch = "cli:main" (primary), quench = "cli:main" (backward-compatible alias)
```

#### 【分步改造指引】
1. 更新 plugins/quench-dev-tasks/server/cli.py：将第 3 行模块文档字符串、第 110 行看板标题（Quorch 任务状态看板）、第 273 行体检标题（Quorch ReviewerEngine 体检报告）、第 481 行 prog="quorch"、第 482 行 description 与第 530/546 行子命令 help 文案统一收敛为 Quorch / quorch；保留第 200/223/396/398 行涉及 .agents/quench_stack.yaml 与 quench_stack.local.yaml 的技术路径说明不变。
2. 更新 plugins/quench-dev-tasks/server/pyproject.toml：将第 8 行 description 更新为 "FastMCP Server for Quorch DevTasks Orchestrator"，并将 [project.scripts] 调整为 quorch = "cli:main" 置顶、quench = "cli:main" 保留在后作向后兼容别名；严禁修改 name = "quench-dev-tasks-server"。
3. 同步更新 plugins/quench-dev-tasks/server/tests/test_cli.py（第 38 行改为断言 "Quorch 任务状态看板"，第 109 行改为断言 "quorch" 并补充验证 "Quorch" 帮助输出）及 plugins/quench-dev-tasks/server/tests/test_dod_guard.py（第 468 行改为断言 "Quorch ReviewerEngine 体检报告"）。

#### 【防御与边缘校验】
- pyproject.toml 必须保留 name = "quench-dev-tasks-server"（避免破坏 uv.lock 依赖锚点）与 quench = "cli:main" 兼容入口。
- cli.py 严禁引入任何模型厂商字面量或原始 API 旁路（check_no_api_bypass.py 与 _hygiene/scanner.py vendor_literal_in_core），且必须保留 SERVER_DIR/SCRIPTS_DIR sys.path 锚定（test_import_mode_contract.py）。

#### 【DoD 验证命令】
```bash
.venv\Scripts\python.exe -m pytest plugins/quench-dev-tasks/server/tests/test_cli.py plugins/quench-dev-tasks/server/tests/test_dod_guard.py plugins/quench-dev-tasks/server/tests/test_import_mode_contract.py plugins/quench-dev-tasks/server/tests/test_no_api_bypass.py plugins/quench-dev-tasks/server/tests/test_architecture_hygiene.py -q
```

---

### 任务 39.4 ✔️ 已完成 — 安装引导、项目初始化与规则导出器文案收口

#### 【涉及文件】
```
[MODIFY] scripts/install.py
[MODIFY] plugins/quench-dev-tasks/scripts/init_project.py
[MODIFY] plugins/quench-dev-tasks/scripts/config_sync.py
[MODIFY] plugins/quench-dev-tasks/scripts/rules_exporter.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_cursor_init.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_rules_exporter.py
```

#### 【缺陷根因与修改目标】
```
根因：install.py、init_project.py、config_sync.py 与 rules_exporter.py 在终端横幅、[Quench] 日志前缀、Pre-commit Guard 注释头与导出规则文案中仍使用 Quench 自称；test_cursor_init.py 与 test_rules_exporter.py 亦断言上述旧品牌字面量。
目标：将 4 个安装/初始化/同步/规则导出脚本中的人类可读横幅、[Quorch] 日志前缀、Guard 提示文案与导出规则说明统一收敛为 Quorch，同步更新 test_cursor_init.py 与 test_rules_exporter.py 断言，同时 100% 保持所有 L2/L3 配置文件路径、键名、SPDX 头与 AST 门禁常量不变。
```

#### 【目标签名与类型契约】
```
Log prefix: "[Quorch] ..."
Pre-commit Guard header/shim: "# === Quorch Git Pre-commit Guard Injection ===" / "# Quorch Git Pre-commit Guard Shim"
Frozen L2/L3 Paths/Keys: plugins/quench-dev-tasks, .agents/plugins.json, .agents/quench_stack.yaml, .agents/mcp_config.json (quench-dev-tasks), .cursor/rules/quench-dev-tasks.mdc, has_quench_stack
```

#### 【分步改造指引】
1. 更新 scripts/install.py：将第 7/553/601/624/686 行的文档字符串、CLI description、Guard help 与安装横幅/结束语中的 Quench 收口为 Quorch；严禁触碰顶部 Apache-2.0 SPDX 头、_PROBE_PREFIX、.agents/.quench_path_backup.json 及 test_architecture_hygiene.py 校验的 AST 常量。
2. 更新 plugins/quench-dev-tasks/scripts/init_project.py：将第 180/193/199/209/218/223/234/305/459/477/549/607/689/735/773 行的 Guard 注入头/Shim、终端输出、体检报告与 argparse 文案中的 Quench 收口为 Quorch（第 689 行保留括号内（quench-dev-tasks））；严禁改动 has_quench_stack 键名、.agents/quench_stack.yaml、quench-dev-tasks 与 quench_server_def。
3. 更新 plugins/quench-dev-tasks/scripts/config_sync.py：将第 3/453 行的文档字符串/description 与第 442/446/464/466 行的 [Quench] 日志前缀统一收口为 Quorch / [Quorch]；严禁改动 quench-dev-tasks、quench-file-guard、quench-context-injector 与 .agents/mcp_config.json 键名。
4. 更新 plugins/quench-dev-tasks/scripts/rules_exporter.py：将第 3/26/28/29/47/91/92/162/222/247 行的导出规则标题、说明与 description 中的 Quench 收口为 Quorch；严禁改动 .cursor/rules/quench-dev-tasks.mdc 输出文件名与第 98 行 ServerName="quench-dev-tasks"。
5. 同步更新 plugins/quench-dev-tasks/server/tests/test_cursor_init.py（第 140/161/184 行）与 plugins/quench-dev-tasks/server/tests/test_rules_exporter.py（第 73/84/108 行）中的品牌断言为 Quorch（同步更新对应注释）。

#### 【防御与边缘校验】
- 严禁改动 scripts/install.py 的 SPDX 许可头与 AST 门禁常量（_is_enoent、_PROBE_REMOVE_RETRY_S、_LOG_ARTIFACT_RESERVE_CHARS 等），严禁改动 init_project.py 的 has_quench_stack 返回字典键名。
- 保持 .agents/plugins.json、.agents/quench_stack.yaml、.agents/mcp_config.json（quench-dev-tasks）及 .cursor/rules/quench-dev-tasks.mdc 路径与键名 100% 不变。
- 确认 check_no_api_bypass.py 与 compileall 零异常。

#### 【DoD 验证命令】
```bash
.venv\Scripts\python.exe -m compileall -q plugins/quench-dev-tasks/server plugins/quench-dev-tasks/scripts scripts
.venv\Scripts\python.exe -m pytest plugins/quench-dev-tasks/server/tests/test_cursor_init.py plugins/quench-dev-tasks/server/tests/test_rules_exporter.py plugins/quench-dev-tasks/server/tests/test_init_project.py plugins/quench-dev-tasks/server/tests/test_config_sync.py plugins/quench-dev-tasks/server/tests/test_install.py plugins/quench-dev-tasks/server/tests/test_v1_36_batch5_tooling_and_docs.py plugins/quench-dev-tasks/server/tests/test_license_header_consistency.py plugins/quench-dev-tasks/server/tests/test_architecture_hygiene.py -q
```

---

