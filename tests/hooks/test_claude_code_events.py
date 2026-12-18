import pytest

from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.hooks.event import HookEvent, HookName
from fai_core.kinds.frontend.enums import FrontendCapability

ENVELOPE = {"session_id": "s1", "cwd": "/w", "transcript_path": "/t.jsonl", "agent_id": "a1", "agent_type": "x"}


def parse(**payload: object) -> HookEvent:
    return ClaudeCode().parse_event({**ENVELOPE, **payload})


def test_claude_code_reports_hooks() -> None:
    assert ClaudeCode.has(FrontendCapability.HOOKS)


def test_envelope_maps_to_event() -> None:
    event = parse(hook_event_name="SessionStart", source="resume")
    assert event.hook_name is HookName.TASK_START
    assert (event.task_id, event.workspace_roots, event.transcript_path) == ("s1", ("/w",), "/t.jsonl")
    assert (event.agent_id, event.agent_type, event.state_key) == ("a1", "x", "s1:a1")
    assert event.fields["source"] == "resume"


def test_session_id_falls_back_to_cwd_hash() -> None:
    event = ClaudeCode().parse_event({"hook_event_name": "Stop", "cwd": "/w"})
    assert len(event.task_id) == 16


def test_shell_pre_tool_use() -> None:
    event = parse(hook_event_name="PreToolUse", tool_name="Bash", tool_input={"command": "ls"})
    assert event.fields["tool_name"] == "shell"
    assert event.fields["raw_tool_name"] == "Bash"
    assert event.fields["parameters"] == {"command": "ls"}


def test_edit_and_read_parameters() -> None:
    edit = parse(
        hook_event_name="PreToolUse",
        tool_name="Edit",
        tool_input={"file_path": "/f", "old_string": "a", "new_string": "b"},
    )
    assert edit.fields["parameters"] == {"path": "/f", "diff": "------- SEARCH\na\n=======\nb\n+++++++ REPLACE"}
    read = parse(
        hook_event_name="PreToolUse", tool_name="Read", tool_input={"file_path": "/f", "offset": 3, "limit": 2}
    )
    assert read.fields["parameters"] == {"path": "/f", "start_line": 3, "end_line": 4}


def test_mcp_tool_splits_server_and_tool() -> None:
    event = parse(hook_event_name="PreToolUse", tool_name="mcp__srv__do", tool_input={"a": 1})
    assert event.fields["tool_name"] == "use_mcp_tool"
    assert event.fields["parameters"] == {"server_name": "srv", "tool_name": "do", "arguments": '{"a": 1}'}


def test_post_tool_use_result() -> None:
    event = parse(
        hook_event_name="PostToolUse",
        tool_name="Bash",
        tool_input={"command": "ls"},
        tool_response={"stdout": "out"},
        duration_ms=7,
    )
    assert (event.fields["success"], event.fields["result"], event.fields["execution_time_ms"]) == (True, "out", 7)


def test_prompt_and_stop() -> None:
    assert parse(hook_event_name="UserPromptSubmit", prompt="hi").fields["user_message"] == "hi"
    stop = parse(hook_event_name="Stop", stop_hook_active=1, last_assistant_message="done")
    assert stop.fields["stop_hook_active"] is True
    assert stop.fields["last_assistant_message"] == "done"


def test_unknown_hook_name_is_rejected() -> None:
    with pytest.raises(ValueError, match="Nope"):
        parse(hook_event_name="Nope")


def test_withheld_report_agent_id() -> None:
    response = {"agentId": "ag1", "content": [{"text": "ended without delivering a report through SubagentHandback"}]}
    event = parse(hook_event_name="PostToolUse", tool_name="Agent", tool_input={}, tool_response=response)
    assert event.fields["withheld_report_agent_id"] == "ag1"
    plain = parse(hook_event_name="PostToolUse", tool_name="Agent", tool_input={}, tool_response={"agentId": "ag1"})
    assert plain.fields["withheld_report_agent_id"] == ""


def test_orphaned_handback() -> None:
    response = {"message": "the agent that spawned you is no longer running"}
    event = parse(hook_event_name="PostToolUse", tool_name="SubagentHandback", tool_input={}, tool_response=response)
    assert event.fields["orphaned_handback"] is True
    other = parse(hook_event_name="PostToolUse", tool_name="Bash", tool_input={}, tool_response=response)
    assert other.fields["orphaned_handback"] is False


def test_task_start_task() -> None:
    assert parse(hook_event_name="SessionStart", task="t").fields["task"] == "t"
