import datetime
import json
import os
import subprocess
import sys

PYTHON_EXE = sys.executable
HOOKS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hooks")
FILE_GUARD = os.path.join(HOOKS_DIR, "file_scope_guard.py")
CONTEXT_INJECTOR = os.path.join(HOOKS_DIR, "context_injector.py")


def run_hook(hook_script: str, input_dict: dict) -> dict:
    proc = subprocess.Popen(
        [PYTHON_EXE, hook_script],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )
    stdout, stderr = proc.communicate(input=json.dumps(input_dict, ensure_ascii=False))
    assert proc.returncode == 0, f"Hook failed with stderr: {stderr}"
    return json.loads(stdout)


def test_file_scope_guard_non_quench_project(tmp_path):
    # Workspace without .agents/quench_stack.yaml should silently allow
    ws_str = str(tmp_path)
    res = run_hook(FILE_GUARD, {
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "main.py")}},
        "workspacePaths": [ws_str],
    })
    assert res == {"decision": "allow"}


def test_file_scope_guard_meta_files_exempt(tmp_path):
    # Meta files like dev_tasks/*.md, CHANGELOG.md, .agents/* should be exempted
    agents_dir = tmp_path / ".agents"
    agents_dir.mkdir()
    stack_yaml = agents_dir / "quench_stack.yaml"
    stack_yaml.write_text("project_name: 'TestProj'\n", encoding="utf-8")

    ws_str = str(tmp_path)

    # 1. Dev tasks markdown file
    res1 = run_hook(FILE_GUARD, {
        "toolCall": {"name": "write_to_file", "args": {"TargetFile": str(tmp_path / "docs" / "dev_tasks" / "2026-09-11_task.md")}},
        "workspacePaths": [ws_str],
    })
    assert res1["decision"] == "allow"

    # 2. CHANGELOG.md
    res2 = run_hook(FILE_GUARD, {
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "CHANGELOG.md")}},
        "workspacePaths": [ws_str],
    })
    assert res2["decision"] == "allow"

    # 3. .agents config file
    res3 = run_hook(FILE_GUARD, {
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / ".agents" / "quench_stack.yaml")}},
        "workspacePaths": [ws_str],
    })
    assert res3["decision"] == "allow"


def test_file_scope_guard_no_active_task_triggers_ask(tmp_path):
    # When no active task and empty whitelist, modifying source code should trigger ask modal
    agents_dir = tmp_path / ".agents"
    agents_dir.mkdir()
    stack_yaml = agents_dir / "quench_stack.yaml"
    stack_yaml.write_text(
        "project_name: 'TestProj'\nfast_track_rules:\n  allow_untracked_patterns: []\n",
        encoding="utf-8",
    )
    ws_str = str(tmp_path)

    res = run_hook(FILE_GUARD, {
        "toolCall": {
            "name": "replace_file_content",
            "args": {
                "TargetFile": str(tmp_path / "src" / "main.py"),
                "Description": "Adjust core business logic",
            },
        },
        "workspacePaths": [ws_str],
    })
    assert res["decision"] == "force_ask"
    assert "未纳管代码修改确认" in res["reason"]
    assert "No Quorch task is currently in" in res["reason"]
    assert "Adjust core business logic" in res["reason"]


def test_file_scope_guard_layer1_static_whitelist(tmp_path):
    # Layer 1: files matching config whitelist should be allowed
    agents_dir = tmp_path / ".agents"
    agents_dir.mkdir()
    stack_yaml = agents_dir / "quench_stack.yaml"
    stack_yaml.write_text(
        "project_name: 'TestProj'\nfast_track_rules:\n  allow_untracked_patterns:\n    - '*.css'\n    - 'docs/**'\n",
        encoding="utf-8",
    )
    ws_str = str(tmp_path)

    # 1. Matching *.css -> allowed
    res_css = run_hook(FILE_GUARD, {
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "src" / "style.css")}},
        "workspacePaths": [ws_str],
    })
    assert res_css["decision"] == "allow"

    # 2. Matching docs/** -> allowed
    res_docs = run_hook(FILE_GUARD, {
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "docs" / "manual.txt")}},
        "workspacePaths": [ws_str],
    })
    assert res_docs["decision"] == "allow"

    # 3. Not in whitelist -> ask
    res_py = run_hook(FILE_GUARD, {
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "src" / "app.py")}},
        "workspacePaths": [ws_str],
    })
    assert res_py["decision"] == "force_ask"


def test_file_scope_guard_layer2_session_bypass(tmp_path):
    # Layer 2: session bypass in .agents/.quench_bypass.json
    agents_dir = tmp_path / ".agents"
    agents_dir.mkdir()
    stack_yaml = agents_dir / "quench_stack.yaml"
    stack_yaml.write_text(
        "project_name: 'TestProj'\nfast_track_rules:\n  allow_untracked_patterns: []\n",
        encoding="utf-8",
    )

    ws_str = str(tmp_path)

    # Create active session bypass for ui_styling
    bypass_file = agents_dir / ".quench_bypass.json"
    now = datetime.datetime.now(datetime.timezone.utc)
    exp = now + datetime.timedelta(hours=2)
    bypass_file.write_text(
        json.dumps({
            "active": True,
            "category": "ui_styling",
            "patterns": ["*.css", "*.vue"],
            "reason": "用户指令：调整按钮颜色",
            "expires_at": exp.isoformat(),
        }),
        encoding="utf-8",
    )

    # 1. .vue file matches bypass -> allowed
    res_vue = run_hook(FILE_GUARD, {
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "src" / "App.vue")}},
        "workspacePaths": [ws_str],
    })
    assert res_vue["decision"] == "allow"

    # 2. .py file doesn't match ui_styling -> ask
    res_py = run_hook(FILE_GUARD, {
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "src" / "server.py")}},
        "workspacePaths": [ws_str],
    })
    assert res_py["decision"] == "force_ask"

    # 3. Test expired bypass
    past = now - datetime.timedelta(minutes=5)
    bypass_file.write_text(
        json.dumps({
            "active": True,
            "category": "ui_styling",
            "patterns": ["*.css", "*.vue"],
            "reason": "过期测试",
            "expires_at": past.isoformat(),
        }),
        encoding="utf-8",
    )
    res_expired = run_hook(FILE_GUARD, {
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "src" / "App.vue")}},
        "workspacePaths": [ws_str],
    })
    assert res_expired["decision"] == "force_ask"


def test_file_scope_guard_with_in_progress_task(tmp_path):
    # Setup mock workspace
    agents_dir = tmp_path / ".agents"
    agents_dir.mkdir()
    stack_yaml = agents_dir / "quench_stack.yaml"
    stack_yaml.write_text(
        "project_name: 'TestProj'\ndev_tasks_dir: 'docs/dev_tasks'\n",
        encoding="utf-8",
    )

    dev_tasks = tmp_path / "docs" / "dev_tasks"
    dev_tasks.mkdir(parents=True)
    task_file = dev_tasks / "2026-09-11_test_task.md"

    md_content = """# 测试任务集

### 任务 1.1 🔨 执行中 — 核心功能开发

#### 【涉及文件】

```
[MODIFY] src/core/main.py
[NEW] src/core/helper.py
```

#### 【分步改造指引】
1. 实现核心逻辑
"""
    task_file.write_text(md_content, encoding="utf-8")

    ws_str = str(tmp_path)

    # 1. Target file in scope (matching exactly)
    res_allow1 = run_hook(FILE_GUARD, {
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "src" / "core" / "main.py")}},
        "workspacePaths": [ws_str],
    })
    assert res_allow1["decision"] == "allow"

    # 2. Target file in scope (matching relative/basename)
    res_allow2 = run_hook(FILE_GUARD, {
        "toolCall": {"name": "write_to_file", "args": {"TargetFile": "src/core/helper.py"}},
        "workspacePaths": [ws_str],
    })
    assert res_allow2["decision"] == "allow"

    # 3. Target file OUT of scope -> should ask with reason
    res_ask = run_hook(FILE_GUARD, {
        "toolCall": {
            "name": "replace_file_content",
            "args": {
                "TargetFile": str(tmp_path / "backend" / "server.py"),
                "Description": "Fixing an unhandled edge case in backend",
            },
        },
        "workspacePaths": [ws_str],
    })
    assert res_ask["decision"] == "force_ask"
    assert "范围外修改拦截" in res_ask["reason"]
    assert "Fixing an unhandled edge case in backend" in res_ask["reason"]
    assert "backend" in res_ask["reason"]


def test_context_injector(tmp_path):
    # Setup mock workspace
    agents_dir = tmp_path / ".agents"
    agents_dir.mkdir()
    stack_yaml = agents_dir / "quench_stack.yaml"
    stack_yaml.write_text(
        "project_name: 'TestProj'\ndev_tasks_dir: 'docs/dev_tasks'\n",
        encoding="utf-8",
    )

    dev_tasks = tmp_path / "docs" / "dev_tasks"
    dev_tasks.mkdir(parents=True)
    task_file = dev_tasks / "2026-09-11_test_task.md"

    md_content = """# 测试任务集

### 任务 1.1 🔨 执行中 — 核心模块开发
"""
    task_file.write_text(md_content, encoding="utf-8")
    ws_str = str(tmp_path)

    res = run_hook(CONTEXT_INJECTOR, {
        "workspacePaths": [ws_str],
    })
    assert "injectSteps" in res
    assert len(res["injectSteps"]) == 1
    msg = res["injectSteps"][0]["ephemeralMessage"]
    assert "Quorch DevTasks 上下文守卫" in msg
    assert "Task 1.1 — 核心模块开发" in msg


def test_file_scope_guard_session_lock_match_and_mismatch(tmp_path):
    # Setup mock workspace
    agents_dir = tmp_path / ".agents"
    agents_dir.mkdir()
    stack_yaml = agents_dir / "quench_stack.yaml"
    stack_yaml.write_text(
        "project_name: 'TestProj'\nfast_track_rules:\n  allow_untracked_patterns: []\n",
        encoding="utf-8",
    )
    ws_str = str(tmp_path)

    # 1. 创建绑定特定会话 session-101 的旁路配置
    bypass_file = agents_dir / ".quench_bypass.json"
    now = datetime.datetime.now(datetime.timezone.utc)
    exp = now + datetime.timedelta(hours=2)
    bypass_file.write_text(
        json.dumps({
            "active": True,
            "session_id": "session-101",
            "category": "ui_styling",
            "patterns": ["*.vue", "*.css"],
            "reason": "会话专属旁路测试",
            "expires_at": exp.isoformat(),
        }),
        encoding="utf-8",
    )

    # 2. 会话 ID 匹配（session-101）➔ 旁路生效放行
    res_matched = run_hook(FILE_GUARD, {
        "conversationId": "session-101",
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "src" / "App.vue")}},
        "workspacePaths": [ws_str],
    })
    assert res_matched["decision"] == "allow"
    assert bypass_file.exists(), "匹配的会话应保留旁路配置"

    # 3. 会话 ID 不匹配（新打开会话 session-999）➔ 物理锁判定失效，并自愈清理前一会话的旁路文件
    res_mismatched = run_hook(FILE_GUARD, {
        "conversationId": "session-999",
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "src" / "App.vue")}},
        "workspacePaths": [ws_str],
    })
    assert res_mismatched["decision"] == "force_ask"
    assert not bypass_file.exists(), "跨会话访问应触发自动清理前一会话遗留配置"


def test_file_scope_guard_dual_track_boundary_smart_exemption(tmp_path):
    # 验证非代码资产（未来路线、客户材料、模拟数据、Markdown说明）天然免受任务状态机阻断
    agents_dir = tmp_path / ".agents"
    agents_dir.mkdir()
    stack_yaml = agents_dir / "quench_stack.yaml"
    stack_yaml.write_text(
        """project_name: 'TestProj'
governance_scope:
  managed_paths:
    - 'src/**'
    - 'requirements.txt'
  unmanaged_paths:
    - 'future_roadmap/**'
    - 'docs/client_materials/**'
    - 'sample_data/**'
    - '*.md'
""",
        encoding="utf-8",
    )
    ws_str = str(tmp_path)

    # 1. 修改 future_roadmap 文档 ➔ 天然直接放行
    res_roadmap = run_hook(FILE_GUARD, {
        "toolCall": {"name": "write_to_file", "args": {"TargetFile": str(tmp_path / "future_roadmap" / "q3_plan.md")}},
        "workspacePaths": [ws_str],
    })
    assert res_roadmap["decision"] == "allow"

    # 2. 修改面向客户演示文稿 ➔ 天然直接放行
    res_client = run_hook(FILE_GUARD, {
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "docs" / "client_materials" / "pitch.md")}},
        "workspacePaths": [ws_str],
    })
    assert res_client["decision"] == "allow"

    # 3. 修改模拟样本数据 ➔ 天然直接放行
    res_sample = run_hook(FILE_GUARD, {
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "sample_data" / "plc_dump.json")}},
        "workspacePaths": [ws_str],
    })
    assert res_sample["decision"] == "allow"

    # 4. 修改受管业务代码 src/api.py ➔ 强行拦截并触发确认
    res_code = run_hook(FILE_GUARD, {
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "src" / "api.py")}},
        "workspacePaths": [ws_str],
    })
    assert res_code["decision"] == "force_ask"

    # 5. 修改高危依赖文件 requirements.txt ➔ 强行拦截并触发确认
    res_dep = run_hook(FILE_GUARD, {
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "requirements.txt")}},
        "workspacePaths": [ws_str],
    })
    assert res_dep["decision"] == "force_ask"


def test_file_scope_guard_hook_logging(tmp_path):
    agents_dir = tmp_path / ".agents"
    agents_dir.mkdir()
    stack_yaml = agents_dir / "quench_stack.yaml"
    stack_yaml.write_text("schema_version: '1.0'\nproject_name: 'HookLogProj'\n", encoding="utf-8")

    ws_str = str(tmp_path)
    res = run_hook(FILE_GUARD, {
        "toolCall": {"name": "replace_file_content", "args": {"TargetFile": str(tmp_path / "src" / "test.py")}},
        "workspacePaths": [ws_str],
    })
    assert res["decision"] == "force_ask"

    log_file = agents_dir / ".quench_hook.log"
    assert log_file.exists()
    content = log_file.read_text(encoding="utf-8")
    assert "[ASK_MODAL]" in content
    assert "target=" in content


def test_file_scope_guard_edit_file_and_write_file_with_path(tmp_path):
    """断言 file_scope_guard 支持 edit_file / write_file 使用 Path 与 toolSummary 字段。"""
    agents_dir = tmp_path / ".agents"
    agents_dir.mkdir()
    stack_yaml = agents_dir / "quench_stack.yaml"
    stack_yaml.write_text("schema_version: '1.0'\nproject_name: 'PathSummaryProj'\n", encoding="utf-8")

    ws_str = str(tmp_path)

    # 1. edit_file 未纳管文件拦截，提取 toolSummary
    res_edit = run_hook(FILE_GUARD, {
        "toolCall": {
            "name": "edit_file",
            "args": {
                "Path": str(tmp_path / "src" / "core.py"),
                "Target": "old",
                "Replacement": "new",
                "toolSummary": "Refactor core module",
            },
        },
        "workspacePaths": [ws_str],
    })
    assert res_edit["decision"] == "force_ask"
    assert "Refactor core module" in res_edit["reason"]

    # 2. write_file 未纳管文件拦截，提取 toolSummary
    res_write = run_hook(FILE_GUARD, {
        "toolCall": {
            "name": "write_file",
            "args": {
                "Path": str(tmp_path / "src" / "new_file.py"),
                "Content": "hello",
                "toolSummary": "Create brand new file",
            },
        },
        "workspacePaths": [ws_str],
    })
    assert res_write["decision"] == "force_ask"
    assert "Create brand new file" in res_write["reason"]


def test_stop_hook_circuit_breaker_and_guardrails(tmp_path):
    """断言 Stop Hook 六重护栏与单次熔断续跑行为。"""
    ws_str = str(tmp_path)
    agents_dir = tmp_path / ".agents"
    agents_dir.mkdir()
    stack_yaml = agents_dir / "quench_stack.yaml"
    stack_yaml.write_text("schema_version: '1.0'\nproject_name: 'StopHookProj'\n", encoding="utf-8")

    dev_tasks_dir = tmp_path / "docs" / "dev_tasks"
    dev_tasks_dir.mkdir(parents=True)
    task_file = dev_tasks_dir / "2026-10-31_test.md"
    task_file.write_text("""# 2026-10-31 Sample
### 任务 1.1 ⬜ 待确认 — 示例任务
#### 【涉及文件】
```
[MODIFY] src/app.py
```
""", encoding="utf-8")

    base_payload = {
        "terminationReason": "NO_TOOL_CALL",
        "fullyIdle": True,
        "conversationId": "test_conv_123",
        "lastUserInput": "continue the tasks",
        "workspacePaths": [ws_str],
    }

    # 1. 首次触发：处于连续接力（REVIEW）状态，返回 continue
    res1 = run_hook(CONTEXT_INJECTOR, base_payload)
    assert res1["decision"] == "continue"
    assert "Autopilot relay" in res1["reason"]

    # 验证登记了指纹文件
    stop_guard_file = agents_dir / ".quench_stop_guard.json"
    assert stop_guard_file.exists()
    guard_data = json.loads(stop_guard_file.read_text(encoding="utf-8"))
    assert any("test_conv_123" in k for k in guard_data.get("history", {}))

    # 2. 第二次触发（同一指纹）：单次熔断生效，返回 allow
    res2 = run_hook(CONTEXT_INJECTOR, base_payload)
    assert res2 == {"decision": "allow"}

    # 3. 护栏 2: terminationReason 非 NO_TOOL_CALL -> allow
    res_other_reason = run_hook(CONTEXT_INJECTOR, {
        **base_payload,
        "terminationReason": "MAX_TOKENS",
    })
    assert res_other_reason == {"decision": "allow"}

    # 4. 护栏 2: fullyIdle 为 False -> allow
    res_not_idle = run_hook(CONTEXT_INJECTOR, {
        **base_payload,
        "fullyIdle": False,
    })
    assert res_not_idle == {"decision": "allow"}

    # 5. 护栏 3: 子代理会话包含 [QUENCH-DISPATCH: -> allow
    res_subagent = run_hook(CONTEXT_INJECTOR, {
        **base_payload,
        "lastUserInput": "[QUENCH-DISPATCH: RUNNER] Please implement task 1.1",
    })
    assert res_subagent == {"decision": "allow"}


def test_file_scope_guard_agent_brain_artifact_exempt_with_and_without_active_task(tmp_path):
    """断言跨盘符/工作区外 Agent brain/<conv-id>/ 制品在无活跃任务（情形 B）和有活跃任务（情形 A）下均免拦截放行，且路径回溯逃逸被拦截。"""
    ws = tmp_path / "ws"
    ws.mkdir()
    ws_str = str(ws)
    agents_dir = ws / ".agents"
    agents_dir.mkdir()
    stack_yaml = agents_dir / "quench_stack.yaml"
    stack_yaml.write_text(
        "project_name: 'TestProj'\ndev_tasks_dir: 'docs/dev_tasks'\nfast_track_rules:\n  allow_untracked_patterns: []\n",
        encoding="utf-8",
    )

    external_base = tmp_path / "external"
    brain_dir = external_base / "app_data" / "brain" / "2e8912e4-f711-4ded-8a2e-a521e1ac1156"
    external_brain_walkthrough = str(brain_dir / "walkthrough.md")
    external_brain_plan = str(brain_dir / "implementation_plan.md")
    external_brain_scratch = str(brain_dir / "scratch" / "test_script.py")

    # Case 1: No active task (Case B) with empty allow_untracked_patterns
    res_walkthrough_write = run_hook(FILE_GUARD, {
        "toolCall": {
            "name": "write_file",
            "args": {
                "Path": external_brain_walkthrough,
                "Content": "# Walkthrough\n",
            },
        },
        "workspacePaths": [ws_str],
    })
    assert res_walkthrough_write["decision"] == "allow"

    res_walkthrough_edit = run_hook(FILE_GUARD, {
        "toolCall": {
            "name": "edit_file",
            "args": {
                "Path": external_brain_walkthrough,
                "Target": "# Walkthrough",
                "Replacement": "# Updated Walkthrough",
            },
        },
        "workspacePaths": [ws_str],
    })
    assert res_walkthrough_edit["decision"] == "allow"

    res_scratch_write = run_hook(FILE_GUARD, {
        "toolCall": {
            "name": "write_file",
            "args": {
                "Path": external_brain_scratch,
                "Content": "print('scratch')\n",
            },
        },
        "workspacePaths": [ws_str],
    })
    assert res_scratch_write["decision"] == "allow"

    # Case 2: Active task 1.1 in progress touching only src/core/main.py (Case A)
    dev_tasks = ws / "docs" / "dev_tasks"
    dev_tasks.mkdir(parents=True)
    task_file = dev_tasks / "2026-11-21_test_task.md"
    task_file.write_text(
        """# 测试任务集

### 任务 1.1 🔨 执行中 — 核心功能开发

#### 【涉及文件】
```
[MODIFY] src/core/main.py
```
""",
        encoding="utf-8",
    )

    res_plan_active = run_hook(FILE_GUARD, {
        "toolCall": {
            "name": "write_file",
            "args": {
                "Path": external_brain_plan,
                "Content": "# Implementation Plan\n",
            },
        },
        "workspacePaths": [ws_str],
    })
    assert res_plan_active["decision"] == "allow"

    # Non-brain external file must still trigger force_ask
    res_other_repo = run_hook(FILE_GUARD, {
        "toolCall": {
            "name": "write_file",
            "args": {
                "Path": str(external_base / "other_repo" / "README.md"),
                "Content": "# Unauthorized external edit\n",
            },
        },
        "workspacePaths": [ws_str],
    })
    assert res_other_repo["decision"] == "force_ask"

    # Traversal escape out of brain directory must still trigger force_ask
    res_traversal_escape = run_hook(FILE_GUARD, {
        "toolCall": {
            "name": "write_file",
            "args": {
                "Path": os.path.join(
                    str(external_base),
                    "app_data",
                    "brain",
                    "conv-id",
                    "..",
                    "..",
                    "other_repo",
                    "notes.md",
                ),
                "Content": "# Escaped brain dir\n",
            },
        },
        "workspacePaths": [ws_str],
    })
    assert res_traversal_escape["decision"] == "force_ask"

    # Windows-only cross-drive check (e.g. workspace on D:, target on Z:)
    if os.name == "nt":
        ws_drive = os.path.splitdrive(ws_str)[0].upper()
        alt_drive = "Z:" if ws_drive != "Z:" else "Y:"

        res_cross_drive_brain = run_hook(FILE_GUARD, {
            "toolCall": {
                "name": "write_file",
                "args": {
                    "Path": f"{alt_drive}/Users/user/app_data/brain/2e8912e4-f711-4ded-8a2e-a521e1ac1156/walkthrough.md",
                    "Content": "# Cross-drive brain walkthrough\n",
                },
            },
            "workspacePaths": [ws_str],
        })
        assert res_cross_drive_brain["decision"] == "allow"

        res_cross_drive_other = run_hook(FILE_GUARD, {
            "toolCall": {
                "name": "write_file",
                "args": {
                    "Path": f"{alt_drive}/Users/user/other_repo/README.md",
                    "Content": "# Unauthorized cross-drive edit\n",
                },
            },
            "workspacePaths": [ws_str],
        })
        assert res_cross_drive_other["decision"] == "force_ask"




