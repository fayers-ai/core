import pytest

from fai_core.definitions.ai.frontends.opencode import Opencode
from fai_core.hooks.event import HookEvent, HookName

ENVELOPE = {"session_id": "s1", "cwd": "/w", "transcript_path": "/t"}


def parse(**payload: object) -> HookEvent:
    return Opencode().parse_event({**ENVELOPE, **payload})


def test_envelope_and_task_start() -> None:
    event = parse(hook_event_name="session.start")
    assert event.hook_name is HookName.TASK_START
    assert (event.task_id, event.workspace_roots) == ("s1", ("/w",))


def test_prompt_and_stop() -> None:
    assert parse(hook_event_name="session.prompt", prompt="hi").fields["user_message"] == "hi"
    stop = parse(hook_event_name="session.idle", last_assistant_message="done")
    assert (stop.hook_name, stop.fields["last_assistant_message"]) == (HookName.STOP, "done")


def test_shell_workdir_sets_cwd() -> None:
    event = parse(
        hook_event_name="tool.execute.before",
        tool_name="shell",
        tool_input={"command": "ls", "workdir": "sub"},
    )
    assert event.workspace_roots == ("/w/sub",)
    assert event.fields["parameters"] == {"command": "ls"}


def test_read_edit_write() -> None:
    read = parse(
        hook_event_name="tool.execute.before",
        tool_name="read",
        tool_input={"path": "a", "offset": 2, "limit": 3},
    )
    assert read.fields["parameters"] == {"path": "a", "start_line": 2, "end_line": 4}
    edit = parse(
        hook_event_name="tool.execute.before",
        tool_name="edit",
        tool_input={"path": "a", "oldString": "x", "newString": "y"},
    )
    assert edit.fields["parameters"]["diff"] == "------- SEARCH\nx\n=======\ny\n+++++++ REPLACE"
    write = parse(hook_event_name="tool.execute.before", tool_name="write", tool_input={"path": "a", "content": "c"})
    assert write.fields["parameters"]["diff"].endswith("c\n+++++++ REPLACE")


def test_patch_and_skill() -> None:
    patch = "*** Begin Patch\n*** Update File: f.py\n@@\n-old\n+new\n*** End Patch"
    event = parse(hook_event_name="tool.execute.before", tool_name="patch", tool_input={"patchText": patch})
    assert event.fields["tool_name"] == "edit"
    assert event.fields["parameters"]["path"] == "f.py"
    assert "old\n=======\nnew\n" in event.fields["parameters"]["diff"]
    skill = parse(hook_event_name="tool.execute.before", tool_name="skill", tool_input={"id": "tdd"})
    assert skill.fields["parameters"] == {"skill": "tdd"}


def test_mcp_and_post_tool() -> None:
    event = parse(
        hook_event_name="tool.execute.after",
        tool_name="mcp__srv__do",
        tool_input={"a": 1},
        tool_response={"result": 5},
        notes_delivered=1,
    )
    assert event.fields["tool_name"] == "use_mcp_tool"
    assert event.fields["parameters"]["server_name"] == "srv"
    assert (event.fields["result"], event.fields["notes_delivered"]) == ("5", True)


def test_unknown_hook_raises() -> None:
    with pytest.raises(ValueError, match="unsupported"):
        parse(hook_event_name="Nope")


def test_pre_compact_counters() -> None:
    event = parse(hook_event_name="session.compaction", conversationLength=3, estimatedTokens=9)
    assert event.fields == {"conversation_length": 3, "estimated_tokens": 9}
    assert parse(hook_event_name="session.compaction").fields == {"conversation_length": 0, "estimated_tokens": 0}
