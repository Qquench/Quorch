# 2026-12-02_v1_39_batch3_rules_and_hooks Development Tasks / 开发任务单

> **Execution Guidelines for AI Models / 执行模型须知**
> - Strictly follow each task's [Step-by-Step Instructions / 分步改造指引] in sequential order
> - Do not modify files outside the declared task scope / 不得修改任务未涉及的文件
> - Preserve all existing comments and docstrings unless explicitly instructed / 保留所有现有注释和文档字符串
> - **Mandatory Unit Test Assertions / 改逻辑必加单测断言**：Append assertions in the test directory to prevent regressions
> - Upon starting a task, update its status to `🔨 执行中`; upon completion, update to `✔️ 已完成`

- **Created Date / 创建日期**：2026-12-02

---

## Task List & Status / 任务清单与状态

### 任务 39.5 ✔️ 已完成 — 三端 AGENTS.md、Rules、Skills 与清单描述收口

#### 【涉及文件】
```
[MODIFY] AGENTS.md
[MODIFY] plugins/quench-dev-tasks/rules/AGENTS.md
[MODIFY] plugins/quench-dev-tasks/templates/AGENTS.md
[MODIFY] plugins/quench-dev-tasks/rules/coding-standards.md
[MODIFY] plugins/quench-dev-tasks/rules/dev-tasks-discipline.md
[MODIFY] plugins/quench-dev-tasks/skills/dev-tasks-workflow/SKILL.md
[MODIFY] plugins/quench-dev-tasks/skills/dev-tasks-review/SKILL.md
[MODIFY] plugins/quench-dev-tasks/plugin.json
[MODIFY] plugins/quench-dev-tasks/server/tests/test_anti_roleplay_discipline_contract.py
```

#### 【缺陷根因与修改目标】
```
根因：三端 AGENTS.md、Rules、Skills 与 plugin.json 描述中仍以 Quench DevTasks / Quench 自称工具；且 test_anti_roleplay_discipline_contract.py 第 34/48 行硬断言 dev-tasks-discipline.md 与 dev-tasks-review/SKILL.md 的旧一级标题。
目标：将三端 AGENTS.md、Rules、Skills 与 plugin.json description 中的人类可读产品称呼统一收口为 Quorch，同步更新 test_anti_roleplay_discipline_contract.py 标题基线，并严格保证三端核心不变量哨兵块逐字同步及 <= 120 行约束与所有 L2/L3 技术标识完好。
```

#### 【目标签名与类型契约】
```
Sync Invariant: AGENTS.md == rules/AGENTS.md == templates/AGENTS.md (inside <!-- QUENCH-CORE-INVARIANTS:BEGIN/END -->), each <= 120 lines
Preserved Tokens: "name": "quench-dev-tasks", "[QUENCH-DISPATCH: ...]", "[DEPRECATED] Static QUENCH_ROLE", "quench_stack.yaml"
```

#### 【分步改造指引】
1. 同步更新 AGENTS.md、plugins/quench-dev-tasks/rules/AGENTS.md 与 plugins/quench-dev-tasks/templates/AGENTS.md：将标题、副标题及哨兵块内首行 `*(All Quench tools ...)` 统一收敛为 `Quorch`，确保三端 `<!-- QUENCH-CORE-INVARIANTS:BEGIN/END -->` 区块逐字逐行一致且各自 <= 120 行；保留哨兵标签、`quench_stack.yaml`、`quench-dev-tasks`、`[QUENCH-DISPATCH: ...]` 与 `{{PROJECT_NAME}}`。
2. 更新 plugins/quench-dev-tasks/rules/coding-standards.md（第 1 行标题）与 plugins/quench-dev-tasks/rules/dev-tasks-discipline.md（第 1/3/60 行 `Quench` -> `Quorch`），保持 `quench-dev-tasks`、`quench.file_scope_guard`、`quench_stack.yaml`、`[QUENCH-DISPATCH: ...]`、六字段双语标题与 `INV-1`..`INV-9` 完整。
3. 更新 plugins/quench-dev-tasks/skills/dev-tasks-workflow/SKILL.md（第 3/6/8/110 行）与 plugins/quench-dev-tasks/skills/dev-tasks-review/SKILL.md（第 6 行）中的产品自称 `Quench` -> `Quorch`，严格保留 `[DEPRECATED] Static QUENCH_ROLE`、`[QUENCH-DISPATCH: ...]` 与 `quench_stack.yaml`。
4. 更新 plugins/quench-dev-tasks/plugin.json 的 `description`（在首部注明 `Quorch — `），严格保留 `"name": "quench-dev-tasks"` 不变。
5. 同步更新 plugins/quench-dev-tasks/server/tests/test_anti_roleplay_discipline_contract.py 第 34 行与第 48 行标题基线断言为 `# Quorch Dev-Tasks Resident Discipline (开发任务常驻执行纪律)` 与 `# Quorch Architecture & Task Review Guide (架构与任务审查指南)`。

#### 【防御与边缘校验】
- 三端 AGENTS.md（根目录、rules/、templates/）的 <!-- QUENCH-CORE-INVARIANTS:BEGIN/END --> 区块必须逐字逐行完全一致，且各文件总行数 <= 120 行；rules/AGENTS.md 首行严禁以 --- 开头；templates/AGENTS.md 保留 {{PROJECT_NAME}}。
- 保持 [QUENCH-DISPATCH: ...] 信封、哨兵标记、quench_stack.yaml、QUENCH_ROLE（[DEPRECATED]）、plugin.json 的 "name": "quench-dev-tasks" 与 coding-standards.md 示例 logger 名称不变。
- 保持 test_doc_contract_hygiene.py、test_onboarding_doc_contract.py、test_no_vendor_literals_in_core.py 与 scripts/check_prompt_surface.py 全绿。

#### 【DoD 验证命令】
```bash
.venv\Scripts\python.exe scripts/check_prompt_surface.py
.venv\Scripts\python.exe -m pytest plugins/quench-dev-tasks/server/tests/test_agents_md_sync.py plugins/quench-dev-tasks/server/tests/test_agents_md_template.py plugins/quench-dev-tasks/server/tests/test_anti_roleplay_discipline_contract.py plugins/quench-dev-tasks/server/tests/test_doc_contract_hygiene.py plugins/quench-dev-tasks/server/tests/test_onboarding_doc_contract.py plugins/quench-dev-tasks/server/tests/test_no_vendor_literals_in_core.py plugins/quench-dev-tasks/server/tests/test_rules_exporter.py -q
```

---

### 任务 39.6 ✔️ 已完成 — Hook 拦截弹窗与服务端提示文案收口

#### 【涉及文件】
```
[MODIFY] plugins/quench-dev-tasks/server/hooks/context_injector.py
[MODIFY] plugins/quench-dev-tasks/server/hooks/file_scope_guard.py
[MODIFY] plugins/quench-dev-tasks/server/server.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_hooks.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_context_injector_autopilot_harness.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_server_tools.py
```

#### 【缺陷根因与修改目标】
```
根因：context_injector.py 的 4 条注入守卫标题、file_scope_guard.py 的拦截原因文案及 server.py 的防滥用/Reviewer 提示前缀仍使用 Quench 自称；test_hooks.py 与 test_context_injector_autopilot_harness.py 亦硬断言上述旧文案。
目标：将面向 Agent 与用户的 Hook 注入守卫标题、拦截原因与服务端提示前缀统一收敛为 Quorch，同步更新 test_hooks.py、test_context_injector_autopilot_harness.py 与 test_server_tools.py 断言并补充正例验证，同时保持所有 L2/L3 服务名、协议信封、Logger 与状态文件路径完好。
```

#### 【目标签名与类型契约】
```
Hook Banners: 【Quorch DevTasks 上下文守卫】, 【Quorch Autopilot 接力守卫】, 【Quorch Autopilot 停靠提醒】, 【Quorch DevTasks 待确认任务提醒】
Intercept Prefix: [Quorch Anti-Abuse Guard Intercept] / 【Quorch 纪律红线拦截】 / No Quorch task is currently in '...' state
Frozen L2/L3: FastMCP("quench-dev-tasks"), "[QUENCH-DISPATCH: REVIEWER]", .quench_hook.log, .quench_bypass.json, .quench_stop_guard.json, quench_stack.yaml
```

#### 【分步改造指引】
1. 更新 plugins/quench-dev-tasks/server/hooks/context_injector.py：将 _build_reminder 中第 186/195/203/210 行的 4 条注入标题（【Quench DevTasks 上下文守卫】、【Quench Autopilot 接力守卫】、【Quench Autopilot 停靠提醒】、【Quench DevTasks 待确认任务提醒】）统一改为 Quorch；严禁修改 QUENCH_HOOK_DEBUG、"[QUENCH-DISPATCH:"、quench_stack.yaml 与 .quench_stop_guard.json。
2. 更新 plugins/quench-dev-tasks/server/hooks/file_scope_guard.py：将第 752 行治理规范提示、第 1176 行 Shell 旁路拦截提示与第 1341-1342 行未纳管修改拦截原因（No Quench task is currently in ... / 当前工作区未处于任何 Quench 任务的...）统一改为 Quorch；严禁修改 logger 名称（quench.hook.*）、.quench_hook.log、.quench_bypass.json 与 quench_stack.yaml。
3. 更新 plugins/quench-dev-tasks/server/server.py：将第 2113/3372/3844/3852/3854 行面向 Agent/用户的提示前缀（Quench Governance Framework、Quench DevTask、恢复 Quench 任务管控、[Quench Anti-Abuse Guard Intercept]、【Quench 纪律红线拦截】）统一改为 Quorch；严禁修改 FastMCP("quench-dev-tasks")、_logger = logging.getLogger("quench_dev_tasks.server")、"[QUENCH-DISPATCH: REVIEWER]"、quench-task-meta: 与 .agents/quench_stack.yaml。
4. 同步更新 plugins/quench-dev-tasks/server/tests/test_hooks.py（第 277 行更新为 `Quorch DevTasks 上下文守卫`，并补充验证 `No Quorch task is currently in` 拦截原因）、test_context_injector_autopilot_harness.py（第 55/77/97/113/161 行更新为 `【Quorch ...】`）及 test_server_tools.py（第 211 行补充断言 `[Quorch Anti-Abuse Guard Intercept]` 与 `Quorch 纪律红线拦截`）。

#### 【防御与边缘校验】
- 严禁修改 FastMCP("quench-dev-tasks") 服务名（test_server_daemon_launch_canary.py:112）、"[QUENCH-DISPATCH: REVIEWER]" 信封（test_handoff_protocol.py:377）、logger 名称（quench.hook.* / quench_dev_tasks.server）及 .quench_hook.log/.quench_bypass.json/.quench_stop_guard.json/quench_stack.yaml/QUENCH_HOOK_DEBUG 技术标识。
- 保持 _hygiene/scanner.py 与 check_no_api_bypass.py 零违例（严禁引入厂商字面量）。

#### 【DoD 验证命令】
```bash
.venv\Scripts\python.exe -m pytest plugins/quench-dev-tasks/server/tests/test_hooks.py plugins/quench-dev-tasks/server/tests/test_context_injector_autopilot_harness.py plugins/quench-dev-tasks/server/tests/test_server_tools.py plugins/quench-dev-tasks/server/tests/test_handoff_protocol.py plugins/quench-dev-tasks/server/tests/test_server_daemon_launch_canary.py plugins/quench-dev-tasks/server/tests/test_no_api_bypass.py plugins/quench-dev-tasks/server/tests/test_architecture_hygiene.py -q
```

---

