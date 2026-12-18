import pytest

from fai_core.definitions.ai.frontends.kiro import Kiro
from fai_core.hooks.event import HookEvent, HookName
from fai_core.kinds.frontend.enums import FrontendCapability

BASE = {"session_id": "s1", "cwd": "/w"}


def parse(**payload: object) -> HookEvent:
    return Kiro().parse_event({**BASE, **payload})


def test_kiro_reports_hooks() -> None:
    assert Kiro.has(FrontendCapability.HOOKS)


@pytest.mark.parametrize(
    ("native", "hook"),
    [
        ("agentSpawn", HookName.TASK_START),
        ("userPromptSubmit", HookName.USER_PROMPT_SUBMIT),
        ("preToolUse", HookName.PRE_TOOL_USE),
        ("postToolUse", HookName.POST_TOOL_USE),
        ("stop", HookName.STOP),
    ],
)
def test_hook_names(native: str, hook: HookName) -> None:
    event = parse(hook_event_name=native, tool_name="shell")
    assert (event.hook_name, event.task_id, event.workspace_roots) == (hook, "s1", ("/w",))


def test_unknown_hook_raises() -> None:
    with pytest.raises(ValueError, match="unsupported"):
        parse(hook_event_name="nope")


def test_shell_post_tool_use() -> None:
    event = parse(
        hook_event_name="postToolUse",
        tool_name="execute_bash",
        tool_input={"command": "ls"},
        tool_response={"success": True, "result": "a"},
    )
    assert event.fields == {
        "tool_name": "shell",
        "raw_tool_name": "execute_bash",
        "parameters": {"command": "ls"},
        "success": True,
        "result": "a",
        "execution_time_ms": 0,
    }


def test_read_and_edit_parameters() -> None:
    read = parse(hook_event_name="preToolUse", tool_name="fs_read", tool_input={"operations": [{"path": "/w/R.md"}]})
    assert read.fields["parameters"] == {"operations": [{"path": "/w/R.md"}], "path": "/w/R.md"}
    empty = parse(hook_event_name="preToolUse", tool_name="read", tool_input={})
    assert empty.fields["parameters"] == {"path": None}
    edit = parse(
        hook_event_name="preToolUse",
        tool_name="fs_write",
        tool_input={"path": "/w/a.py", "oldStr": "old", "newStr": "new"},
    )
    assert edit.fields["tool_name"] == "edit"
    assert edit.fields["parameters"] == {
        "path": "/w/a.py",
        "diff": "------- SEARCH\nold\n=======\nnew\n+++++++ REPLACE",
    }


def test_mcp_tool() -> None:
    event = parse(hook_event_name="preToolUse", tool_name="@srv/do", tool_input={"a": 1})
    assert event.fields["tool_name"] == "use_mcp_tool"
    assert event.fields["parameters"] == {"server_name": "srv", "tool_name": "do", "arguments": '{"a": 1}'}


def test_prompt_start_and_stop_fields() -> None:
    assert parse(hook_event_name="userPromptSubmit", prompt="hi").fields == {"user_message": "hi"}
    assert parse(hook_event_name="agentSpawn", source="startup").fields == {"task": "", "source": "startup"}
    assert parse(hook_event_name="stop", stop_hook_active=True, assistant_response="Done.").fields == {
        "stop_hook_active": True,
        "last_assistant_message": "Done.",
    }


def test_shell_and_read_keep_all_tool_input_keys() -> None:
    shell = parse(hook_event_name="preToolUse", tool_name="shell", tool_input={"command": "ls", "summary": "List"})
    read = parse(
        hook_event_name="preToolUse",
        tool_name="fs_read",
        tool_input={"mode": "Line", "operations": [{"path": "/a"}]},
    )
    assert shell.fields["parameters"] == {"command": "ls", "summary": "List"}
    assert read.fields["parameters"] == {
        "mode": "Line",
        "operations": [{"path": "/a"}],
        "path": "/a",
    }
