from __future__ import annotations

import dataclasses
from typing import TYPE_CHECKING

import pytest

from fai_core import Frontend, FrontendCapability, HookEvent, HookName
from fai_core.definitions.ai.frontends.pi import Pi

if TYPE_CHECKING:
    from collections.abc import Mapping


class Parsing(Frontend):
    name = "parsing"
    display_name = "Parsing"
    rules_label = "rules"

    def parse_event(self, payload: Mapping[str, object]) -> HookEvent:
        return HookEvent(hook_name=HookName.STOP, task_id=str(payload["session_id"]))


class Silent(Frontend):
    name = "silent"
    display_name = "Silent"
    rules_label = "rules"


def test_event_defaults() -> None:
    event = HookEvent(hook_name=HookName.PRE_TOOL_USE)
    assert event.task_id == ""
    assert event.workspace_roots == ()
    assert event.agent_id is None
    assert not event.headless
    assert event.fields == {}


def test_event_is_immutable() -> None:
    event = HookEvent(hook_name=HookName.STOP)
    with pytest.raises(dataclasses.FrozenInstanceError):
        event.task_id = "x"  # type: ignore[misc]


def test_state_key_adds_the_agent_id_for_a_subagent() -> None:
    main = HookEvent(hook_name=HookName.STOP, task_id="t")
    sub = HookEvent(hook_name=HookName.STOP, task_id="t", agent_id="a")
    assert main.state_key == "t"
    assert sub.state_key == "t:a"


def test_frontend_with_parse_event_reports_hooks() -> None:
    assert Parsing.has(FrontendCapability.HOOKS)
    assert Parsing().parse_event({"session_id": "s"}).task_id == "s"


def test_frontend_without_parse_event_reports_no_hooks() -> None:
    assert not Silent.has(FrontendCapability.HOOKS)
    with pytest.raises(NotImplementedError):
        Silent().parse_event({})


def test_event_keeps_the_raw_payload() -> None:
    payload = {"hook_event_name": "tool_result", "tool_name": "bash", "herdsman_agent": "x"}
    event = Pi().parse_event({**payload, "session_id": "s"})
    assert event.raw["herdsman_agent"] == "x"
    assert HookEvent(hook_name=HookName.STOP).raw == {}


def test_raw_is_the_unchanged_frontend_payload() -> None:
    from fai_core.definitions.ai.frontends.antigravity import Antigravity
    from fai_core.definitions.ai.frontends.opencode import Opencode

    anti = {"conversationId": "c", "workspacePaths": ["/w"], "toolCall": {"name": "x", "args": {}}}
    assert Antigravity().parse_event(anti).raw == anti
    code = {
        "hook_event_name": "tool.execute.before",
        "cwd": "/w",
        "tool_name": "bash",
        "tool_input": {"workdir": "sub"},
    }
    event = Opencode().parse_event(code)
    assert event.raw == code
    pi = {"hook_event_name": "agent_end", "session_name": "worker#0123abcd"}
    assert Pi().parse_event(pi).raw == pi
