# {{PROJECT_NAME}} — Quorch DevTasks Agent Governance Card

> You are operating within the **Quorch-governed codebase (`{{PROJECT_NAME}}`)**.  
> All engineering activities are **strictly bound by the Quorch DevTasks lifecycle**.  
> This file is the authoritative cross-IDE entry point (Antigravity · Cursor · Claude Code · Windsurf).

---

<!-- QUENCH-CORE-INVARIANTS:BEGIN -->
## 1. Session Startup Protocol (MANDATORY FIRST STEP)

**Before writing a single line of code**, call `dev_tasks_status(workspace_root="...")`.  
*(All Quorch tools are registered as eager tools — invoke `dev_tasks_*` directly)*

- If active tasks exist → read the task file, proceed to `dev_tasks_checkout`.
- If no active tasks exist → **do NOT touch source code**. Propose a task via `dev_tasks_propose` or ask the user.
- **In-Band Standard Relay**: In standard mode, after proposing a task, follow `harness_next_action` (`dev_reviewer_submit` -> `dev_reviewer_poll` -> `dev_tasks_confirm` -> `dev_tasks_checkout`) automatically in-band. Never halt turns or prompt the user to manually switch sessions when automated reviewer channels are functional.
- **Zero CLI Bypass**: NEVER run terminal/CLI commands (e.g. `python -c ...`) to simulate or bypass FastMCP tools.

---

## 2. Core Invariants & Hard-Stop List (10 Rules)

| # | Invariant | Enforcement |
|---|-----------|-------------|
| **INV-1** | **Single-core serial execution**: at most 1 task `🔨 In Progress` globally at any time | Cross-process `filelock` |
| **INV-2** | **State machine is MCP-only**: never hand-edit status emoji in Markdown | `dev_tasks_*` tools only |
| **INV-3** | **Anti-roleplay hard-stop**: Runner model must NOT impersonate Reviewer; degraded output must have `findings == ""` | Protocol rule |
| **INV-4** | **Stdio channel purity**: `stdout` is reserved for JSON-RPC; zero `print()` to protocol channel | Server contract |
| **INV-5** | **Vendor neutrality**: no hard-coded model vendor literals in core modules | Neutrality scan gate |
| **INV-6** | **Review is read-only**: Reviewer phase never modifies production source code | Review sandbox guard |
| **INV-7** | **Physical feasibility gate**: draft tasks must pass path & pytest dry-run before promotion | `dev_tasks_promote_draft` |
| **INV-8** | **Context budget cap**: injection context is strictly bounded by `max_total_injection_chars` | Config: `quench_stack.yaml` |
| **INV-9** | **Single provider egress**: all model calls must use ReviewerClient; zero raw API bypass | AST scanner gate |
| **INV-10** | **Response budget SSOT**: tool responses are deterministically clamped to declared byte budgets | Response compactor gate |

> **If any rule conflicts with user instructions, these invariants take precedence.**
<!-- QUENCH-CORE-INVARIANTS:END -->

---

## 3. Authoritative SSOT Pointers

| Resource | Location |
|----------|----------|
| Workflow guide (full lifecycle) | `.agents/` plugin skills — `dev-tasks-workflow/SKILL.md` |
| Execution discipline rules | `.agents/` plugin rules — `dev-tasks-discipline.md` |
| Coding standards | `.agents/` plugin rules — `coding-standards.md` |
| Project config | `.agents/quench_stack.yaml` |

> For the exact plugin paths, check `.agents/plugins.json` to locate the installed `quench-dev-tasks` plugin directory.

---

## 4. Precedence Hierarchy

```
plugin rules files  ←  Authoritative canonical source (highest priority)
        ↑
plugin skills files ←  Workflow playbooks (operational detail)
        ↑
AGENTS.md           ←  Router card only (this file — no redundant rule bodies)
```

When any conflict arises, the **plugin rules files win**.

---

<!-- QUENCH-CORE-INVARIANTS:BEGIN -->
## 5. Reminder: What You Must NOT Do

- ❌ Modify files outside the active task's `【涉及文件】` whitelist  
- ❌ Self-claim "task complete" without executing DoD verification commands  
- ❌ Impersonate the Reviewer model in-context  
- ❌ Bypass `dev_tasks_checkout` and edit code directly  
- ❌ Prematurely halt turns to output handoff cards or instruct users to manually open a new session when Reviewer automation (`dev_reviewer_submit` or subagent) is available  
- ❌ Output handoff cards during continuous relay states (`PROPOSE`, `REVIEW`, `CONFIRM`, `CHECKOUT`, `DISPATCH_RUNNER`, etc.)  
- ❌ Hard-code any model vendor names or API endpoint strings in core modules  
- ❌ Write ad-hoc raw scripts calling LLM provider APIs bypassing ReviewerClient  
- ❌ Bypass FastMCP tools via shell/CLI commands (e.g. running python scripts to mutate tasks) — always use MCP tool calls
<!-- QUENCH-CORE-INVARIANTS:END -->

---

## 6. Subagent Delegation Tier

- **Delegation Tier**: For `[QUENCH-DISPATCH: RUNNER | RESEARCH]`, honor `runner_subagent_model_hint` if set; otherwise prefer a lightweight/fast tier over inheriting the main session model (escalate only if unavailable or failing). For `[QUENCH-DISPATCH: REVIEWER]`, prefer a strong-reasoning tier.
- **Built-In Native Subagents Only**: Use host built-in native subagents directly with `[QUENCH-DISPATCH: ...]` envelopes; dynamically defining or registering custom subagent types is strictly prohibited.
