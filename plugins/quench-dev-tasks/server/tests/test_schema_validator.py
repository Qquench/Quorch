import os
import pytest

from path_guard import PathTraversalError
from schema_validator import (
    _parse_task_markdown_sections,
    canonicalize_affected_file_entry,
    lint_task_physical_feasibility,
    validate_task_schema,
)

def test_valid_task_schema():
    valid_task = {
        "title": "测试任务",
        "affected_files": ["[MODIFY] server/test.py", "[NEW] server/new.py"],
        "root_cause_and_goal": "根因：缺少测试用例。目标：补全单元测试覆盖。",
        "type_contracts": "def test_foo() -> None: ...",
        "steps": ["1. 创建测试文件", "2. 执行断言验证"],
        "defensive_checks": ["- 输入为空时安全抛出异常"],
        "dod_commands": ["python -m pytest tests/"]
    }
    res = validate_task_schema(valid_task)
    assert res.is_valid is True
    assert len(res.errors) == 0

def test_missing_required_fields():
    incomplete_task = {
        "title": "不完整的任务",
        "affected_files": ["[MODIFY] server/test.py"]
    }
    res = validate_task_schema(incomplete_task)
    assert res.is_valid is False
    assert any("root_cause_and_goal" in err for err in res.errors)
    assert any("steps" in err for err in res.errors)
    assert any("dod_commands" in err for err in res.errors)

def test_granularity_warning():
    bulky_task = {
        "title": "过大的任务",
        "affected_files": [
            "[MODIFY] a.py",
            "[MODIFY] b.py",
            "[MODIFY] c.py",
            "[MODIFY] d.py"
        ],
        "root_cause_and_goal": "根因明确。目标明确。",
        "type_contracts": "无",
        "steps": ["1. 动作一", "2. 动作二"],
        "defensive_checks": ["无"],
        "dod_commands": ["pytest"]
    }
    res = validate_task_schema(bulky_task)
    assert res.is_valid is True
    assert any("粒度偏粗" in w for w in res.warnings)


def test_parse_markdown_hyphenated_id_out_of_order_and_fenced_headers():
    """支持连字符 ID、无序标题定位并忽略代码围栏内的 #### 假标题。"""
    md = """### 任务 36.10-rc1 🔨 执行中 — 混合边界解析测试

#### 【DoD 验证命令】
```bash
pytest -q
```

#### 【分步改造指引】
1. 保留示例代码块中的假标题：
```markdown
#### 【DoD 验证命令】
should_not_break_steps
```
2. 完成校验。

#### 【涉及文件】
- `[MODIFY] src/a.py`

#### 【缺陷根因与修改目标】
根因与目标明确。

#### 【目标签名与类型契约】
无

#### 【防御与边缘校验】
- 校验项
"""
    parsed = _parse_task_markdown_sections(md)
    assert parsed["id"] == "36.10-rc1"
    assert parsed["title"] == "混合边界解析测试"
    assert parsed["dod_commands"] == "pytest -q"
    assert len(parsed["steps"]) >= 4
    assert any("should_not_break_steps" in s for s in parsed["steps"])


def test_validate_task_schema_rejects_empty_and_bare_prefix_affected_files():
    """affected_files 中出现全空白或仅标签 '[MODIFY]' 无路径必须报错。"""
    bad_task = {
        "title": "空路径或纯标签拦截",
        "affected_files": ["   ", "[MODIFY]", "- `[NEW]`"],
        "root_cause_and_goal": "根因明确。",
        "type_contracts": "无",
        "steps": ["1. 第一步", "2. 第二步"],
        "defensive_checks": ["- 防御"],
        "dod_commands": ["pytest"],
    }
    res = validate_task_schema(bad_task)
    assert res.is_valid is False
    assert len(res.errors) >= 3


def test_lint_physical_feasibility_catches_untagged_traversal(tmp_path):
    """无操作标签的 '../evil.py' 必须经过 sanitize_workspace_path 拦截。"""
    task = {
        "id": "1.9",
        "title": "无前缀路径穿越",
        "affected_files": ["../evil.py"],
        "root_cause_and_goal": "根因",
        "type_contracts": "无",
        "steps": ["1. 一", "2. 二"],
        "defensive_checks": ["无"],
        "dod_commands": [],
    }
    res = lint_task_physical_feasibility(str(tmp_path), task)
    assert res.passed is False
    assert any("路径穿越安全违规" in issue.message for issue in res.issues)


def test_canonicalize_affected_file_entry_normalizes_and_preserves_syntax(tmp_path):
    """Canonicalizes in-workspace absolute/mixed paths while preserving prefixes, RENAME arrows, globs, and notes."""
    ws = str(tmp_path)
    abs_app = os.path.join(ws, "src", "app.py")
    assert canonicalize_affected_file_entry(f"- `[MODIFY] {abs_app}` (core handler)", ws) == "[MODIFY] src/app.py (core handler)"
    assert canonicalize_affected_file_entry(f"{ws}\\src\\*.py", ws) == "src/*.py"

    old_abs = os.path.join(ws, "src", "old_mod.py").replace("\\", "/")
    new_abs = os.path.join(ws, "src", "new_mod.py")
    assert canonicalize_affected_file_entry(f"[RENAME] {old_abs} -> {new_abs}", ws) == "[RENAME] src/old_mod.py -> src/new_mod.py"
    assert canonicalize_affected_file_entry(f"[RENAME] {old_abs} ➔ {new_abs} (move)", ws) == "[RENAME] src/old_mod.py ➔ src/new_mod.py (move)"


def test_canonicalize_affected_file_entry_rejects_traversal_and_workspace_root(tmp_path):
    """Rejects out-of-workspace paths, '../escape', '.', drive-relative, and NTFS ADS."""
    ws = str(tmp_path)
    outside = os.path.abspath(os.path.join(ws, "..", "outside_secret.py"))

    for bad in [
        f"[MODIFY] {outside}",
        "[MODIFY] ../escape.py",
        "[MODIFY] .",
        ".",
        "[NEW] src/file.py:ads_stream",
        "[MODIFY] C:relative.py",
    ]:
        with pytest.raises((PathTraversalError, ValueError)):
            canonicalize_affected_file_entry(bad, ws)


def test_validate_task_schema_with_workspace_root_canonicalizes_and_rejects(tmp_path):
    """validate_task_schema(task, workspace_root=...) normalizes valid affected_files and rejects invalid ones."""
    ws = str(tmp_path)
    abs_app = os.path.join(ws, "src", "app.py")
    task = {
        "title": "绝对路径规范化",
        "affected_files": [f"[MODIFY] {abs_app}", "[NEW] src\\util.py (helper)"],
        "root_cause_and_goal": "规范化路径。",
        "type_contracts": "无",
        "steps": ["1. 第一步", "2. 第二步"],
        "defensive_checks": ["- 防御"],
        "dod_commands": ["pytest"],
    }
    res = validate_task_schema(task, workspace_root=ws)
    assert res.is_valid is True
    assert task["affected_files"] == ["[MODIFY] src/app.py", "[NEW] src/util.py (helper)"]

    bad_task = dict(task, affected_files=["[MODIFY] ../escape.py", "[MODIFY] ."])
    bad_res = validate_task_schema(bad_task, workspace_root=ws)
    assert bad_res.is_valid is False
    assert len(bad_res.errors) >= 2
