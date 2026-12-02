# 2026-12-02_v1_39_batch1_brand_surface_docs Development Tasks / 开发任务单

> **Execution Guidelines for AI Models / 执行模型须知**
> - Strictly follow each task's [Step-by-Step Instructions / 分步改造指引] in sequential order
> - Do not modify files outside the declared task scope / 不得修改任务未涉及的文件
> - Preserve all existing comments and docstrings unless explicitly instructed / 保留所有现有注释和文档字符串
> - **Mandatory Unit Test Assertions / 改逻辑必加单测断言**：Append assertions in the test directory to prevent regressions
> - Upon starting a task, update its status to `🔨 执行中`; upon completion, update to `✔️ 已完成`

- **Created Date / 创建日期**：2026-12-02

---

## Task List & Status / 任务清单与状态

### 任务 39.1 ✔️ 已完成 — 根门面与社区入口资产收敛

#### 【涉及文件】
```
[MODIFY] README.md
[MODIFY] README_zh.md
[MODIFY] CONTRIBUTING.md
[MODIFY] docs/FAQ.md
[MODIFY] plugins/quench-dev-tasks/README.md
```

#### 【缺陷根因与修改目标】
```
根因：README.md、README_zh.md、CONTRIBUTING.md、docs/FAQ.md 与 plugins/quench-dev-tasks/README.md 中仍混用总品牌名 Quench（如 Quench Dev-Orchestrator、quench check、Quench Hooks 等）作为工具自称，与 Quorch 工具定位混淆；另路线图提及的 CONTRIBUTING_zh.md 在仓库中不存在。
目标：遵循 v1.39 双层命名契约，将上述门面与社区入口文档中的 L1 产品自称、标题与 CLI 示例（quench check / quench check-engine）统一收敛为 Quorch / quorch，厘清总品牌归属（Part of the Quench ecosystem）与底层 quench-dev-tasks / quench_stack.yaml 稳定技术标识边界，同时保持 L2/L3 路径、Qquench/Quorch URL 与 2026-10-20/2026-11-11 历史脱敏日志原样不变。
```

#### 【目标签名与类型契约】
```
L1 Product Brand: Quorch (Part of the Quench ecosystem) | CLI: quorch check, quorch check-engine
L2/L3 Frozen Technical IDs: plugins/quench-dev-tasks/, quench-dev-tasks, .agents/quench_stack.yaml, .agents/.quench_hook.log, Qquench/Quorch
```

#### 【分步改造指引】
1. 更新 README.md 与 README_zh.md：将一级标题收口为 `# Quorch Dev-Orchestrator (\`quorch\`)`（可在副标题标注 *Part of the Quench ecosystem* 厘清总牌归属）；补充说明底层插件标识 \`quench-dev-tasks\` 与 \`quench_stack.yaml\` 为稳定技术标识；保留 \`Qquench/Quorch\` URL、\`2026-10-20\`/\`2026-11-11\` 历史脱敏日志摘录与 Apache-2.0 声明不变。
2. 更新 CONTRIBUTING.md：将标题与正文中的 \`Quench Dev-Orchestrator\` 及 \`Quench natively supports\` 收口为 \`Quorch Dev-Orchestrator\` 与 \`Quorch natively supports\`；保留 \`Qquench/Quorch.git\` 与 \`plugins/quench-dev-tasks/...\` 路径不变。
3. 更新 docs/FAQ.md：将导语 \`Quench Dev-Orchestrator\`、\`quench check\`、\`quench check-engine\`、\`Quench scripts\`、\`Quench Hooks\`、\`Quench is engineered\` 统一收口为 \`Quorch\` / \`quorch\`；补充说明 \`quench-dev-tasks\` 与 \`quench_stack.yaml\` 为历史稳定技术标识。
4. 更新 plugins/quench-dev-tasks/README.md：保留一级标题 \`# 🧊 quench-dev-tasks\`，补充简短说明指明该目录为 **Quorch** 治理套件的核心插件包（\`quench-dev-tasks\` 为稳定技术标识）。

#### 【防御与边缘校验】
- 严禁重命名 plugins/quench-dev-tasks/、.agents/quench_stack.yaml 或更改 Qquench/Quorch URL；严禁新建路线图中误列的 CONTRIBUTING_zh.md（经核查仓库中不存在该文件）。
- 保持 README.md 与 README_zh.md 中的 Apache-2.0 协议说明（test_license_header_consistency.py），不得引入 QUENCH_TEST_DURATION_BENCH_ACTIVE=1 或 TIER2_TARGET_S（test_architecture_hygiene.py）。
- 保持 LIVE_DOCS 代码块内零 raw_text=True/False 关键字调用（scripts/check_prompt_surface.py P3/P4）。

#### 【DoD 验证命令】
```bash
.venv\Scripts\python.exe scripts/check_prompt_surface.py
.venv\Scripts\python.exe -m pytest plugins/quench-dev-tasks/server/tests/test_license_header_consistency.py plugins/quench-dev-tasks/server/tests/test_architecture_hygiene.py -q
```

---

### 任务 39.2 ✔️ 已完成 — 架构、配置与协议主文档品牌对齐

#### 【涉及文件】
```
[MODIFY] docs/architecture/README.md
[MODIFY] docs/configuration.md
[MODIFY] dev_tasks_mcp_specification.md
[MODIFY] docs/guides/external-executor-onboarding.md
[MODIFY] docs/architecture/manifest_compaction_contract.md
[MODIFY] plugins/quench-dev-tasks/server/tests/test_prompt_cache_stability.py
```

#### 【缺陷根因与修改目标】
```
根因：架构、配置、MCP 规范与接入指南等核心技术文档仍多处以 Quench 自称产品或使用 quench check 示例，且 test_prompt_cache_stability.py:211 硬编码断言 docs/architecture/README.md 一级标题为 "Quench Dev-Orchestrator — System Architecture"。
目标：将 5 份主文档的 L1 标题、产品自称与 CLI 示例（quench check / quench check-engine）统一收敛为 Quorch / quorch，同步更新 test_prompt_cache_stability.py:211 标题断言，同时严格保留所有自动化门禁锚定标题、参数区块、DEPRECATED QUENCH_ROLE 说明与 [QUENCH-DISPATCH: ...] 协议标记。
```

#### 【目标签名与类型契约】
```
Preserved Anchors: '### 3.3.1 W10 Exclusion Domain (锁原语豁免域)', '<!-- QUENCH-PARAM-DEFAULTS-BEGIN/END -->', '[DEPRECATED] Static QUENCH_ROLE', '[QUENCH-DISPATCH: RUNNER | REVIEWER | RESEARCH]'
Updated Test Assertion (test_prompt_cache_stability.py:211): assert "Quorch Dev-Orchestrator — System Architecture" in prefix
```

#### 【分步改造指引】
1. 更新 docs/architecture/README.md：将一级标题（第 1 行）及正文中作为产品主语的 Quench 收敛为 Quorch；严禁修改 `### 3.3.1 W10 Exclusion Domain (锁原语豁免域)`、`4. Architectural Invariants` / `5. Source Code Mapping` 表结构、`Dual-Mode Orchestration & Autopilot Harness`、`Trust Model & Non-Security Boundary Declaration`、`[QUENCH-DISPATCH: ...]`、`.quench_runtime_mode.json`、`QUENCH_TEST_DURATION_BENCH_ACTIVE=quench-bench-v1` 与 `<!-- quench-prompt-surface:historical -->`。
2. 同步更新 plugins/quench-dev-tasks/server/tests/test_prompt_cache_stability.py 第 211 行断言为 `assert "Quorch Dev-Orchestrator — System Architecture" in prefix`。
3. 更新 docs/configuration.md：将标题与正文产品自称收口为 Quorch，将第 214/217 行 `quench check` / `quench check-engine` 更新为 `quorch check` / `quorch check-engine`；完整保留 `### 4.1` YAML 代码块与 `.agents/quench_stack.yaml` / `.quench_runtime_mode.json` 技术路径。
4. 更新 dev_tasks_mcp_specification.md：将第 1 行标题与正文产品自称（第 17/50/235 行）收口为 Quorch；完整保留 `<!-- QUENCH-PARAM-DEFAULTS-BEGIN/END -->`、`<!-- quench-task-meta: ... -->`、`<!-- quench-prompt-surface:historical -->` 与所有 `dev_*` 工具签名。
5. 更新 docs/guides/external-executor-onboarding.md 与 docs/architecture/manifest_compaction_contract.md：将正文中的产品称呼收口为 Quorch；完整保留 `[DEPRECATED] Static QUENCH_ROLE`、`quench-runner`/`quench-reviewer` 配置示例、`[QUENCH-DISPATCH: ...]` 信封、16 个 `dev_*` 工具名称与 `.agents/.quench/manifest.json` 路径。

#### 【防御与边缘校验】
- 不得破坏 test_doc_contract_hygiene.py（W10 标题唯一性、QUENCH_ROLE 弃用标记、QUENCH-DISPATCH 信封与宿主中性动词约束）。
- 不得破坏 test_onboarding_doc_contract.py（JSON/Bash 块语法合法性、16 个 dev_* 工具名精确对齐、非安全边界声明、§3.3 与 Skill 散文零 defaults to/默认/wait_max_s= 字面量）。
- 不得破坏 test_architecture_doc_anchor_integrity.py、test_response_budget_ssot.py、test_spec_param_defaults_contract.py 与 test_v1_36_batch5_tooling_and_docs.py。

#### 【DoD 验证命令】
```bash
.venv\Scripts\python.exe scripts/check_prompt_surface.py
.venv\Scripts\python.exe -m pytest plugins/quench-dev-tasks/server/tests/test_doc_contract_hygiene.py plugins/quench-dev-tasks/server/tests/test_onboarding_doc_contract.py plugins/quench-dev-tasks/server/tests/test_architecture_doc_anchor_integrity.py plugins/quench-dev-tasks/server/tests/test_prompt_cache_stability.py plugins/quench-dev-tasks/server/tests/test_spec_param_defaults_contract.py plugins/quench-dev-tasks/server/tests/test_response_budget_ssot.py plugins/quench-dev-tasks/server/tests/test_v1_36_batch5_tooling_and_docs.py -q
```

---

