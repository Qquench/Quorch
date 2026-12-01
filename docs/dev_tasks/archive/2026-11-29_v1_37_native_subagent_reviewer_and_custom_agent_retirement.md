# 2026-11-29_v1_37_native_subagent_reviewer_and_custom_agent_retirement Development Tasks / 开发任务单

> **Execution Guidelines for AI Models / 执行模型须知**
> - Strictly follow each task's [Step-by-Step Instructions / 分步改造指引] in sequential order
> - Do not modify files outside the declared task scope / 不得修改任务未涉及的文件
> - Preserve all existing comments and docstrings unless explicitly instructed / 保留所有现有注释和文档字符串
> - **Mandatory Unit Test Assertions / 改逻辑必加单测断言**：Append assertions in the test directory to prevent regressions
> - Upon starting a task, update its status to `🔨 执行中`; upon completion, update to `✔️ 已完成`

- **Created Date / 创建日期**：2026-11-29

---

## Task List & Status / 任务清单与状态

### 任务 37.1 ✔️ 已完成 — 退役自定义插件 Agent，收敛审查信封契约至 Skill、三端路由卡与未来路线锚点

#### 【涉及文件】
```
[DELETE] plugins/quench-dev-tasks/agents/reviewer/agent.md
[MODIFY] plugins/quench-dev-tasks/skills/dev-tasks-review/SKILL.md
[MODIFY] AGENTS.md
[MODIFY] plugins/quench-dev-tasks/rules/AGENTS.md
[MODIFY] plugins/quench-dev-tasks/templates/AGENTS.md
[MODIFY] .agents/quench_stack.yaml
[MODIFY] scripts/asset_inventory.py
[MODIFY] docs/architecture/over_engineering_inventory.md
[MODIFY] plugins/quench-dev-tasks/server/tests/fixtures/asset_inventory_default_golden.txt
[MODIFY] plugins/quench-dev-tasks/server/tests/test_doc_contract_hygiene.py
[MODIFY] docs/future_roadmap_ideas.md
```

#### 【缺陷根因与修改目标】
```
Antigravity v1.5.17+ 对自定义 Agent（含插件目录 `plugins/<name>/agents/*` 及动态创建的自定义子代理）实施了约 4 倍额度消耗乘数，而默认 Agent 与宿主原生内置子代理保持 1x 正常消耗。当前 `plugins/quench-dev-tasks/agents/reviewer/agent.md` 与 `skills/dev-tasks-review/SKILL.md` 职责高度重合，既会触发宿主注册自定义插件 Agent（带来 4x 踩雷与 `/agents` 误切风险），也缺少阻止模型运行时动态定义自定义子代理的防线。目标：将 `agent.md` 剩余的信封路由与子代理免调 status 契约迁入 `dev-tasks-review/SKILL.md` 后物理删除 `plugins/quench-dev-tasks/agents/`；在三端 `AGENTS.md` 补充极简原生子代理约束；同步清理 `managed_paths` 与资产清单/黄金快照；在 `test_doc_contract_hygiene.py` 迁移契约校验并新增防回归护栏；并在 `docs/future_roadmap_ideas.md` 登记 Trigger-Gated 未来路线锚点（待宿主开放轻量主会话向上调用高阶原生子代理时启用）。
```

#### 【目标签名与类型契约】
```
文档与门禁契约：
- `plugins/quench-dev-tasks/skills/dev-tasks-review/SKILL.md`: 新增 `## 6. Envelope Dispatch & Communication Contract` 节，包含 `[QUENCH-DISPATCH: RUNNER | REVIEWER | RESEARCH]`、宿主中立抽象动词（`read`, `write`, `execute_test`, `search`, `mcp_call`, `consult_review`）及 Subagent Status Exemption（`exempt from calling dev_tasks_status` / `子代理免调 status`）。
- 三端入口卡（`AGENTS.md` §4、`plugins/quench-dev-tasks/rules/AGENTS.md` §4、`plugins/quench-dev-tasks/templates/AGENTS.md` §6）: 在哨兵块外部追加 1 行紧凑约束（要求直接使用宿主原生内置子代理配合 `[QUENCH-DISPATCH: ...]` 信封派发，禁止动态定义或注册自定义子代理类型）；三文件均保持 `<= 120` 行，双哨兵块逐字同步，`rules/AGENTS.md` 无 YAML frontmatter。
- `plugins/quench-dev-tasks/server/tests/test_doc_contract_hygiene.py`:
  - `test_quench_dispatch_envelope_present` 与 `test_host_neutral_verbs_in_prompts` 将检查目标由 `plugins/quench-dev-tasks/agents/reviewer/agent.md` 迁移至 `plugins/quench-dev-tasks/skills/dev-tasks-review/SKILL.md`；
  - 新增 `def test_no_plugin_custom_agents_directory() -> None`: 断言 `not (REPO_ROOT / "plugins/quench-dev-tasks/agents").exists()`。
- `docs/future_roadmap_ideas.md`: 在 `## 1. Active Candidate Pool` 新增 `### 1.4 [P2] [Trigger-Gated] Upward High-Tier Native Subagent Reviewing in Standard Mode`，记录唤醒条件及 3 条锁定设计结论，并更新 §2 历史账本对 `agents/reviewer/agent.md` 的退役说明。
```

#### 【分步改造指引】
1. 将 `plugins/quench-dev-tasks/agents/reviewer/agent.md` 末尾 `## Envelope Dispatch & Communication Contract` 的三项契约（`[QUENCH-DISPATCH: RUNNER | REVIEWER | RESEARCH]`、宿主中立抽象动词列表、以及 Subagent Status Exemption `exempt from calling dev_tasks_status` / `子代理免调 status`）完整合入 `plugins/quench-dev-tasks/skills/dev-tasks-review/SKILL.md` 末尾（新增 `## 6.` 节），随后物理删除 `plugins/quench-dev-tasks/agents/reviewer/agent.md` 及空目录 `plugins/quench-dev-tasks/agents/`。
2. 在 `AGENTS.md` 与 `plugins/quench-dev-tasks/rules/AGENTS.md` 的 `## 4. Subagent Protocol & Envelope Dispatch` 末尾（哨兵块外），以及 `plugins/quench-dev-tasks/templates/AGENTS.md` 的 `## 6. Subagent Delegation Tier` 末尾（哨兵块外），同步追加 1 行约束：要求直接使用宿主原生内置子代理配合 `[QUENCH-DISPATCH: ...]` 信封，严禁动态定义或注册自定义子代理类型（保持 `AGENTS.md` 与 `rules/AGENTS.md` 逐字一致，三文件均 `<= 120` 行且不改动哨兵块）。
3. 更新 `.agents/quench_stack.yaml`（从 `governance_scope.managed_paths` 移除 `plugins/quench-dev-tasks/agents/**`）与 `scripts/asset_inventory.py`（从 `CONSUMER_SCAN_ROOTS` 与 `DOC_ROOT_RELS` 移除 `"plugins/quench-dev-tasks/agents"`），并运行 `python scripts/asset_inventory.py` 刷新 `docs/architecture/over_engineering_inventory.md` 及同步更新 `plugins/quench-dev-tasks/server/tests/fixtures/asset_inventory_default_golden.txt`。
4. 更新 `plugins/quench-dev-tasks/server/tests/test_doc_contract_hygiene.py`：将 `test_quench_dispatch_envelope_present` 与 `test_host_neutral_verbs_in_prompts` 中的 `agents/reviewer/agent.md` 替换为 `plugins/quench-dev-tasks/skills/dev-tasks-review/SKILL.md`，并新增 `test_no_plugin_custom_agents_directory()` 防回归断言。
5. 更新 `docs/future_roadmap_ideas.md`：在 `## 1. Active Candidate Pool` 追加 `### 1.4 [P2] [Trigger-Gated]` 条目，明确唤醒条件（宿主支持从轻量主会话通过原生子代理向上调用高阶模型时）与三条前置设计锚点（只用原生内置子代理；`standard` 模式下由高阶原生子代理直接签发并由 `file_scope_guard` 兜底 `INV-6`，禁止低阶主会话听文字反馈代签；届时先补防伪造审计凭据再评估放开 `_MODE_ACCEPTED_SOURCES["standard"]`）；同时更新 `## 2.` L80 关于 `agents/reviewer/agent.md` 的退役说明。
6. 执行 DoD 验证命令，确认文档同步、卫生门禁、资产清单一致性与零瞬态字面量检查全部通过。

#### 【防御与边缘校验】
- 严格保证 `AGENTS.md`、`plugins/quench-dev-tasks/rules/AGENTS.md`、`plugins/quench-dev-tasks/templates/AGENTS.md` 两个 `<!-- QUENCH-CORE-INVARIANTS:BEGIN/END -->` 哨兵块逐字一致且三文件总行数 `<= 120`。
- 新增至 `dev-tasks-review/SKILL.md` 与三端 `AGENTS.md` 的文案严禁包含任何具体模型/厂商/瞬态档位字面量（如 `flash`、`pro`、`hydrogen`、`neon`、`carbon` 等），须满足 `test_no_vendor_literals_in_core.py`，且避免触发 `test_onboarding_doc_contract.py` 默认字面量正则。
- 必须确保 `plugins/quench-dev-tasks/agents/` 目录完全移除而不留空目录，使 `test_no_plugin_custom_agents_directory()` 与 `asset_inventory.py --check` 稳定通过。
- 同步更新 `over_engineering_inventory.md` 后需保留 LF 行尾（避免 `asset_inventory.py --check` 触发 CRLF 告警）。

#### 【DoD 验证命令】
```bash
pytest plugins/quench-dev-tasks/server/tests/test_agents_md_sync.py plugins/quench-dev-tasks/server/tests/test_agents_md_template.py plugins/quench-dev-tasks/server/tests/test_doc_contract_hygiene.py plugins/quench-dev-tasks/server/tests/test_no_vendor_literals_in_core.py plugins/quench-dev-tasks/server/tests/test_onboarding_doc_contract.py plugins/quench-dev-tasks/server/tests/test_asset_inventory.py
python scripts/asset_inventory.py --check
```

---

### 任务 37.2 ✔️ 已完成 — 改造服务端 Subagent Handoff 载荷为宿主原生契约并预留标准模式审计锚点

#### 【涉及文件】
```
[MODIFY] plugins/quench-dev-tasks/server/server.py
[MODIFY] plugins/quench-dev-tasks/server/project_config.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_handoff_protocol.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_server_tools.py
[MODIFY] plugins/quench-dev-tasks/server/tests/test_spec_refine.py
```

#### 【缺陷根因与修改目标】
```
当前 `server.py::_resolve_handoff_envelope` 在 `subagent` 策略 payload 中硬编码 `"agent": "reviewer"`，且 `dev_tasks_escalate` 返回 `"suggested_subagent": "reviewer"`。在自定义插件 Agent 退役后，该字面量仍会诱导宿主模型尝试按名调用自定义 Agent（触发 4x 消耗或运行时未找到错误）。同时，后续若宿主开放轻量主会话向上调用高阶原生子代理，需要服务端提前具备向前兼容的原生子代理载荷结构，并在 `project_config.py::_MODE_ACCEPTED_SOURCES` 保留清晰架构锚点。目标：保留默认 `strategy_order`（`["subagent", "engine", "manual"]`）不变；将 `subagent_strat["payload"]` 与 `suggested_subagent` 升级为宿主中立、向前兼容的原生内置子代理契约；在 `_MODE_ACCEPTED_SOURCES` 旁补充注释锚点而不提前放宽 `standard` 模式门禁；补全回归单测并跑通全量测试。
```

#### 【目标签名与类型契约】
```
# 1. server.py::_resolve_handoff_envelope (保持函数签名与默认 strategy_order=["subagent", "engine", "manual"] 不变)
subagent_strat: Dict[str, Any] = {
    "strategy": "subagent",
    "available": subagent_available,
    "payload": {
        "dispatch_mode": "host_native_subagent",
        "role": "reviewer",
        "envelope": "[QUENCH-DISPATCH: REVIEWER]",
        "model_tier": "strong_reasoning",
        "skill_ref": "dev-tasks-review/SKILL.md",
        "prompt": subagent_prompt,
        "context_files": safe_context_files,
        "callback_instruction": (
            "Dispatch via host built-in native subagent (strong-reasoning tier; never custom plugin agent); "
            "conduct read-only review and invoke dev_tasks_confirm directly or return blocking findings."
        ),
    },
}
# 注意：移除 `"agent": "reviewer"` 键；`subagent_prompt` 同步申明仅使用宿主原生内置子代理（禁止自定义插件/动态子代理）。

# 2. server.py::dev_tasks_escalate 返回字段
"suggested_subagent": "host_native_reviewer",

# 3. project_config.py::_MODE_ACCEPTED_SOURCES (运行时值 100% 保持不变，仅补充 2 行架构锚点注释)
_MODE_ACCEPTED_SOURCES: Final[Mapping[str, frozenset[str]]] = MappingProxyType({
    "standard": frozenset({"reviewer_client"}),
    "inverted": frozenset({"reviewer_client", "host_subagent"}),
    "auto_fallback": frozenset({"reviewer_client"}),
})
```

#### 【分步改造指引】
1. 修改 `plugins/quench-dev-tasks/server/server.py::_resolve_handoff_envelope`：保持默认 `strategy_order` 为 `["subagent", "engine", "manual"]`，将 `subagent_strat["payload"]` 替换为上述宿主原生契约结构（移除 `"agent": "reviewer"`），并在 `subagent_prompt` 明确要求通过宿主原生内置子代理（强推理档位）派发、禁止自定义 Agent，且保留直接调用 `dev_tasks_confirm` 或返回阻塞缺陷的终态指引。
2. 修改 `plugins/quench-dev-tasks/server/server.py::dev_tasks_escalate`：将 `"suggested_subagent"` 从 `"reviewer"` 改为 `"host_native_reviewer"`，并检查同步更新 `instruction` 文案使之明确指向宿主原生子代理（同时保留原有核心返回键与响应字节预算）。
3. 修改 `plugins/quench-dev-tasks/server/project_config.py`：在 `_MODE_ACCEPTED_SOURCES` 定义上方补充 2 行架构锚点注释，说明 `standard` 模式当前刻意锁定为 `{"reviewer_client"}`，未来宿主支持从轻量主会话向上调用高阶原生子代理时，需先补齐防伪造签发凭据机制再评估扩展 `host_subagent`（严禁修改字典运行时值）。
4. 更新并强化单测：在 `test_handoff_protocol.py` 新增针对原生载荷的断言（校验 `dispatch_mode == "host_native_subagent"`、`"agent" not in payload`、`role == "reviewer"`、`envelope == "[QUENCH-DISPATCH: REVIEWER]"`、`model_tier == "strong_reasoning"`、`skill_ref == "dev-tasks-review/SKILL.md"` 及默认 `strategy_order` 不变）；确认/增强 `test_server_tools.py` 与 `test_spec_refine.py` 对 `suggested_subagent == "host_native_reviewer"` 的精确校验。
5. 运行针对性回归测试与全量 `pytest plugins/quench-dev-tasks/server/tests`，确保 100% 通过。

#### 【防御与边缘校验】
- 严格保持 `INV-5` 厂商中立与零瞬态档位字面量约束（`server.py` 与 `project_config.py` 不得出现 `flash`、`pro`、`hydrogen`、`neon`、`carbon` 等字面量，`test_no_vendor_literals_in_core.py` 必过）。
- 严禁提前放宽 `_MODE_ACCEPTED_SOURCES["standard"]` 或新增无需求来源的签发令牌逻辑，确保 `SAFETY_DOWNGRADE_DENIED` 现有门禁测试 100% 原样通过。
- 保持 `test_handoff_protocol.py` 全部不变量：R3（`manual` 恒在末尾且可用）、`< 50ms` 内存预算、零 stdout 污染、路径穿越清洗、密钥脱敏与向后兼容字段。
- 保持 `RESPONSE_BUDGET_BYTES`（`test_response_budget_ssot.py`、`test_tool_response_slim.py`）以及零 MCP 工具 Schema 变更（`test_tool_surface_contract.py`、`test_tool_surface_snapshot.py`）。

#### 【DoD 验证命令】
```bash
pytest plugins/quench-dev-tasks/server/tests/test_handoff_protocol.py plugins/quench-dev-tasks/server/tests/test_server_tools.py plugins/quench-dev-tasks/server/tests/test_spec_refine.py plugins/quench-dev-tasks/server/tests/test_no_vendor_literals_in_core.py plugins/quench-dev-tasks/server/tests/test_response_budget_ssot.py plugins/quench-dev-tasks/server/tests/test_tool_surface_contract.py
pytest plugins/quench-dev-tasks/server/tests
```

---

