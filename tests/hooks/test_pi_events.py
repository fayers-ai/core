import pytest

from fai_core.definitions.ai.frontends.pi import Pi
from fai_core.hooks.event import HookEvent, HookName

ENVELOPE = {"session_id": "s1", "cwd": "/w", "transcript_path": "/t.jsonl"}


def parse(**payload: object) -> HookEvent:
    return Pi().parse_event({**ENVELOPE, **payload})


def test_envelope_maps_to_event() -> None:
    event = parse(hook_event_name="session_start", source="reload")
    assert event.hook_name is HookName.TASK_START
    assert (event.task_id, event.workspace_roots, event.transcript_path) == ("s1", ("/w",), "/t.jsonl")
    assert event.fields["source"] == "resume"


def test_subagent_identity_from_session_name() -> None:
    event = parse(hook_event_name="agent_end", session_name="worker#0123abcd")
    assert (event.agent_type, event.agent_id) == ("worker", "0123abcd")


def test_prompt_and_compact_fields() -> None:
    prompt = parse(hook_event_name="before_agent_start", prompt="hi", context_window=9)
    assert prompt.hook_name is HookName.USER_PROMPT_SUBMIT
    assert (prompt.fields["user_message"], prompt.fields["context_window"]) == ("hi", 9)
    compact = parse(hook_event_name="session_before_compact", estimated_tokens=5)
    assert compact.fields == {"conversation_length": 0, "estimated_tokens": 5}


def test_bash_and_edit_parameters() -> None:
    shell = parse(hook_event_name="tool_call", tool_name="bash", tool_input={"command": "ls"})
    assert (shell.fields["tool_name"], shell.fields["parameters"]) == ("shell", {"command": "ls"})
    edit = parse(
        hook_event_name="tool_call",
        tool_name="edit",
        tool_input={"path": "/f", "edits": [{"oldText": "a", "newText": "b"}]},
    )
    assert edit.fields["parameters"] == {"path": "/f", "diff": "------- SEARCH\na\n=======\nb\n+++++++ REPLACE"}


def test_read_line_range() -> None:
    read = parse(hook_event_name="tool_call", tool_name="read", tool_input={"path": "/f", "offset": 3, "limit": 2})
    assert read.fields["parameters"] == {"path": "/f", "start_line": 3, "end_line": 4}


@pytest.mark.parametrize("name", ["mcp__srv__do", "mcp__srv_do"])
def test_mcp_tool_splits_server_and_tool(name: str) -> None:
    event = parse(hook_event_name="tool_call", tool_name=name, tool_input={"a": 1})
    assert event.fields["tool_name"] == "use_mcp_tool"
    assert event.fields["parameters"] == {"server_name": "srv", "tool_name": "do", "arguments": '{"a": 1}'}


def test_post_tool_use_result() -> None:
    event = parse(
        hook_event_name="tool_result",
        tool_name="bash",
        tool_response={"stdout": "ok", "success": False},
        changed_paths=["/f"],
    )
    assert (event.fields["success"], event.fields["result"], event.fields["changed_paths"]) == (False, "ok", ["/f"])


def test_unknown_event_is_rejected() -> None:
    with pytest.raises(ValueError, match="unsupported"):
        parse(hook_event_name="nope")


def test_post_tool_use_carries_changed_paths_skipped() -> None:
    event = parse(hook_event_name="tool_result", tool_name="bash", changed_paths_skipped=True)
    assert event.fields["changed_paths_skipped"] is True
