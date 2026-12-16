import pytest

from fai_core.definitions.ai.frontends.codex import Codex
from fai_core.hooks.event import HookName
from fai_core.kinds.frontend.enums import FrontendCapability

ENVELOPE = {"session_id": "s1", "cwd": "/w", "turn_id": "t1"}


def test_codex_reports_hooks() -> None:
    assert Codex.has(FrontendCapability.HOOKS)


def test_shell_pre_tool_use() -> None:
    event = Codex().parse_event({
        **ENVELOPE,
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": "ls"},
    })
    assert event.hook_name is HookName.PRE_TOOL_USE
    assert event.fields["tool_name"] == "shell"
    assert event.fields["parameters"] == {"command": "ls"}


def test_request_user_input_is_the_ask_tool() -> None:
    event = Codex().parse_event({**ENVELOPE, "hook_event_name": "PreToolUse", "tool_name": "request_user_input"})
    assert event.fields["tool_name"] == "ask_followup_question"


def test_claude_ask_tool_is_not_the_ask_tool() -> None:
    event = Codex().parse_event({**ENVELOPE, "hook_event_name": "PreToolUse", "tool_name": "AskUserQuestion"})
    assert event.fields["tool_name"] == "AskUserQuestion"


def test_unknown_hook_raises() -> None:
    with pytest.raises(ValueError, match="unsupported"):
        Codex().parse_event({**ENVELOPE, "hook_event_name": "Nope"})
