import pytest

from fai_core.definitions.ai.frontends.codex import Codex
from fai_core.hooks.event import HookName
from fai_core.kinds.frontend.enums import FrontendCapability

ENVELOPE = {"session_id": "s1", "cwd": "/w", "turn_id": "t1"}


def test_codex_reports_hooks() -> None:
    assert Codex.has(FrontendCapability.HOOKS)


def test_pre_tool_use_hook_name() -> None:
    event = Codex().parse_event({**ENVELOPE, "hook_event_name": "PreToolUse", "tool_name": "exec_command"})
    assert event.hook_name is HookName.PRE_TOOL_USE


def test_a_native_tool_maps_to_its_generic_name() -> None:
    event = Codex().parse_event({**ENVELOPE, "hook_event_name": "PreToolUse", "tool_name": "exec_command"})
    assert event.fields["tool_name"] == "shell"
    assert event.fields["raw_tool_name"] == "exec_command"


def test_native_bash_spelling_maps_to_shell() -> None:
    event = Codex().parse_event({**ENVELOPE, "hook_event_name": "PreToolUse", "tool_name": "Bash"})
    assert event.fields["tool_name"] == "shell"
    assert event.fields["raw_tool_name"] == "Bash"


@pytest.mark.parametrize("raw", ["Edit", "Agent", "AskUserQuestion"])
def test_claude_code_tool_names_are_not_mapped(raw: str) -> None:
    event = Codex().parse_event({**ENVELOPE, "hook_event_name": "PreToolUse", "tool_name": raw})
    assert event.fields["tool_name"] == raw


def test_unknown_hook_raises() -> None:
    with pytest.raises(ValueError, match="unsupported"):
        Codex().parse_event({**ENVELOPE, "hook_event_name": "Nope"})
