import json
import os
import shutil
import tempfile
import pytest
import yaml

import server
from server import (
    dev_tasks_status,
    dev_tasks_propose,
    dev_tasks_confirm,
    dev_tasks_checkout,
    dev_tasks_complete,
    dev_tasks_escalate,
    dev_tasks_archive,
    dev_tasks_set_bypass,
    dev_tasks_export_handoff_card,
)
from tool_surface_constants import CHECKOUT_REASON_CODES

@pytest.fixture
def mock_workspace():
    temp_dir = tempfile.mkdtemp(prefix="quench_test_ws_")
    agents_dir = os.path.join(temp_dir, ".agents")
    os.makedirs(agents_dir, exist_ok=True)

    config_data = {
        "project_name": "MockProject",
        "dev_tasks_dir": "docs/dev_tasks",
        "archive_dir": "docs/dev_tasks/archive",
        "changelog_path": "CHANGELOG.md",
        "test_dir": "tests",
        "test_runner": "pytest",
    }
    with open(os.path.join(agents_dir, "quench_stack.yaml"), "w", encoding="utf-8") as f:
        yaml.safe_dump(config_data, f)

    yield temp_dir
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir, ignore_errors=True)


def test_full_tool_workflow(mock_workspace):
    ws = mock_workspace

    # 1. 初始状态检查
    st_compact = dev_tasks_status(ws)
    assert st_compact["project_name"] == "MockProject"
    assert len(st_compact["files"]) == 0

    st = dev_tasks_status(ws, verbosity="full")
    assert st["project_name"] == "MockProject"
    assert len(st["files"]) == 0
    assert "governance_scope" in st

    # 2. 提出任务 propose
    sample_tasks = [
        {
            "id": "1.1",
            "title": "任务一",
            "affected_files": ["[MODIFY] src/app.py"],
            "root_cause_and_goal": "根因目标清晰。",
            "type_contracts": "无",
            "steps": ["1. 第一步", "2. 第二步"],
            "defensive_checks": ["- 边界检查"],
            "dod_commands": ["pytest"],
        },
        {
            "id": "1.2",
            "title": "任务二",
            "affected_files": ["[NEW] src/util.py"],
            "root_cause_and_goal": "新增工具类。",
            "type_contracts": "无",
            "steps": ["1. 编写类", "2. 测试"],
            "defensive_checks": ["无"],
            "dod_commands": ["pytest"],
        },
    ]
    prop = dev_tasks_propose(ws, "2026-09-11_feature_test.md", sample_tasks)
    assert prop["created"] is True
    assert prop["created_count"] == 2

    # 3. 再次查看状态
    st2 = dev_tasks_status(ws)
    assert len(st2["files"]) == 1
    assert st2["files"][0]["total_tasks"] == 2

    # 4. 确认任务 confirm
    conf = dev_tasks_confirm(ws, "2026-09-11_feature_test.md", ["1.1", "1.2"], action="confirm")
    assert len(conf["updated"]) == 2
    assert conf["updated"][0]["new_status"] == "✅ 已确认"

    # 5. 检出任务 checkout
    chk = dev_tasks_checkout(ws)
    assert chk["task_id"] == "1.1"
    assert chk["status"] == "🔨 执行中"

    # 6. 模拟 escalate
    esc = dev_tasks_escalate(ws, "2026-09-11_feature_test.md", "1.1", "死锁难题需架构模型深度审视")
    assert esc["status"] == "escalated"
    assert esc["suggested_subagent"] == "host_native_reviewer"

    # 7. 完成任务 complete
    comp = dev_tasks_complete(ws, "2026-09-11_feature_test.md", "1.1", dod_output="All tests passed")
    assert comp["status"] == "completed"

    # 将 1.2 也标记为 skip 或 complete
    conf_skip = dev_tasks_confirm(ws, "2026-09-11_feature_test.md", ["1.2"], action="skip")
    assert conf_skip["updated"][0]["new_status"] == "⏭️ 跳过"

    # 8. 归档 archive
    arch = dev_tasks_archive(ws, "2026-09-11_feature_test.md")
    assert arch["archived"] is True
    assert os.path.exists(arch["archive_path"])
    assert arch["changelog_updated"] is True

    # 验证 CHANGELOG 内容
    changelog_file = os.path.join(ws, "CHANGELOG.md")
    assert os.path.isfile(changelog_file)
    with open(changelog_file, "r", encoding="utf-8") as f:
        cl_text = f.read()
    assert "2026-09-11_feature_test.md" in cl_text
    assert "任务一" in cl_text


def test_batch_and_rework_workflow(mock_workspace):
    ws = mock_workspace
    tasks = [
        {
            "id": "1",
            "title": "批次一任务",
            "affected_files": ["[MODIFY] a.py"],
            "root_cause_and_goal": "目标明确。",
            "type_contracts": "无",
            "steps": ["1. 修改"],
            "defensive_checks": ["无"],
            "dod_commands": ["pytest"],
        },
        {
            "id": "2",
            "title": "需要架构审查返工的任务",
            "affected_files": ["[MODIFY] b.py"],
            "root_cause_and_goal": "需要深度架构梳理。",
            "type_contracts": "无",
            "steps": ["1. 梳理"],
            "defensive_checks": ["无"],
            "dod_commands": ["pytest"],
        },
        {
            "id": "3",
            "title": "待确认的第二批任务",
            "affected_files": ["[MODIFY] c.py"],
            "root_cause_and_goal": "后续开发。",
            "type_contracts": "无",
            "steps": ["1. 待定"],
            "defensive_checks": ["无"],
            "dod_commands": ["pytest"],
        },
    ]
    dev_tasks_propose(ws, "batch_test.md", tasks)

    # 1. 仅分批确认任务 1
    dev_tasks_confirm(ws, "batch_test.md", ["1"], action="confirm")
    # 将任务 2 明确打上需返工标签
    dev_tasks_confirm(ws, "batch_test.md", ["2"], action="rework")

    # 2. 检查 status 包含 batches
    st = dev_tasks_status(ws)
    b = st["files"][0]["batches"]
    assert b["confirmed_queue"] == ["1"]
    assert b["rework_queue"] == ["2"]
    assert b["pending_queue"] == ["3"]

    # 3. 定向检出任务 1
    chk1 = dev_tasks_checkout(ws, task_id="1")
    assert chk1["task_id"] == "1"
    assert chk1["status"] == "🔨 执行中"

    # 尝试定向检出需返工的任务 2，应被安全阻断
    chk2 = dev_tasks_checkout(ws, task_id="2")
    assert "error" in chk2
    assert "需返工" in chk2["error"]

    # 4. 完成任务 1
    dev_tasks_complete(ws, "batch_test.md", "1", dod_output="ok")

    # 5. 此时已确认队列为空，自动领单应安全检测到 batch_finished 并提示交接
    chk_next = dev_tasks_checkout(ws)
    assert chk_next["task_id"] is None
    assert chk_next["batch_finished"] is True
    assert chk_next["has_rework_tasks"] is True
    assert chk_next["has_pending_tasks"] is True
    assert chk_next["handoff_recommended"] is True
    assert chk_next["reason_code"] == "REWORK_REQUIRED"
    assert chk_next["reason_code"] in CHECKOUT_REASON_CODES


def test_dev_tasks_set_bypass_and_anti_abuse(mock_workspace):
    ws = mock_workspace

    # 1. 纪律反滥用拦截：未传 user_authorized=True 时必须阻断
    res_abuse = dev_tasks_set_bypass(
        ws,
        action="enable",
        category="ui_styling",
        reason="Agent 想私自跳过流程",
        user_authorized=False,
    )
    assert res_abuse["success"] is False
    assert "纪律红线拦截" in res_abuse["error"]
    assert "[Quorch Anti-Abuse Guard Intercept]" in res_abuse["error"]
    assert "【Quorch 纪律红线拦截】" in res_abuse["error"]

    # 2. 理由为空或过短时必须阻断
    res_short = dev_tasks_set_bypass(
        ws,
        action="enable",
        category="ui_styling",
        reason="短",
        user_authorized=True,
    )
    assert res_short["success"] is False
    assert "参数校验失败" in res_short["error"]

    # 3. 正常开启 ui_styling 旁路（附带物理会话锁 session_id）
    res_ok = dev_tasks_set_bypass(
        ws,
        action="enable",
        category="ui_styling",
        reason="用户指示：微调前端表格内边距与表头颜色",
        user_authorized=True,
        duration_hours=2,
        session_id="conv-session-xyz",
    )
    assert res_ok["success"] is True
    assert res_ok["status"] == "enabled"
    assert "*.vue" in res_ok["patterns"]

    # 4. status 工具应透明公示旁路状态与物理会话锁，绝不静默
    st = dev_tasks_status(ws)
    assert st["session_bypass"] is not None
    assert st["session_bypass"]["active"] is True
    assert st["session_bypass"]["session_id"] == "conv-session-xyz"
    assert st["session_bypass"]["category"] == "ui_styling"
    assert "微调前端表格" in st["session_bypass"]["reason"]

    # 5. 支持 custom 类别
    res_custom = dev_tasks_set_bypass(
        ws,
        action="enable",
        category="custom",
        custom_patterns=["*.config.js", "vite.config.ts"],
        reason="用户指示：更新打包脚本配置",
        user_authorized=True,
    )
    assert res_custom["success"] is True
    assert res_custom["patterns"] == ["*.config.js", "vite.config.ts"]

    # 6. 关闭并清理旁路
    res_dis = dev_tasks_set_bypass(ws, action="disable")
    assert res_dis["success"] is True
    assert res_dis["status"] == "disabled"

    # status 检查确认旁路已清除
    st2 = dev_tasks_status(ws)
    assert st2["session_bypass"] is None


def test_dev_tasks_set_bypass_sanitization_and_utc(mock_workspace):
    ws = mock_workspace

    # 1. 尝试传入非法 session_id (含路径遍历/特殊字符)
    res_bad = dev_tasks_set_bypass(
        ws,
        action="enable",
        category="docs",
        session_id="../../malicious/path",
        reason="测试非法路径",
        user_authorized=True,
    )
    assert res_bad["success"] is False
    assert "非法的 session_id 格式" in res_bad["error"]

    # 2. 尝试传入超长 session_id (> 128 字符)
    res_overlong = dev_tasks_set_bypass(
        ws,
        action="enable",
        category="docs",
        session_id="a" * 150,
        reason="测试超长 session_id",
        user_authorized=True,
    )
    assert res_overlong["success"] is False
    assert "非法的 session_id 格式" in res_overlong["error"]

    # 3. 正常合规 UUID/十六进制 session_id
    res_ok = dev_tasks_set_bypass(
        ws,
        action="enable",
        category="docs",
        session_id="4b138e9a-d661-4e38-b0ff-dfe8f07cb4ee",
        reason="合规会话 ID 测试",
        user_authorized=True,
    )
    assert res_ok["success"] is True

    # 4. 超长 reason 截断至 500 字符
    long_reason = "理由前缀: " + ("x" * 600)
    res_trunc = dev_tasks_set_bypass(
        ws,
        action="enable",
        category="docs",
        session_id="valid-id-1",
        reason=long_reason,
        user_authorized=True,
    )
    assert res_trunc["success"] is True
    assert "超出 500 字符" in res_trunc["message"]
    # 检查 bypass 文件中确为 500 字符
    bypass_file = os.path.join(ws, ".agents", ".quench_bypass.json")
    with open(bypass_file, "r", encoding="utf-8") as f:
        bdata = json.load(f)
    assert len(bdata["reason"]) == 500


def test_dev_tasks_export_handoff_card_workflow(mock_workspace):
    """验证 dev_tasks_export_handoff_card 在真实任务单流程下的导出能力"""
    ws = mock_workspace
    sample_tasks = [
        {
            "id": "1.1",
            "title": "测试导出卡片任务",
            "affected_files": ["[MODIFY] src/app.py"],
            "root_cause_and_goal": "解决架构边界问题。",
            "type_contracts": "def run() -> None: pass",
            "steps": ["1. 改造", "2. 测试"],
            "defensive_checks": ["无"],
            "dod_commands": ["pytest"],
        }
    ]
    dev_tasks_propose(ws, "export_card_test.md", sample_tasks)

    # 1. 导出轻量卡片 (include_context=False)
    res_light = dev_tasks_export_handoff_card(ws, "1.1", include_context=False)
    assert res_light["status"] == "exported"
    assert res_light["task_id"] == "1.1"
    assert "> [!IMPORTANT]" in res_light["handoff_card"]
    assert "<details>" not in res_light["handoff_card"]

    # 2. 导出完整折叠卡片 (include_context=True)
    res_full = dev_tasks_export_handoff_card(ws, "1.1", include_context=True)
    assert res_full["status"] == "exported"
    assert "<details>" in res_full["handoff_card"]
    assert "【涉及文件】" in res_full["handoff_card"]
    assert "src/app.py" in res_full["handoff_card"]

    # 3. 不存在的任务 ID 返回结构化错误
    res_err = dev_tasks_export_handoff_card(ws, "99.99")
    assert res_err["status"] == "not_found"
    assert "error" in res_err


def test_registered_tools_count_and_list():
    """断言 FastMCP 实例注册的工具清单及总数（包含新增的 dev_tasks_export_handoff_card）"""
    import asyncio
    import server

    tools = asyncio.run(server.mcp.list_tools())
    tool_names = [t.name for t in tools]
    assert "dev_tasks_export_handoff_card" in tool_names

    # 验证全部预期核心工具均在注册列表中
    expected_tools = [
        "dev_tasks_status",
        "dev_tasks_propose",
        "dev_tasks_confirm",
        "dev_tasks_checkout",
        "dev_tasks_complete",
        "dev_tasks_heartbeat",
        "dev_tasks_reclaim",
        "dev_tasks_promote_draft",
        "dev_tasks_refine_spec",
        "dev_tasks_escalate",
        "dev_tasks_archive",
        "dev_tasks_set_bypass",
        "dev_tasks_export_handoff_card",
        "dev_reviewer_submit",
        "dev_reviewer_poll",
        "dev_reviewer_cancel",
    ]
    for exp in expected_tools:
        assert exp in tool_names, f"Missing registered tool: {exp}"

    # 核心 dev_tasks_* 前缀工具总数
    dev_task_tools = [t for t in tool_names if t.startswith("dev_tasks_")]
    assert len(dev_task_tools) >= 12
    assert len(tools) == 16


def test_reviewer_tools_signature_defaults_and_contracts():
    """断言 dev_reviewer_submit 默认 mode='evaluate'，dev_reviewer_poll 已移除 raw_text 并默认 wait_max_s=0。"""
    import inspect
    sig_submit = inspect.signature(server.dev_reviewer_submit)
    assert sig_submit.parameters["mode"].default == "evaluate"

    fn_poll = getattr(server.dev_reviewer_poll, "fn", server.dev_reviewer_poll)
    sig_poll = inspect.signature(fn_poll)
    assert "raw_text" not in sig_poll.parameters
    assert sig_poll.parameters["wait_max_s"].default == 0


@pytest.mark.anyio
async def test_dev_reviewer_poll_terminal_direct_output_and_dict(tmp_path):
    """断言 dev_reviewer_poll 恒定返回契约 dict，显式传入 raw_text=True 被底层函数拒绝抛出 TypeError。"""
    from reviewer_jobs import ReviewerJobSupervisor, JobState, _durable_write_json, POLL_TERMINAL_FIELDS

    ws = str(tmp_path)
    supervisor = ReviewerJobSupervisor.for_workspace(ws)
    rec = supervisor.submit({"query": "q", "session_id": "poll_tool_test"})

    # 1. 非终态返回 6 字段字典（防止大卡片展开）
    non_term_dict = await server.dev_reviewer_poll(
        workspace_root=ws,
        job_id=rec.job_id,
        session_id="poll_tool_test",
    )
    assert isinstance(non_term_dict, dict)
    assert non_term_dict["state"] == "QUEUED"

    # 2. 物理断言：锚定在 dev_reviewer_poll.fn 上传入未知参数 raw_text=True 抛出 TypeError
    fn_poll = getattr(server.dev_reviewer_poll, "fn", server.dev_reviewer_poll)
    with pytest.raises(TypeError) as excinfo:
        await fn_poll(
            workspace_root=ws,
            job_id=rec.job_id,
            session_id="poll_tool_test",
            raw_text=True,  # type: ignore
        )
    err_msg = str(excinfo.value)
    assert "raw_text" in err_msg or "unexpected keyword argument" in err_msg
    assert "'FunctionTool' object is not callable" not in err_msg

    # 3. 终态 COMPLETED: 严格返回完整结构化字典，且绝无 reasoning 泄露
    res_path = supervisor._get_result_path(rec.session_id, rec.job_id)
    _durable_write_json(res_path, {"verdict": "PASS", "findings": "### Strategic Finding\n- All good.", "usage": {"total_tokens": 120}})
    supervisor._cas_transition(
        rec.session_id,
        rec.job_id,
        JobState.QUEUED,
        JobState.COMPLETED,
        updates={"result_ref": str(res_path)},
    )

    term_res_dict = await server.dev_reviewer_poll(
        workspace_root=ws,
        job_id=rec.job_id,
        session_id="poll_tool_test",
    )
    assert isinstance(term_res_dict, dict)
    assert set(term_res_dict.keys()) == POLL_TERMINAL_FIELDS
    assert term_res_dict["state"] == "COMPLETED"
    assert "reasoning" not in term_res_dict["result"]
    assert "raw_reasoning" not in term_res_dict["result"]
    assert term_res_dict["result"]["verdict"] == "PASS"
    assert term_res_dict["result"]["findings"] == "### Strategic Finding\n- All good."


@pytest.mark.anyio
async def test_reviewer_poll_schema_unchanged():
    """断言 dev_reviewer_poll 参数 schema 中 raw_text 已移除，其余属性完备 (K1 / B4)。"""
    tool = await server.mcp.get_tool("dev_reviewer_poll")
    assert tool is not None
    params = tool.parameters
    assert params["type"] == "object"
    assert params["additionalProperties"] is False
    assert "ctx" not in params["properties"]
    assert set(params["properties"].keys()) == {
        "workspace_root",
        "job_id",
        "session_id",
        "wait_max_s",
    }
    assert params["properties"]["wait_max_s"]["default"] == 0
    assert "raw_text" not in params["properties"]
    assert params["required"] == ["workspace_root", "job_id", "session_id"]


@pytest.mark.anyio
async def test_reviewer_poll_positional_compat(tmp_path):
    """断言位置参数调用 (ws, jid, sid, 0) 正确绑定 wait_max_s，不被 ctx 劫持 (B1)。"""
    from reviewer_jobs import ReviewerJobSupervisor
    ws = str(tmp_path)
    supervisor = ReviewerJobSupervisor.for_workspace(ws)
    rec = supervisor.submit({"query": "q", "session_id": "pos_test"})

    # wait_max_s=0 作为第 4 个位置参数
    res = await server.dev_reviewer_poll(ws, rec.job_id, "pos_test", 0)
    assert isinstance(res, dict)
    assert res["state"] == "QUEUED"


@pytest.mark.anyio
async def test_reviewer_poll_dirty_wait_max_s(tmp_path):
    """断言非法 wait_max_s 安全规整或返回结构化 error dict，绝无未捕获异常 (E9)。"""
    ws = str(tmp_path)
    # 1. 非法字符串
    res_bad = await server.dev_reviewer_poll(ws, "job_123", "sid", wait_max_s="not_a_number")  # type: ignore
    assert isinstance(res_bad, dict)
    assert res_bad["status"] == "error"
    assert "must be an integer" in res_bad["error"]

    # 2. None 安全规整为 0
    from reviewer_jobs import ReviewerJobSupervisor
    supervisor = ReviewerJobSupervisor.for_workspace(ws)
    rec = supervisor.submit({"query": "q", "session_id": "none_test"})
    res_none = await server.dev_reviewer_poll(ws, rec.job_id, "none_test", wait_max_s=None)  # type: ignore
    assert isinstance(res_none, dict)
    assert res_none["state"] == "QUEUED"


def test_checkout_auto_reclaims_stale_lease(tmp_path):
    """断言 dev_tasks_checkout 在领单前自动识别并内聚回收超时僵尸租约，且 generation CAS 递增防 ABA。"""
    import time
    ws = tmp_path / "ws"
    ws.mkdir()
    agents_dir = ws / ".agents"
    agents_dir.mkdir()
    (agents_dir / ".quorch").mkdir()

    import yaml
    config_data = {
        "project_name": "CheckoutAutoReclaimTest",
        "dev_tasks_dir": "docs/dev_tasks",
        "archive_dir": "docs/dev_tasks/archive",
        "changelog_path": "CHANGELOG.md",
        "test_dir": "tests",
        "test_runner": "pytest",
        "reaper_policy": {
            "heartbeat_silence_threshold_seconds": 900,
            "affected_files_mtime_threshold_seconds": 600,
        },
    }
    with open(agents_dir / "quench_stack.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(config_data, f)

    tasks_dir = ws / "docs" / "dev_tasks"
    tasks_dir.mkdir(parents=True)
    task_file = tasks_dir / "2026-10-10_auto_reclaim.md"
    content = """# Spec

### 任务 1.1 🔨 执行中 — 超时待回收任务
#### 【涉及文件】
```
[MODIFY] src/app.py
```
#### 【缺陷根因与修改目标】
测试 checkout 内聚自动回收
#### 【目标签名与类型契约】
无
#### 【分步改造指引】
无
#### 【防御与边缘校验】
无
#### 【DoD 验证命令】
```bash
pytest
```
"""
    task_file.write_text(content, encoding="utf-8")

    src_dir = ws / "src"
    src_dir.mkdir()
    app_py = src_dir / "app.py"
    app_py.write_text("# code\n", encoding="utf-8")

    # 推进 mtime 至超时区域 (> 600s)
    old_time = time.time() - 1200
    os.utime(str(app_py), (old_time, old_time))

    # 构造心跳超时僵尸租约 (generation=1, holder_token=token_stale_abc)
    from datetime import datetime, timezone, timedelta
    from manifest import Manifest, TaskRecord, atomic_replace_manifest, load_manifest, compute_normalized_md_hash

    stale_wall = (datetime.now(timezone.utc) - timedelta(seconds=1500)).isoformat()
    namespaced_id = "2026-10-10_auto_reclaim::1.1"
    m = Manifest(
        schema_version="1.0",
        records={
            namespaced_id: TaskRecord(
                task_id=namespaced_id,
                md_sha256=compute_normalized_md_hash(content),
                generation=1,
                holder_token="token_stale_abc",
                last_heartbeat_monotonic_ns=0,
                last_heartbeat_wall_utc=stale_wall,
                git_head_sha="head",
                git_index_mtime=0.0,
                released=False,
            )
        },
    )
    atomic_replace_manifest(str(ws), m)

    # 验证领单前探针判定为 STALE_SUSPECT
    from manifest_lease import probe_lease_health, HealthVerdict
    ev = probe_lease_health(str(ws), task_id=namespaced_id)
    assert ev.verdict == HealthVerdict.STALE_SUSPECT

    # 执行 checkout 领单：内部自动触发超时回收并重新签发租约
    res = server.dev_tasks_checkout(workspace_root=str(ws), task_id="1.1")
    assert "error" not in res
    assert res["status"] == "🔨 执行中"
    assert res["task_id"] == "1.1"

    # 验证 generation 严格自增 (1 -> 2[reclaimed] -> 3[checked out])，防止 ABA
    m_after = load_manifest(str(ws))
    rec_after = m_after.records[namespaced_id]
    assert rec_after.generation >= 2
    assert rec_after.holder_token != "token_stale_abc"
    assert rec_after.released is False


@pytest.mark.anyio
async def test_dev_reviewer_poll_with_quench_stack_yaml_preserves_contracts(mock_workspace):
    """Task 36.1: With quench_stack.yaml present, non-terminal poll stays 6 keys/<=1024B and terminal preserves POLL_TERMINAL_FIELDS."""
    from reviewer_jobs import (
        MAX_NONTERMINAL_SNAPSHOT_BYTES,
        POLL_NONTERMINAL_FIELDS,
        POLL_TERMINAL_FIELDS,
        JobState,
        ReviewerJobSupervisor,
        _durable_write_json,
        canonical_snapshot_bytes,
    )
    from runtime_mode import load_runtime_mode, update_runtime_mode

    ws = mock_workspace
    supervisor = ReviewerJobSupervisor.for_workspace(ws)
    rec = supervisor.submit({"query": "q", "session_id": "yaml_poll_sess"})

    # 1. Non-terminal QUEUED: strictly 6 keys, no harness_next_action, <= 1024B
    non_term = await server.dev_reviewer_poll(
        workspace_root=ws,
        job_id=rec.job_id,
        session_id="yaml_poll_sess",
        wait_max_s=0,
    )
    assert set(non_term.keys()) == POLL_NONTERMINAL_FIELDS
    assert "harness_next_action" not in non_term
    assert canonical_snapshot_bytes(non_term) <= MAX_NONTERMINAL_SNAPSHOT_BYTES

    # 2. Non-terminal RUNNING: strictly 6 keys, <= 1024B
    supervisor._cas_transition(rec.session_id, rec.job_id, JobState.QUEUED, JobState.RUNNING)
    non_term_run = await server.dev_reviewer_poll(
        workspace_root=ws,
        job_id=rec.job_id,
        session_id="yaml_poll_sess",
        wait_max_s=0,
    )
    assert set(non_term_run.keys()) == POLL_NONTERMINAL_FIELDS
    assert "harness_next_action" not in non_term_run
    assert canonical_snapshot_bytes(non_term_run) <= MAX_NONTERMINAL_SNAPSHOT_BYTES

    # 3. Terminal FAILED: preserves POLL_TERMINAL_FIELDS and does NOT consume stop_at='after_review'
    update_runtime_mode(ws, stop_at="after_review", external_api_available=True)
    rec_fail = supervisor.submit({"query": "q2", "session_id": "yaml_poll_sess"})
    supervisor._cas_transition(
        rec_fail.session_id,
        rec_fail.job_id,
        JobState.QUEUED,
        JobState.FAILED,
        updates={"degraded_reason": "network"},
    )
    term_fail = await server.dev_reviewer_poll(
        workspace_root=ws,
        job_id=rec_fail.job_id,
        session_id="yaml_poll_sess",
    )
    assert set(term_fail.keys()) == POLL_TERMINAL_FIELDS
    assert term_fail["state"] == "FAILED"
    assert load_runtime_mode(ws, True).autopilot.consumed is False

    # 4. Terminal COMPLETED: preserves POLL_TERMINAL_FIELDS and consumes stop_at='after_review'
    dev_tasks_propose(
        ws,
        "2026-11-26_poll_batch.md",
        [
            {
                "id": "1.1",
                "title": "Poll Review Target",
                "affected_files": ["[MODIFY] src/a.py"],
                "root_cause_and_goal": "Goal",
                "type_contracts": "None",
                "steps": ["1. Step"],
                "defensive_checks": ["- Check"],
                "dod_commands": ["pytest"],
            }
        ],
    )
    res_path = supervisor._get_result_path(rec.session_id, rec.job_id)
    _durable_write_json(res_path, {"verdict": "PASS", "findings": "All good", "usage": {"total_tokens": 10}})
    supervisor._cas_transition(
        rec.session_id,
        rec.job_id,
        JobState.RUNNING,
        JobState.COMPLETED,
        updates={"result_ref": str(res_path)},
    )
    term_ok = await server.dev_reviewer_poll(
        workspace_root=ws,
        job_id=rec.job_id,
        session_id="yaml_poll_sess",
    )
    assert set(term_ok.keys()) == POLL_TERMINAL_FIELDS
    assert term_ok["state"] == "COMPLETED"
    assert load_runtime_mode(ws, True).autopilot.consumed is True





