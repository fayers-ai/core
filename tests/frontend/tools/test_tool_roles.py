from __future__ import annotations

import pytest

from fai_core import Frontend, ToolRole
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.pi import Pi

_CLAUDE_CODE_NAMES = {
    "stop-agent": ("STOP_AGENT", "TaskStop"),
    "notebook-edit": ("NOTEBOOK_EDIT", "NotebookEdit"),
    "send-message": ("SEND_MESSAGE", "SendMessage"),
    "list-agents": ("LIST_AGENTS", "ListAgents"),
    "enter-plan-mode": ("ENTER_PLAN_MODE", "EnterPlanMode"),
    "exit-plan-mode": ("EXIT_PLAN_MODE", "ExitPlanMode"),
    "tool-search": ("TOOL_SEARCH", "ToolSearch"),
    "code-run": ("CODE_RUN", "REPL"),
    "task-create": ("TASK_CREATE", "TaskCreate"),
    "task-list": ("TASK_LIST", "TaskList"),
    "task-update": ("TASK_UPDATE", "TaskUpdate"),
    "task-get": ("TASK_GET", "TaskGet"),
}


@pytest.mark.parametrize("value", _CLAUDE_CODE_NAMES)
def test_tool_role_is_looked_up_by_each_new_value(value: str) -> None:
    assert ToolRole(value).name == _CLAUDE_CODE_NAMES[value][0]


@pytest.mark.parametrize("value", _CLAUDE_CODE_NAMES)
def test_claude_code_names_each_new_role_with_its_native_tool(value: str) -> None:
    assert ClaudeCode.tool_name(ToolRole(value)) == _CLAUDE_CODE_NAMES[value][1]


def test_pi_runs_code_through_its_codemode_tool() -> None:
    assert Pi.tool_name(ToolRole.CODE_RUN) == "codemode"


@pytest.mark.parametrize("value", [value for value in _CLAUDE_CODE_NAMES if value != "code-run"])
def test_pi_has_no_tool_for_any_other_new_role(value: str) -> None:
    assert Pi.tool_name(ToolRole(value)) is None


@pytest.mark.parametrize("value", _CLAUDE_CODE_NAMES)
def test_other_frontends_have_no_tool_for_a_new_role(shipped_frontend: type[Frontend], value: str) -> None:
    if shipped_frontend is ClaudeCode or shipped_frontend is Pi:
        pytest.skip("covered by the Claude Code and Pi tests")
    assert shipped_frontend.tool_name(ToolRole(value)) is None
