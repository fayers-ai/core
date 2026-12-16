import pytest

from fai_core.definitions.ai.frontends.antigravity import Antigravity
from fai_core.hooks.event import HookEvent, HookName
from fai_core.kinds.frontend.enums import FrontendCapability

ENVELOPE = {
    "conversationId": "c1",
    "workspacePaths": ["/w", "/v"],
    "transcriptPath": "/t.jsonl",
    "modelName": "m",
    "artifactDirectoryPath": "/a",
}


def parse(**payload: object) -> HookEvent:
    return Antigravity().parse_event({**ENVELOPE, **payload})


def call(name: str, **args: object) -> dict[str, object]:
    return {"toolCall": {"name": name, "args": args}}


def test_antigravity_reports_hooks() -> None:
    assert Antigravity.has(FrontendCapability.HOOKS)


def test_envelope_maps_to_event() -> None:
    event = parse(**call("run_command", CommandLine="ls"))
    assert event.hook_name is HookName.PRE_TOOL_USE
    assert (event.task_id, event.workspace_roots, event.transcript_path) == ("c1", ("/w", "/v"), "/t.jsonl")
    assert event.agent_type == "m"
    assert event.fields == {"tool_name": "shell", "raw_tool_name": "run_command", "parameters": {"command": "ls"}}


def test_stop_is_identified_by_fully_idle() -> None:
    assert parse(fullyIdle=True).hook_name is HookName.STOP


def test_post_tool_use_reports_error_as_failure() -> None:
    ok = parse(error="", **call("run_command", CommandLine="ls"))
    assert ok.hook_name is HookName.POST_TOOL_USE
    assert (ok.fields["success"], ok.fields["result"]) == (True, None)
    bad = parse(error="boom", **call("run_command", CommandLine="ls"))
    assert (bad.fields["success"], bad.fields["result"]) == (False, "boom")


def test_read_parameters() -> None:
    event = parse(**call("view_file", AbsolutePath="/f", StartLine=3, EndLine=4))
    assert event.fields["parameters"] == {"path": "/f", "start_line": 3, "end_line": 4}


def test_edit_and_write_diffs() -> None:
    edit = parse(**call("replace_file_content", TargetFile="/f", TargetContent="a", ReplacementContent="b"))
    assert edit.fields["parameters"] == {"path": "/f", "diff": "------- SEARCH\na\n=======\nb\n+++++++ REPLACE"}
    multi = parse(
        **call(
            "multi_replace_file_content",
            TargetFile="/f",
            ReplacementChunks=[{"TargetContent": "a", "ReplacementContent": "b"}],
        )
    )
    assert multi.fields["tool_name"] == "edit"
    assert "------- SEARCH\na\n=======\nb" in multi.fields["parameters"]["diff"]
    write = parse(**call("write_to_file", TargetFile="/f", CodeContent="x"))
    assert write.fields["parameters"]["diff"] == "------- SEARCH\n=======\nx\n+++++++ REPLACE"


def test_web_parameters() -> None:
    assert parse(**call("read_url_content", Url="u")).fields["parameters"] == {"url": "u"}
    assert parse(**call("search_web", query="q")).fields["parameters"] == {"query": "q"}


def test_unknown_payload_raises() -> None:
    with pytest.raises(ValueError, match="unsupported"):
        parse()
