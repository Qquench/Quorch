# Changelog

All notable changes and architectural evolutions of the **Quench Dev-Orchestrator (`quorch`)** project are documented here.
Unlike real-time specification documents (which reflect only the active design), this changelog tracks historical decisions, problem root causes, and version upgrades.

## [2026-12-02] 2026-12-02_v1_39_batch3_rules_and_hooks.md

- **Task 39.5**: 三端 AGENTS.md、Rules、Skills 与清单描述收口
- **Task 39.6**: Hook 拦截弹窗与服务端提示文案收口

## [2026-12-02] 2026-12-02_v1_39_batch2_cli_and_scripts.md

- **Task 39.3**: cli.py 主命令扶正与包元数据对齐
- **Task 39.4**: 安装引导、项目初始化与规则导出器文案收口

## [2026-12-02] 2026-12-02_v1_39_batch1_brand_surface_docs.md

- **Task 39.1**: 根门面与社区入口资产收敛
- **Task 39.2**: 架构、配置与协议主文档品牌对齐

## [2026-12-02] 2026-12-02_v1_38_symlinked_plugin_mount_scope_isolation.md

- **Task 38.1**: 逻辑相对路径辅助原语与外部插件挂载根发现
- **Task 38.2**: 对账阶段逻辑/物理双视图判定与存量逃逸快照兼容
- **Task 38.3**: 跨平台回归测试矩阵与架构契约加固

## [2026-12-01] 2026-12-01_v1_37_overwrite_hash_and_path_canonicalization.md

- **Task 37.1**: Controlled Overwrite Manifest Hash Sync
- **Task 37.2**: Write-Time Affected Files Path Canonicalization
- **Task 37.3**: Reconcile-Time Whitelist Path Canonicalization
- **Task 37.4**: Hook Glob & Audit Gate Path Alignment

## [2026-11-29] 2026-11-29_v1_37_native_subagent_reviewer_and_custom_agent_retirement.md

- **Task 37.1**: 退役自定义插件 Agent，收敛审查信封契约至 Skill、三端路由卡与未来路线锚点
- **Task 37.2**: 改造服务端 Subagent Handoff 载荷为宿主原生契约并预留标准模式审计锚点

## [2026-11-27] 2026-11-27_ci_tier1_fast_budget_fix.md

- **Task 36.17**: 修复 Windows CI Tier-1 耗时红灯：重型用例归位 Tier-2、无损优化 AST 扫描并收敛 TIER1_HARD_FAIL_S 为 10.0s SSOT

## [2026-11-26] 2026-11-26_v1_36_ci_6b14210_hotfix_and_archive.md

- **Task 36.16**: 修复 6b14210 双平台 CI 失败并同步归档资产基线

## [2026-11-26] 2026-11-26_v1_36_post_archival_ci_sync.md

- **Task 36.15**: 路线图归档后资产清单黄金基线同步与跨平台 CI 测试固件加固

## [2026-11-26] 2026-11-26_v1_36_batch6_2_tier1_byte_precheck.md

- **Task 36.14**: 修复 conftest.py 的 tier1_fast 预过滤以完整保留全部 210 项显式标记单测

## [2026-11-26] 2026-11-26_v1_36_batch6_1_shell_test_alignment.md

- **Task 36.13**: 对齐 test_v1_36_batch2_scope_and_config.py:184 Shell 兜底保护断言与既有契约

## [2026-11-26] 2026-11-26_v1_36_batch6_tier2_regression_closure.md

- **Task 36.12**: 收口全量 Tier-2 回归发现的 Tier-1 采集耗时、Form C 非终态、SPDX 头与 Shell 兜底标记

## [2026-11-26] 2026-11-26_v1_36_batch5_tooling_eager_ci_and_docs.md

- **Task 36.10**: 修复 config_sync 16 个 Eager 工具同步、init_project 只读诊断与 CLI/门禁脚本加固
- **Task 36.11**: 对齐配置模板/三端 AGENTS.md/架构协议文档，补齐打包依赖、CI 静态门禁与资产快照

## [2026-11-26] 2026-11-26_v1_36_batch4_reviewer_jobs_and_engine.md

- **Task 36.8**: 修复 reviewer_jobs 孤儿态回弹 RUNNING、on_prog 无锁漏刷墙钟与取消/恢复缺陷
- **Task 36.9**: 打通流式引擎异常继承/断流、RotatingFileSink 线程锁与零 stat 日志/审计闭环

## [2026-11-26] 2026-11-26_v1_36_batch3_state_machine_and_leases.md

- **Task 36.6**: 统一 Markdown->Manifest 锁序，修复 reclaim 半提交、租约伪造与裸 ID 墓碑遮蔽
- **Task 36.7**: 加固 state_machine 围栏/BOM 保全、normalize_status 词边界、task_writer 保态与原子写

## [2026-11-26] 2026-11-26_v1_36_batch2_scope_guards_and_config_safety.md

- **Task 36.4**: 封堵物理范围守卫（PreToolUse / PathGuard / Pre-Commit）逃逸并加固 Stop Hook 熔断精度
- **Task 36.5**: 加固 project_config 本地覆盖单调防线/迁移锁与 code_explorer 软链接沙箱

## [2026-11-26] 2026-11-26_v1_36_batch1_autopilot_and_gateway_contracts.md

- **Task 36.1**: 修复 Autopilot CONFIRM 不可达、dev_reviewer_poll 非终态契约污染与归档/计数断路
- **Task 36.2**: 加固 runtime_mode 锁重入/非字典容错与 response_compactor 阶梯钳制精度
- **Task 36.3**: 收紧 server.py 任务路径工作区禁锢、DoD AST 断言检测与 UTC 时间标准

## [2026-11-22] 2026-11-22_pyright_pyrefly_dual_compat.md

- **Task 1.1**: 在根与服务端 pyproject.toml 中同步补充 [tool.pyright] extraPaths 与 PEP 562 兼容配置
- **Task 1.2**: 对齐负向单测忽略标记与测试契约访问以实现 Pyright/Pyrefly 双引擎零报错

## [2026-11-22] 2026-11-21_fix_real_pyright_type_issues.md

- **Task 1.1**: 修复 probe_client_capabilities、project_config 与 manifest 中的真实类型窄化与流守卫问题
- **Task 1.2**: 修复 reviewer_jobs、reviewer_engine 与 server 中的属性守卫及 TypedDict 安全索引问题

## [2026-11-21] 2026-11-21_fix_ubuntu_ci_test_hooks.md

- **Task 1.1**: 修复 Ubuntu CI 中 test_hooks.py 跨平台外部路径硬编码导致的断言失败

## [2026-11-21] 2026-11-21_v1_35_vendor_neutral_subagent_tier_routing.md

- **Task 35.1**: 规则、Skill 与三端入口路由卡的厂商/档位中立路由契约补全
- **Task 35.2**: Runtime Role Contract、Harness Instruction 与 Hook Baton 档位语义对齐及门禁测试

## [2026-11-21] 2026-11-21_full_ide_diagnostics_cleanup.md

- **Task 1.1**: Pyrefly 配置对齐与根目录 scripts/ 静态诊断清零
- **Task 1.2**: 插件脚本与 Hook 层 Pyrefly/Ruff 诊断修复
- **Task 1.3**: 核心服务端基础模块 Pyrefly 与 Ruff 诊断清零
- **Task 1.4**: consultation / reviewer_engine / reviewer_jobs 运行时隐患与静态诊断修复
- **Task 1.5**: 测试套件 Pyrefly 静态类型诊断全量清零
- **Task 1.6**: 测试套件 Ruff 卫生清理与全仓零诊断终态验收

## [2026-11-21] 2026-11-21_v1_34_agent_brain_artifact_whitelist.md

- **Task 34.1**: Agent Brain 运行期制品白名单、多段 ** Glob 路径段匹配加固与配置模板对齐

## [2026-11-18] 2026-11-18_fix_shell_bypass_false_positives_and_bilingual_guards.md

- **Task 1.1**: Fix detect_shell_write_bypass false positives on Python inline scripts and add bilingual status guard messages

## [2026-11-18] 2026-11-18_switch_license_to_apache2.md

- **Task 1.1**: Switch project open-source license from MPL-2.0 to Apache-2.0

## [2026-11-14] 2026-11-14_exclude_archive_from_vscode_search.md

- **Task 1**: Configure repo-level VS Code search exclusions and allowlist `settings.json` (rev.3)

## [2026-11-14] 2026-11-14_clean_all_pyrefly_diagnostics_and_test_hygiene.md

- **Task 3.1**: Zero out all Pyrefly diagnostics and test architecture type errors

## [2026-11-14] 2026-11-14_consolidate_micro_ast_and_doc_tests.md

- **Task 2.1**: Consolidate fragmented AST and documentation gate test scripts

## [2026-11-14] 2026-11-14_fix_server_pyrefly_diagnostics.md

- **Task 1.1**: Fix static typing and namespace diagnostics in `server.py` for Pyrefly

## [2026-11-14] 2026-11-14_fix_pyrefly_bad_function_definition_ctx_context.md

- **Task 1.1**: Fix `ctx` parameter `bad-function-definition` and anchor FastMCP Context injection, null guards, and zero schema drift

## [2026-11-14] 2026-11-14_fix_pyrefly_missing_import_check_prompt_surface.md

- **Task 1.1**: Fix Pyrefly missing-import diagnostic for `check_prompt_surface` (structured search-path fix, semantic config contract guard, and static verification)

## [2026-11-13] 2026-11-13_fix_context_injector_config_sync_import.md

- **Task 1.1**: Resolve missing static `config_sync` import diagnostic in `context_injector`

## [2026-11-13] 2026-11-13_fix_context_injector_reviewer_import.md

- **Task 1.1**: Fix phantom `ReviewerClient` import in `context_injector` causing false external API status detection

## [2026-11-11] 2026-11-11_ci_fix_engine_key.md

- **Task 1.3**: Preserve `engine` key during `refine_spec` payload compression

## [2026-11-11] 2026-11-11_ci_test_failures_fix.md

- **Task 1.1**: Fix cross-platform path rejection, installer template key names, poll test signatures, and hygiene audit allowlist
- **Task 1.2**: Fix response compression truncation retention, `RefineSpec` core key preservation, and observability test robustness

## [2026-11-11] 2026-11-11_v1_33_mcp_response_slimming.md

- **Task 33.0**: Budget SSOT de-duplication, overflow constants, and INV-10 wording reconciliation
- **Task 33.1**: Runtime budget clamp pipeline and classifier reachability reconciliation
- **Task 33.2**: Bounded clamping in `dev_tasks_status`, tail-read hook logs, and `full` superset invariants
- **Task 33.3**: Interactive tool frozen vocabulary reconciliation, echo stripping, and full-surface budget regression tests

## [2026-11-11] 2026-11-11_v1_32_code_explorer_constants_and_robustness.md

- **Task 32.1**: Code Explorer Constants Evolution & list_dir Cursor Pagination

## [2026-11-11] 2026-11-11_v1_31c_mcp_schema_size_gate_hardening.md

- **Task 31.3**: Schema 尺寸门禁物理化落地与模板断言硬化

## [2026-11-11] 2026-11-11_v1_31b_mcp_eager_resilience.md

- **Task 31.2**: Slim Heavy MCP Tool Schemas under 850B for Antigravity Eager Resilience

## [2026-11-11] 2026-11-11_v1_31_mcp_schema_slimming.md

- **Task 31.1**: MCP Tool Surface Docstring Slimming & Hard Cap under 600B

## [2026-11-10] 2026-11-10_v1_30_batch1_cursor_pagination_and_progressive_code_exploration.md

- **Task 30.1**: 代码探索器游标分页、行原子化窗口与渐进式展开原语（Phases 1-5）

## [2026-11-02] 2026-11-02_v1_29_batch1_reviewer_anti_anchoring_phase1.md

- **Task 29.1**: Reviewer 前提审计输出契约与咨询遥测埋点 (Phase 1, r7.2 终极闭环版)

## [2026-10-31] 2026-10-31_v1_28_batch3_harness_overlap_drilldown.md

- **Task 28.5**: 升级 autopilot_harness._extract_top_module_dir 支持外层容器目录子模块下钻与根文件桶隔离

## [2026-10-31] 2026-10-31_v1_28_batch2_agy2_single_mount_and_hooks.md

- **Task 28.3**: config_sync 单源插件去重、file_scope_guard 适配 edit_file/write_file 与单次熔断 Stop Hook
- **Task 28.4**: 插件原生 rules/AGENTS.md 三端哨兵同步、当前工作区冗余配置自愈与架构文档收口

## [2026-10-31] 2026-10-31_v1_28_batch1_audit_gate_and_job_gc.md

- **Task 28.1**: 显式委派模式（Explicit inverted）AuditGate 免外部凭据闭环与防回退绕过加固
- **Task 28.2**: 固化 POLL_WAIT_MAX_S_HARD_CEILING 常量 SSOT 与 ReviewerJobSupervisor 终态作业机会式 GC

## [2026-10-28] 2026-10-28_v1.27_step02_align_invariants_and_golden_fixtures.md

- **Task 27.2**: 校准 AGENTS.md 核心哨兵同步、恢复交接卡金样本 SHA-256 兼容性并保全纪律标题契约

## [2026-10-28] 2026-10-28_v1.27_step01_eradicate_legacy_handoff_card_interrupts.md

- **Task 27.1**: 彻底根除遗留交接卡打断自动流程缺陷与 Autopilot 流水线提示词契约对齐

## [2026-10-28] 2026-10-28_v1.26_step04_context_injector_autopilot_alignment.md

- **Task 26.4**: Autopilot 流水线提示词解耦与 Context Injector 规约升级

## [2026-10-28] 2026-10-28_v1.26_step03_ast_slice_cache_determinism.md

- **Task 26.3**: 多轮 AST 切片确定性排序与上下文驻留复用算法

## [2026-10-28] 2026-10-28_v1.26_step02_static_prefix_block_alignment.md

- **Task 26.2**: 静态系统前缀 64-token Block 梯度对齐填充算法（终审强化版）

## [2026-10-27] 2026-10-27_v1.26_step01_prompt_cache_telemetry_and_gradient_optimization.md

- **Task 1.1**: 修复 acomplete 流式调用 Usage 解析与全量遥测审计落盘
- **Task 1.2**: 重构 PromptAssembler 四段式稳定性梯度布局与切片装配解耦

## [2026-10-25] 2026-10-25_auto_render_agents_mcp_config.md

- **Task 1.1**: 抽取 .agents/mcp_config.json 渲染与安全合并唯一真相源，并在 init_project 中接入与收敛 server 任务扫描
- **Task 1.2**: 在 config_sync 中实现工作区 mcp_config 自愈，在 install.py 中固化本地配置与快照回滚，并补齐 diagnose 断言

## [2026-10-24] 2026-10-24_v1_25_batch3_docs_skills_and_integration.md

- **Task 25.5**: AGENTS.md、工作流 Skill 与纪律规范的三层隔离、双层探查及 Autopilot 闭环契约升级
- **Task 25.6**: 架构规范、MCP 协议规格与配置文档同步及全量测试收口

## [2026-10-24] 2026-10-24_v1_25_batch2_dual_mode_and_autopilot_harness.md

- **Task 25.2**: 持久化双模运行时状态（.quench_runtime_mode.json）、可见自动回退与 dev_tasks_status 热切换及角色契约下发
- **Task 25.3**: Autopilot compute_next_action 纯函数引擎与状态转移表测试
- **Task 25.4**: 接力棒工具接入、audit_gate.accepted_sources 来源策略与 CAS 失配重封包

## [2026-10-23] 2026-10-23_v1_25_batch1_reviewer_prompt_proportionality.md

- **Task 25.1**: 审查引擎、工具描述与 Skill 提示词去诱导化（Context-Proportional 重塑）

## [2026-10-22] 2026-10-22_ci_fix_cross_platform_path_and_filelock.md

- **Task 1.1**: 修复 `_DRIVE_ABS` 命名常量字符类、加固 W10 单次 Poll 作用域与案例 12 归档（Rev A11 闭环）

## [2026-10-22] 2026-10-22_fix_git_pre_commit_guard_downstream_isolation.md

- **Task 1.1**: 修复 git_pre_commit_guard 对下游业务工程的 Prompt Surface 误伤拦截（终审补丁版）

## [2026-10-22] 2026-10-22_v1.24_mcp_progress_heartbeat_and_poll_slimming.md

- **Task 24.1**: FastMCP Context 注入零 Schema 漂移验证与 report_progress 版本能力矩阵（前置阻塞）
- **Task 24.2**: ReviewerJobSupervisor.watch() 异步观察原语与 PollSnapshot 共享契约冻结（无锁跨 await / 代际自愈 / 探针节流）
- **Task 24.3**: 非终态快照 V2 瘦身（剥离嵌套 progress，引入 elapsed_s 标量 + 三重契约守卫）
- **Task 24.4**: ProgressBridge 进度桥接器（token 嗅探 / 单调计数 / 1s 合流 / fail-open / 取消透传 / 版本降级）
- **Task 24.5**: dev_reviewer_poll 长轮询主循环重构接入与 E1.5 回归守门（零回归 / 零容量占用 / 零写盘）
- **Task 24.6**: v1.24 契约文档三同步与 IDE 端到端走查规范固化

## [2026-10-22] 2026-10-22_hermetic_asset_inventory_pure_projection.md

- **Task 1.1**: 资产清单门禁密封化重构：语义投影哈希取代文本剥离比对与测试解耦

## [2026-10-21] 2026-10-21_dev_reviewer_poll_slimming_and_prompt_surface.md

<!-- quench-prompt-surface:historical -->
- **Task 1.1**: 物理移除 `dev_reviewer_poll` 的 `raw_text` 双投影并恢复单一结构化返回契约 (Breaking Change: 彻底移除 `raw_text` 形参，统一收敛为单一返回类型 `dict[str, Any]`，补全 Google-style Args: 块并固化 40k 字符 findings 截断断言与 rules_exporter --check 只读校验)。
- **Task 1.2**: 新增 Prompt-Surface 契约门禁（P1~P5），防止 docstring / 文档示例 / IDE schema 再次漂移 (引入纯 AST 门禁 `scripts/check_prompt_surface.py`，覆盖 docstring Args: 完备性、IDE 快照参数描述长度、活文档代码块清洗、Markdown 代码块未知参数检测与历史白名单豁免纪律，并接入 `git_pre_commit_guard.py` 提交物理拦截)。

## [2026-10-21] 2026-10-21_ci_parity_and_preflight_fix.md

- **Task 1.1**: TP-3 覆盖扩张授权下沉为文件级并派生 token 投影（R1 修订）
- **Task 1.2**: Pre-flight 探测去副作用化、三态门禁定级与跨平台纯测试隔离（R2 修订）
- **Task 1.3**: Preflight Probe 健壮性补强、ENOENT 幂等清理语义、AST 门禁方法论钉扎与文档锚点闭合（1.3-R10 终审版）

## [2026-10-21] 2026-10-20_reviewer_task_revision_deadlock_and_hook_guard.md

- **Task 1.1**: 修复 Hook 任务状态误杀：header 精准提取 + 多维差分 + 入口穷举（INV-2 加固）
- **Task 1.2**: 补齐 MCP 原地修订闭环：write_task_file_guarded 受控原语 + propose(mode) + refine_spec(persist) 去幽灵

## [2026-10-20] 2026-10-19_toolchain_metadata_ssot_and_slimming.md

- **Task 1.1**: （终审修订版 · 原位替换）— 工具面常量源 + 派生快照 + 原子幂等导出
- **Task 1.2**: （终审修订版 · 原位替换）— 工具面契约单测单点收敛（AST 提取器 + 三态默认值归一化双向比对 + 删除 B5 的物理差分证明）
- **Task 1.3**: Skill 文档去形参字面量瘦身并加防漂移物理锚点
- **Task 1.4**: 规格 SSOT 参数默认值运行时锚定测试（规格 → 快照 → 运行时 三级一致性）
- **Task 1.5**: Snapshot 漂移门禁接线与跨平台字节确定性（pre-commit + gitattributes）
- **Task 1.6**: 规格 SSOT 标记块损坏容错与非合规输入阻断测试
- **Task 1.7**: 缺失哨兵跨导入路径物理单例锚定（守卫的守卫）
- **Task 1.8**: CLI 跨平台沙箱边界与文件系统异常映射加固
- **Task 1.9**: 工具链重构全链路验收、测试分级基线与资产盘点门禁

## [2026-10-19] 2026-10-19_toolchain_metadata_ssot_and_slimming.md

- （无独立任务条目或全部跳过）

## [2026-10-19] 2026-10-19_toolchain_metadata_ssot_and_slimming.md

- （无独立任务条目或全部跳过）

## [2026-10-19] 2026-10-19_toolchain_metadata_ssot_and_slimming.md

- （无独立任务条目或全部跳过）

## [2026-10-10] 2026-10-10_v1.23.1_minimal_slimming_patch.md

- **Task 23.6**: v1.23.1 极简收敛补丁：硬上限解耦、估计量定锚与退役残留清零 (Minimal Slimming Patch & Hard Limit Decoupling)
  - 解耦文档机械硬字节上限（取消 `test_doc_size_budget_ratchet` 9000B/3500B 断言并清理孤儿 `from typing import Final` 引用，反膨胀全面由审查纪律与 Git 审计链 A6 承接，留存 v1.23.1 时点基线快照：`dev-tasks-discipline.md`: 8,335 字节，`AGENTS.md`: 2,752 字节）；
  - 实证耗时估计量严格定锚 `statistics.median` 并补齐 fail-closed 边界单测验证；
  - 发现式彻底清零活跃引导、技能规则、配置模板中已退役的 `dev_reviewer_consult` 词条残留，全仓工具面统一标定为 16 个；
  - 源码实证 `_auto_reclaim_stale_leases` 在取锁前安全执行与无死锁保证。

## [2026-10-10] 2026-10-10_v1.23_step23.b_legacy_residue_retirement_and_dynamic_envelope.md

- **Task 23.4**: 历史化石资产归档、扫描器冻结基线解耦与悬空引用归零 (Legacy Residue Retirement & Scanner Decoupling)
- **Task 23.5**: Tier-2 动态性能信封单向下移收敛与双向假红防护 (Dynamic Envelope Convergence & False-Red Guards)

## [2026-10-10] 2026-10-10_v1.23_step23.a_foundation_compaction_and_fossil_decoupling.md

- **Task 23.1**: 化石门禁完全退役、自锁解锁与 v1.22 路线图归档
- **Task 23.2**: 规则文档促缩硬断言与机械性条款下沉
- **Task 23.3**: MCP 提示垫片退役与超时租约内聚回收 (17 -> 16)

## [2026-10-09] 2026-10-09_v1.22_step22.5_rebaseline_and_milestone_exit.md

- **Task 22.5**: v1.22 全量再基线收尾与里程碑退出检查 (Rebaseline & Milestone Exit Gate)

## [2026-10-09] 2026-10-09_v1.22_step22.2_dual_lease_primitives_slimming.md

- **Task 22.2**: 双 lease 独立失效域隔离与 fail-closed 契约门禁 (Dual Lease Isolation & Fail-Closed Contract Gate)

## [2026-10-09] 2026-10-09_v1.22_step22.1_emerged_vacuity_and_evidence_gate.md

- **Task 22.1**: Emerged 候选空集负向断言与证据闭合门禁 (Emerged Vacuity & Evidence Closed Gate)

## [2026-10-09] 2026-10-09_v1.22_step22.4a_tool_surface_snapshot_and_triplet_gate.md

- **Task 22.4a**: ToolSurface 快照生成与机械三元组去重证据门禁 (ToolSurface Snapshot & Mechanical Triplet Dedup Evidence Gate)

## [2026-10-09] 2026-10-09_v1.22_step22.0_evidence_consumption_and_instantiation_adjudication.md

- **Task 22.0**: v1.22 证据消费门禁与 PROVISIONAL 步骤实例化裁决 (Entry Gate & Evidence-Consumption Instantiation Adjudication)

## [2026-10-09] 2026-10-09_v1.21_step21.4_tier2_calibration_and_milestone_recertification.md

- **Task 21.4**: Tier-2 度量校准修订、跨版本预算信封与里程碑结项再认证 (TR-4 落地 · 终审定稿版)

## [2026-10-09] 2026-10-08_v1.21_step21.3_test_suite_duration_baseline_freeze_and_tier1_curation.md

- **Task 21.3**: 测试套件耗时基线冻结与 Tier-1/Tier-2 精准策展（TR-3 落地，三层阈值语义显式化 + 抗抖动方差守卫 + 测量自递归物理隔离 + 并发不变量硬门禁 H 互斥不变）［R3 架构审查终版］

## [2026-10-09] 2026-10-08_v1.21_step21.2_asset_inventory_test_unitization_and_io_deamplification.md

- **Task 21.2**: 资产扫描测试单元化隔离与 I/O 去放大（TR-2 落地，TP-2/TP-4 真仓唯一 anchor + 混合夹具，单次真仓扫描预算约束）［R4 终审放行核准版］

## [2026-10-09] 2026-10-08_v1.21_step21.1_ast_architecture_hygiene_consolidation.md

- **Task 21.1**: AST 架构卫生门禁归并（TR-1 落地，先取证后剪枝的 TP-1/TP-3 物理奇偶证明）［R4.1 终审放行版］

## [2026-10-09] 2026-10-08_v1.21_step21.0_asset_rebaseline_and_delta_report.md

- **Task 21.0**: 架构资产再基线与 v1.20→v1.21 差异报告（只读取证，落地 TP-4 与 §4.1 握手规范）

## [2026-10-07] 2026-10-07_v1.20_step10_test_tiering_and_retirement_unification.md

- **Task 1**: 测试分级执行规范与退役账本归一（落地 §1.6、pyproject 配置、conftest 集中打标与真值门禁硬加固）

## [2026-10-07] 2026-10-07_v1.20_step09c_reviewer_poll_progress_slimming.md

- **Task 1**: dev_reviewer_poll 进度桥奥卡姆削减（保留热旋修复，带外发射去机器化）

## [2026-10-07] 2026-10-07_v1.20_step09b_reviewer_poll_progress_bridge.md

- **Task 1**: dev_reviewer_poll 长轮询进度桥（MCP Progress Notification，best-effort）

## [2026-10-07] 2026-10-07_hotfix_ci_process_tree_isolation.md

- **Task 1**: CI 进程树回收跨平台隔离加固与 canary 防自杀 + 隔离性正向断言

## [2026-10-07] 2026-10-06_v1.20_step09_audit_gate_matrix_convergence.md

- **Task 1**: 审计门禁矩阵收敛（终审定稿版）：别名化 tail_window_exhausted、全局单点 effective_on_degraded、死字段退役、最严优先安全单调性与门禁契约锚定

## [2026-10-07] 2026-10-04_v1.20_step08_module_consolidation_and_shim_cleanup.md

- **Task 1**: 模块合并与垫片清理：合并 reporting 相关模块至 reporting.py，收敛双分支导入垫片与 budget_ms 废弃参数，闭环全仓零悬空引用与 daemon launch canary 门禁

## [2026-10-07] 2026-10-04_hotfix_crlf_and_gitattributes.md

- **Task 1**: 修复架构清单 CRLF 污染、落地 .gitattributes 换行契约与生成器加固

## [2026-10-07] 2026-10-03_v1.20_step07_session_log_single_domain_and_reaper_dismantle.md

- **Task 1**: Session 日志单域化与 reaper.py 拆解：原子迁移 reclaim_stale_task 至 manifest_lease，清理日志 GC 垫片与文档漂移

## [2026-10-07] 2026-10-03_v1.20_step06_workspace_lease_hardening.md

- **Task 1**: workspace_lease 单机硬化：删除探针与心跳线程，落地 TTL + generation CAS + 显式 touch 崩溃回收（Reviewer R1 修订）

## [2026-10-07] 2026-10-03_v1.20_step05_reviewer_jobs_convergence.md

- **Task 5.0**: step05 Reviewer 作业状态机收敛与模式协议剃刀化（Reviewer 修订版 R2）

## [2026-10-07] 2026-10-03_v1.20_step04_reconcile_perf_rework.md

- **Task 4.0**: step04 性能重做：工作区对账去时钟化（确定性哈希预算 + 快慢路径筛选 + mtime对抗）

## [2026-10-07] 2026-10-03_v1.20_step03_rule_doc_dedup.md

- **Task 3.0**: step03 瘦身归位：规则文档与规范去重（SSOT 单语正文 + 标题双语，含语义无损物理门禁）

## [2026-10-07] 2026-10-03_v1.20_step02_config_tolerance_and_versioning.md

- **Task 2.0**: step02 瘦身归位：配置版本门与未知键容错（修正 C-1/H-1/H-2 终局硬化版）

## [2026-10-07] 2026-10-03_v1.20_step01.1_asset_inventory_dev_tasks_isolation.md

- **Task 1.1**: step01.1 资产扫描器隔离治理与任务单噪声排除（DOC_NON_CONSUMER_PREFIXES）

## [2026-10-07] 2026-10-02_v1.20_step01_architecture_asset_inventory.md

- **Task 1.0**: v1.20 step01（修订版）：架构资产取证与消费者依赖图谱（P0，只读）

## [2026-10-02] 2026-10-02_v1.10_step03_job_record_cascade_reaper.md

- （无独立任务条目或全部跳过）

## [2026-10-02] 2026-09-30_v1.10_step01_pre_confirm_audit_gate.md

- **Task 1.1**: 引入 Pre-Confirm 审计策略门禁（AuditGatePolicy，非不变式，Tier-1 受管路径生效）〔R11 终审闭合版〕

## [2026-10-01] 2026-10-01_v1.10_step02_reviewer_supervisor_hardening.md

- **Task 1.1**: 配额裁决持久闭环：pin 生命周期、跨进程存活生产者与保护集 SSOT 统驭
- **Task 1.2**: 统一纯净异步主通路：三态判别联合契约、沙箱截断前置与全量文档 SSOT 同步

## [2026-10-01] 2026-10-01_ci_fix_reviewer_client_available.md

- **Task 1**: 修复 CI 本地端点可用性断言与状态机临时文件范围核对隔离

## [2026-10-01] 2026-10-01_fix_reviewer_observability_mock_url.md

- **Task 1**: 修复 test_reviewer_observability 模拟测试中的 base_url 与 dummy 模型名称

## [2026-10-01] 2026-10-01_retire_python311_compatibility.md

- **Task 1**: 提升 Python 最低支持基线至 3.12 并退役 3.11 语法守卫

## [2026-10-01] 2026-10-01_retire_python311_compatibility.md

- **Task 1**: 提升 Python 最低支持基线至 3.12+ 并物理退役 3.11 语法守卫与 CI 轴，彻底解放 PEP 701 语法约束

## [2026-10-01] 2026-09-30_bilingual_error_messages.md

- **Task 1.1**: 升级 project_config.py 中的错误与告警信息为双语/英文版

## [2026-10-01] 2026-09-30_remove_vendor_presets.md

- **Task 1.1**: 移除 project_config.py 中的厂商预注册表、默认模型与别名映射，实现纯声明式配置

## [2026-09-30] 2026-09-30_fix_negative_self_test_on_py311.md

- **Task 1.1**: 兼容 Python 3.11 原生解析器对负向用例 SyntaxError 的直接抛出行为

## [2026-09-30] 2026-09-30_fix_py311_fstring_backslash_ci.md

- **Task 1.1**: 修复 consultation.py f-string 反斜杠语法错误并补齐最低 Python 3.11 版本兼容守护

## [2026-09-30] 2026-09-30_v1.09_step03_multihop_need_files_guardrails.md

- **Task 3.1**: NEED-FILES 多跳护栏（数据门控 + reasoning 剥离 + 累积预算 + 400 幂等回退）

## [2026-09-30] 2026-09-30_v1.09_step02_prompt_cache_stability_gradient.md

- **Task 2.1**: PromptAssembler 四段式稳定梯度布局与架构文档路径修正

## [2026-09-30] 2026-09-30_v1.09_step01_cache_telemetry_and_rolling_retention.md

- **Task 1.1**: SSE 空闲看门狗消费者侧实施契约、可注入 Reader 接缝显式化与长流零回归护栏
- **Task 1.2**: cache_telemetry.jsonl 滚动保留生命周期与哈希非泄露
- **Task 1.3**: ReviewerBadRequestError 跨路径统一契约（stream + acomplete）与既有断言迁移

## [2026-09-30] 2026-09-24_v1.08_step03_capability_tokens_and_onboarding.md

- **Task 3.3**: 外部执行器接入规范与 SKILL.md 全面更新（主交付）
  - Authored comprehensive onboarding guide `docs/guides/external-executor-onboarding.md` covering runtime preparation, dual MCP entries configuration contract (`quench-runner` / `quench-reviewer`), stdio channel purity (INV-4), governance lifecycle (Steps 01~05), and anti-forgery defenses;
  - Added Section 6 to `plugins/quench-dev-tasks/skills/dev-tasks-workflow/SKILL.md` specifying capability isolation, dual MCP entries, and non-security boundary declaration adhering to language mirroring contract;
  - Added machine-checkable documentation contract test `test_onboarding_doc_contract.py` validating zero tool reference drift across all 17 registered MCP tools, code block syntax validity, and zero credential/private path leakage;
  - Added anti-forgery regression test `test_forgery_prevention_contract.py` asserting degraded status, `self_verification_warning`, and empty findings (`findings == ""`, INV-3) when Reviewer engine is unconfigured or homogeneous.
- **Task 3.4**: Reviewer 心跳自适应降频与前台上报通道修复
  - Replaced dead fields `mcp_context` and `stderr` in `AdaptiveHeartbeatSink` with explicit `progress_emit` callback for FastMCP progress reporting;
  - Implemented adaptive stepped backoff `_should_emit` with 5s keepalive floor and token delta gating;
  - Covered in `test_reviewer_heartbeat.py` and `test_reviewer_heartbeat_format.py`.

## [2026-09-26] 2026-09-26_v1.08_step06_fix_timeout_flaky_ci.md

- **Task 6.1**: 消除超时熔断测试的紧约束时钟断言并闭环 CI Flaky 事故档案
  - Loosened brittle wall-clock assertion `assert elapsed < 2.5` to loose guard `assert elapsed < 5.0` in `test_timeout_breaker_returns_degraded_and_keeps_partial_log`, preventing intermittent CI failures on loaded multi-tenant virtual runners;
  - Decoupled behavior correctness invariants (degraded status, timeout reason, zero fabricated findings, partial log preservation) from physical scheduling jitter;
  - Documented CI Incident `INC-20260925-02` in `docs/ci_incident_tracker_and_compatibility_guide.md` with Case 8 and defensive coding Guideline 7 (asynchronous timeout assertion guard).

## [2026-09-25] 2026-09-25_v1.08_step05_fix_posix_lease_ctypes_ci.md

- **Task 5.1**: 修复 Windows 分支单测在 POSIX 平台因 ctypes.windll 缺失引发的 AttributeError 并闭环 CI 事故档案
  - Added `create=True` to `unittest.mock.patch("ctypes.windll", ...)` in `test_windows_api_exit_code_scenarios` preventing unhandled `AttributeError` on POSIX hosts;
  - Added cross-platform anti-residue assertion `test_windll_patch_leaves_no_residue` ensuring clean tear-down of mock attributes;
  - Documented CI Incident `INC-20260925-01` in `docs/ci_incident_tracker_and_compatibility_guide.md` with Case 7 and defensive coding Guideline 6 (platform-specific attribute mocking).

## [2026-09-25] 2026-09-25_v1.08_step04_corrections.md

- **Task 4.2**: 租约可判定性与并发安全硬化（心跳 fail-stop、TTL+Fencing 夺权、touch 枚举语义与破坏性门禁）
  - Strengthened `WorkspaceLeaseGuard` heartbeat fail-stop semantics, rejecting stale generations on renewals;
  - Hardened TTL expiry check and fencing generation takeover with atomic filelock;
  - Replaced ambiguous boolean truthiness on touch with explicit `TouchOutcome` enum;
  - Added destructive pre-flight gate on lease takeovers.
- **Task 4.3**: 双源状态一致性收口：JobRecord 单一 SSOT、durable write 与终态 allowlist
  - Unified `JobRecord` as sole authoritative state representation on disk (`.agents/logs/reviewer/jobs/`);
  - Added `_durable_write_json` with fsync and cross-platform atomic rename for all job transitions;
  - Implemented automatic idempotent self-healing reconciliation from `JobRecord` to `verdicts.jsonl`;
  - Enforced `TERMINAL_RESULT_ALLOWED_FIELDS` filtering raw reasoning and CoT leaks while preserving required consultation outputs.
- **Task 4.4**: Reviewer 出口单一化与旁路调用静态强制
  - Enforced single provider network egress invariant (INV-9) with `check_no_api_bypass.py` static AST scan gate;
  - Added CLI pre-flight diagnostic entry `quorch reviewer debug` (and `quorch check --engine`);
  - Replaced ad-hoc raw API scripts with standard MCP and CLI interfaces.
- **Task 4.5**: 异步心跳格式 SSOT 贯通、Poll 紧凑信封/纯文本投射、统一纯英文展示与无效推送彻底清除
  - Implemented pure function `format_heartbeat_line` SSOT returning `[Reviewer thinking: {tokens} tokens | {elapsed_s:.1f}s]`;
  - Added `raw_text=True` <!-- quench-prompt-surface:historical --> non-terminal poll projection directly returning clean single-line strings in FastMCP text blocks;
  - Added `wait_max_s` long polling (0–25s) suspending execution until status transitions;
  - Cleaned up obsolete push channels in `AdaptiveHeartbeatSink` and aligned with Pull Model.

## [2026-09-25] 2026-09-25_v1.08_step04_async_reviewer_jobs.md

- **Task 4.0**: Reviewer Workspace 进程互斥底座与跨进程存活性判定 (Reviewer Workspace Mutex & Cross-Process Liveness)
  - Implemented `WorkspaceLeaseGuard` in `workspace_lease.py` based on atomic `filelock` and heartbeat lease metadata (`.agents/logs/reviewer/workspace.lease.json`) ensuring single active reviewer service process per workspace;
  - Decoupled heartbeat renewal into a dedicated `LeaseHeartbeatThread` daemon thread, preventing lease expiration during long synchronous reasoning turns;
  - Built cross-platform `probe_peer` liveness detection supporting POSIX `EPERM` alive handling, PID reuse nonce mismatch conservative rejection, and Windows `GetExitCodeProcess` with `STILL_ACTIVE` verification;
  - Covered full lifecycle, mutex preemption, and edge cases in `test_workspace_lease.py`.
- **Task 4.1**: Reviewer 异步长推演任务制（Submit / Poll / Cancel）与 1KB 极简白名单契约 (Reviewer Async Long-Running Jobs & 1KB Snapshot Contract)
  - Implemented `ReviewerJobSupervisor` in `reviewer_jobs.py` managing async consultation jobs (`submit`, `poll`, `cancel`) with single-writer CAS state transitions and persistent background worker tasks surviving handler scopes;
  - Enforced 1KB strict non-terminal Poll whitelist contract (`POLL_NONTERMINAL_FIELDS`: 6 fields, monotonic diff elapsed/idle seconds, bounded log_ref, zero text/reasoning leakage, raising `SnapshotContractViolation` on overflow);
  - Enforced terminal symmetric snapshot contract (`POLL_TERMINAL_FIELDS`, 40,000-character findings budget cap, and strict invariant assertion against raw CoT / reasoning keys);
  - Implemented pure function `format_progress` resolving POSIX locale hierarchy (`locale > LC_ALL > LC_MESSAGES > LANG > 'en'`) with 3-phase, 2-language mappings;
  - Upgraded `ActiveLogRegistry` in `log_naming.py` with `norm_registry_key` stripping `.1.log` rotation suffixes to pin active logs and prevent GC teardown or permission errors during in-flight runs;
  - Added `WorkspaceLeaseNotHeldError` guard on Reviewer GC entry;
  - Unified `SESSION_ID_PATTERN` SSOT to 128 characters across modules;
  - Registered FastMCP tools `dev_reviewer_submit`, `dev_reviewer_poll`, `dev_reviewer_cancel`, and refactored `dev_reviewer_consult` into a bounded thin-shell preserving 100% backward compatibility;
  - Verified all 17 mandatory assertion functions in `test_reviewer_jobs.py` and `test_snapshot_contract.py` alongside full 544-test zero-regression suite.


## [2026-09-25] 2026-09-24_v1.08_step02_lease_heartbeat_and_dual_process_cas.md

- **Task 2.1**: 隐式与显式租约心跳刷新及工作区沉浸防杀探针 (External Lease Heartbeat & Active Modifying Immersion Anti-Kill Probe)
  - Implemented high-level `touch_lease_heartbeat` and `is_workspace_actively_modifying` APIs in `manifest_lease.py`;
  - Injected immersion anti-kill probe into `reaper.py::probe_lease_health` to downgrade `STALE_SUSPECT` to `HEALTHY` when workspace files are actively modified.
- **Task 2.2**: 锁内重读 CAS (Read-Under-Lock CAS) 与双进程并发加固 (Read-Under-Lock CAS & Dual-Process Hardening)
  - Added `RetryableManifestError` and `ManifestConflictError` isolated from fatal `ManifestIntegrityError`;
  - Implemented `mutate_manifest_under_lock` generic transaction helper with re-entrancy deadlock guard, fresh-fd disk read, and underlying CAS detection;
  - Refactored `commit_lease`, `compare_and_swap`, `release_lease`, `touch_heartbeat`, and `register_proposal` through unified transaction helper.
- **Task 2.3**: 租约心跳与防杀探针失败语义、绑定校验与全量回归加固 (Heartbeat Failure Semantics & Binding Hardening)
  - Hardened `session_id ∧ holder_token ∧ generation` binding contract;
  - Added traversal path silent filtering, fail-safe conservative alive on all stat failures, max_scan truncation, and cold-start parent directory mtime fallback.
- **Task 2.4**: CAS 事务的异常安全、冲突语义与双进程测试确定性加固 (CAS Transaction Exception Safety & Deterministic Dual-Process Concurrency)
  - Verified exception safety ensuring disk state and hash are completely untouched on mutator failure;
  - Added `multiprocessing.Barrier` dual-process concurrent lease competition tests with strict single winner and zero dirty write assertions;
  - Validated same-directory temporary file placement for cross-platform atomic replacement.

## [2026-09-25] 2026-09-24_v1.08_step01_probe_and_scope_reconciliation.md

- **Task 1.1**: 客户端能力独立探针脚本与兼容性基线建立 (Client Capability Standalone Probe & Compatibility Baseline)
  - Implemented zero-dependency `probe_client_capabilities.py` script for stdio/HTTP/SSE MCP handshake probing;
  - Added baseline export with atomic tempfile replacement and circuit breaker timeout logic;
  - Documented client probe matrix and sampling breaker rules in `docs/ci_incident_tracker_and_compatibility_guide.md`.
- **Task 1.2**: 检出基线快照与工作树对账物理熔断门禁 (Checkout Baseline Snapshot & Scope Reconciliation Circuit Breaker)
  - Implemented `capture_baseline`, `load_baseline_snapshot`, and pure function `reconcile_workspace_against_whitelist` in `manifest.py`;
  - Injected physical `_verify_scope_reconciliation` check into `state_machine.py` before task completion;
  - Automated baseline snapshot capture on `dev_tasks_checkout`.
- **Task 1.3**: 跨平台工作树路径规范化与白名单子集校验 (Cross-Platform Path Normalization & Whitelist Subset Validation)
  - Added `canonicalize_path`, `comparison_key`, and `is_within_whitelist` with platform-aware case folding and recursive glob support in `path_guard.py`;
  - Built comprehensive unit test suite in `test_external_runner_scope_reconciliation.py`.

## [2026-09-24] 2026-09-24_v1.07_step02_decoupling_and_handoff.md

- **Task 2.1**: Reviewer 引擎配置厂商彻底解耦与明文密钥防御 (Reviewer Config Vendor Decoupling & Plaintext Secret Defense)
  - Decoupled `quench_stack.yaml` default provider to `"none"` with `quench_stack.sample.yaml` template;
  - Added `.agents/quench_stack.local.yaml` deep merge overlay and automated plaintext secret detection (`ConfigError`).
- **Task 2.2**: 交接卡片单一生成源抽取与 dev_tasks_export_handoff_card 工具开放 (SSOT Handoff Card & Export Tool)
  - Implemented pure function `render_handoff_card` in `handoff_card.py` with GFM alerts and collapsible task context;
  - Registered `dev_tasks_export_handoff_card` FastMCP tool (12 tools total).
- **Task 2.3**: 同模型自我验证软预警机制与审查透明度增强 (Same-Model Self-Verification Advisory Warning)
  - Added optional `runner_profile` configuration in `project_config.py` with model alias normalization;
  - Injected `reviewer_identity` and non-blocking `self_verification_warning` into consultation response.
- **Documentation Refinement & Path Consolidation**:
  - Moved `docs/architecture.md` into `docs/architecture/README.md` to eliminate file/directory path collision;
  - Cleaned up Chinese heading text in §3.2 interception diagram and established authoritative §3.4 Bilingual Task Specification Field Mappings table;
  - Synchronized pointers in `AGENTS.md`, `README.md`, `README_zh.md`, and roadmap artifacts.

## [2026-09-24] 2026-09-24_v1.07_step01_architecture_doc_integrity.md

- **Task 1.1**: 修复 docs/architecture.md 架构锚点失真与模块映射完整性 (Architecture Doc Anchor Integrity & Module Topology Sync)
- **Task 1.2**: 消除根 AGENTS.md 与 templates/AGENTS.md 孪生源漂移风险 (Twin-Source AGENTS.md Invariants Synchronization)
- **Task 1.3**: 项目官方定位术语规范化对齐（Enforcement-First 物理执法先行）(Terminology Alignment: Enforcement-First Dual-Model Governance)
  - Upgraded project tagline to **"Enforcement-First Dual-Model Governance for AI Coding Agents"** (中译："AI 编程智能体的物理执法先行双模型治理引擎");
  - Enforced dual-track subtitle: *"Physical enforcement where hooks are available; high-tension prompt discipline where they are not."* (有钩子处物理硬管控，无钩子处高张力提示词纪律);
  - Aligned `README.md`, `README_zh.md`, `AGENTS.md`, and `docs/architecture.md`.

## [2026-09-24] 2026-09-24_ci_matrix_zero_stat_and_test_isolation_fix.md

- **Task 1.1**: 修复 gc_by_filename_order 的 TOCTOU 与零 stat 契约违反，消除测试全局 os.stat 毒化

## [2026-09-24] 2026-09-24_v1.06_step04_manifest_bounds_and_compaction_contract.md

- **Task 4.1**: 清单物理边界防护修复与分代归档契约冻结 (Manifest Bounds Protection & Compaction Contract Phase 0)

## [2026-09-24] 2026-09-23_v1.06_step03_directory_physical_hardening_and_two_way_interlock.md

- **Task 3.1**: FileScopeGuard 路径规范化硬化：跨驱动器与别名逃逸前置断绝 (Path Canonicalization & Cross-Drive Symlink Escape Defense)
- **Task 3.2**: Shell 写入重定向正则拦截与工具通道安全隔离 (Shell Redirection Interception & Write Channel Isolation)
- **Task 3.3**: 任务目录后置权威对账：Git 跟踪平滑迁移与未授权旁路隔离 (Manifest Reconcile, Git-Tracked Onboarding & Bypass Isolation)

## [2026-09-24] 2026-09-23_v1.06_step02_smart_reaper_and_lease_governance.md

- **Task 2.1**: 心跳续约与 Fencing Token 租约校验注入及清单 Fail-Closed 硬化 (Heartbeat Renewal, Fencing Token Lease Verification & Fail-Closed Manifest)
- **Task 2.2**: 智能回收器核心：多维健康探针与配置扩展 (Smart Reaper Multi-Dimensional Health Probe & Policy)
- **Task 2.3**: CAS 幂等回收工具 `dev_tasks_reclaim` 与跨文件锁序仲裁闭环 (CAS Idempotent Reclaim, Cross-File Lock Order & State Machine Gate)

## [2026-09-24] 2026-09-23_v1.06_step01_observability_and_manifest.md

- **Task 1.1**: 引入行聚合落盘 Sink，修复思考流单字分行破碎与测试保真度缺口 (CoalescingTextSink & Realistic Chunk Mock)
- **Task 1.2**: 声明 MCP 上下文并重构自适应心跳为能力分发 + FILE 常驻兜底 (AdaptiveHeartbeatSink Multi-Channel Dispatch & Last-Resort FILE)
- **Task 1.3**: 拓扑自适应观测分流：ObservabilityPolicy 与最终裁决快照通道 (Adaptive Observability & VerdictAuditSink)
- **Task 1.4**: Fencing Token 租约底座与 manifest.json 权威清单 (Fencing Token Lease & Manifest SSOT)
- **Task 1.5**: Reviewer 日志命名原子分配器（YYYYMMDD_NNN_slug 格式、O_EXCL 无状态探测、溢出硬失败、零 stat 字典序 GC）

## [2026-09-24] Consultation Context Guard & Declarative Budget Relaxation (议题一)

- **Task 1.1**: 咨询上下文预算契约同步与声明式配置域校验门 (Context Budget Relaxation, Line Range Syntax & Declarative Clamping)
  - **Declarative Budget & Line Range Slicing**: Introduced `max_total_injection_chars: 40000`, `default_window_lines: 200`, and `max_lines_per_slice: 600` in `ReviewerEngineConfig` with zero vendor lock-in and domain validation (`_coerce_positive_int`, `[512, 200000]`);
  - **Syntax & Windows Path Defense**: Greedily matched `path:start-end` syntax with Windows drive letter (`C:\...`) compatibility and boundary clamping;
  - **Unicode Safe Truncation & Early Short-Circuit**: Enforced global budget cap with string character slicing (no byte tearing), dynamic overhead subtraction, and pre-I/O short-circuit;
  - **Prompt Cache Prefix Preservation**: Preserved 100% byte stability of `build_static_prefix` system prompt with pure user-turn context slice injection;
  - **L1 SSOT Synchronization**: Updated `dev_tasks_mcp_specification.md` (§1.3, §2.5, §5) to eliminate cross-session contract drifts;
  - **308+ Unit Tests**: Added 12 comprehensive unit tests in `test_consultation_context_guard.py` with 100% passing rate.

## [2026-09-23] 2026-09-23_cross_platform_path_guard.md

- **Task 1.1**: 统一跨平台路径穿透防御与路径沙箱规范化 (Unified Cross-Platform Path Guard & Workspace Confinement)

## [2026-09-23] 2026-09-21_stage5_vendor_neutrality_and_consultation.md

- **Task 1.1**: 将 DeepSeekClient 重构为厂商中立 ReviewerClient 并抽象通用推理草稿协议探针 (Vendor-Neutral ReviewerClient & Generic CoT Probe)
- **Task 1.2**: 引入 PROVIDER_PRESETS 声明式中立工厂并清除 server.py 厂商硬分支 (Declarative Provider Registry & Branch Removal)
- **Task 1.3**: 建立源码级中立性防回归扫描闸门并重构引擎既有测试为协议中立形态 (Neutrality Regression Gate)
- **Task 2.1**: 实现免任务单绑定的架构咨询原子工具 dev_reviewer_consult (Ad-Hoc Consultation Tool)
- **Task 2.2**: 硬化主模型防角色扮演红线与无引擎显式降级卡片 (Anti-Role-Playing Governance)
- **Task 2.3**: 新增 dev_reviewer_consult 全行为矩阵单测并完成 Stage 5 端到端验收 (Consultation E2E Matrix)

## [2026-09-21] 2026-09-21_model_switching_optimization.md

- **Task 1**: Milestone 0: 独立轻量验证脚本与 Thinking / Prompt Cache 探测
- **Task 2**: Milestone 1: Quench MCP 审查引擎与项目配置解耦接入
- **Task 3**: Milestone 2: 任务规约强化与智能升级工具闭环
- **Task 4**: Milestone 3: 刚性单测门禁与 CLI 终端体检集成
- **Task 5**: Milestone 4: 多层能力自适应交接协议与模型解耦 (Multi-Tier Adaptive Reviewer Handoff Protocol & Model Decoupling)
- **Task 6**: Milestone 5: 极简实时思考流落盘与环境自适应进度心跳 (Minimalist Real-time Thinking Log & Adaptive Progress Heartbeat)
- **Task 7**: Milestone 6: Draft 任务草案态与物理可行性 Lint 闸门 (Draft Task State & Physical Feasibility Lint Gate)
- **Task 8**: Milestone 7: 架构规约同步与端到端自举验证 (Documentation Sync & E2E Validation)
- **feat(optimization)**: Complete model decoupling, ReviewerClient thinking log streaming, adaptive heartbeat, and draft physical feasibility gate
  - **Model Decoupling (`ReviewerClient`)**: Pluggable multi-provider architecture supporting DeepSeek (with streaming reasoning content and Prompt Cache billing detection), OpenAI standard, Ollama local offline, IDE native subagents, and graceful manual fallback;
  - **Minimalist Real-time Thinking Log & Adaptive Heartbeat (`RotatingFileSink` / `AdaptiveHeartbeatSink`)**: Dedicated streaming logs under `.agents/logs/reviewer/` with 1024KB hard cap safe rotation and pre-write redaction across chunk boundaries; ~1.0s low-frequency MCP progress notifications with 100% clean `sys.stdout` JSON-RPC transport;
  - **Draft Task State & Physical Feasibility Lint Gate**: Segregated `📝 草案` state via `dev_tasks_status(include_drafts=False)`; `lint_task_physical_feasibility` enforces path traversal defenses, disk existence checks, overwrite hazard prevention, and pytest dry-run syntax verification; `dev_tasks_promote_draft` filelock atomic promotion;
  - **Full Test Matrix (167/167 Passing)**: 62 new high-precision unit tests, 100% green across Windows and Linux environments.

## [0.1.0] - 2026-09-13 (Initial Public Release)

### 🚀 Cross-Tool Cursor Adaptation & Lightweight CLI Suite (Stage 3)
- **Automated Cursor MCP Setup with Collision Protection**: Added `--ide {antigravity,cursor,all}` flag to `init_project.py` and `install.py`. Automatically generates and safely merges `.cursor/mcp.json` without overwriting existing user-configured MCP servers.
- **Physical Git Pre-commit Guard Hook**: Implemented zero-dependency physical interception hook `scripts/git_pre_commit_guard.py`. Added `--install-git-hook` with chained append support to `.git/hooks/pre-commit`, preventing unauthorized out-of-scope commits in non-hook environments (Cursor, Windsurf, Claude Code, vanilla Git).
- **Rules Exporter & MDC Spec Generator**: Implemented `rules_exporter.py` to distill runtime governance rules into `.cursorrules` and modern Cursor MDC format (`.cursor/rules/quench-dev-tasks.mdc`).
- **Unified Terminal CLI (`quorch`)**: Added lightweight standalone CLI `cli.py` providing `status` dashboard, `check` environment diagnostics, `init` project onboarding, and `archive` task retirement with adaptive ANSI color fallbacks.
- **Comprehensive Test Suite (105/105 Passing)**: Added 22 dedicated test cases verifying cross-tool workflows, path defenses, and CLI commands.

### 🌐 Antigravity Community Readiness & Platform Hardening (Stage 2)
- **Eliminated Hardcoded Local Paths**: Decoupled all machine paths using dynamic project root detection (`os.path.dirname(os.path.abspath(__file__))`).
- **Cross-Platform Self-Healing Installer**: Implemented `scripts/install.py` with pre-flight safety audits (file handle lock detection, Windows MAX_PATH check) and automated `--rollback` snapshot recovery.
- **Decoupled Roles & Model Neutrality**: Abstracted the Reviewer role to an environment-neutral concept, allowing developers to allocate any flagship reasoning model without hardcoding model versions.
- **Physical Lifecycle Interception (`force_ask`)**: Upgraded AntigravityAdapter decision contract from `ask` to `force_ask`, penetrating IDE permission caches to guarantee human confirmation dialogs on out-of-scope modifications.
- **Open-Source Community Assets**: Prepared bilingual documentation (`README.md`, `CONTRIBUTING.md`, `FAQ.md`), GitHub Actions CI pipeline across Ubuntu and Windows, and MPL-2.0 open-source licensing.

### 🛡️ Multi-Project Governance & Observable Hook Engine (Stage 1)
- **Hardened Session Lock Concurrency**: Standardized on UTC-aware timestamps, atomic file writes, and `filelock.FileLock` protection to prevent concurrent Markdown corruptions.
- **Dual-Track Boundary Engine**: Implemented smart multi-language unmanaged path heuristics (automatically exempting documentation, media, and build artifacts from rigid task tracking).
- **Observable Hook Logging**: Built `SafeRotatingFileHandler` (1MB × 3 rotation) with resilience against Windows multi-process permission conflicts, recording structured decision events.
- **Smooth Configuration Migration**: Implemented `schema_version: "1.0"` with non-destructive patch writing to preserve user comments during YAML upgrades.
- **Scaffolding & Health Diagnostics**: Added `init_project.py` and PowerShell launcher `quench-init.ps1` for one-command onboarding.

### 🧊 Core Architecture & MCP Foundation
- **7 FastMCP Tools**: `dev_tasks_status`, `dev_tasks_propose`, `dev_tasks_confirm`, `dev_tasks_checkout`, `dev_tasks_complete`, `dev_tasks_escalate`, `dev_tasks_archive`.
- **The Six-Core-Field Schema Validator**: Mandatory validation of `[Affected Files]`, `[Root Cause & Target]`, `[Type Contracts]`, `[Step-by-Step Instructions]`, `[Defensive & Edge Checks]`, and `[DoD Verification Commands]`.
- **Dual-Model Collaboration Paradigm**: Strategic architectural reasoning by the Reviewer model paired with agile implementation and verified DoD execution by the runner model.
