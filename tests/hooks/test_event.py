from __future__ import annotations

import dataclasses
from typing import TYPE_CHECKING

import pytest

from fai_core import Frontend, FrontendCapability, HookEvent, HookName

if TYPE_CHECKING:
    from collections.abc import Mapping


class Parsing(Frontend):
    name = "parsing"

    def parse_event(self, payload: Mapping[str, object]) -> HookEvent:
        return HookEvent(hook_name=HookName.STOP, task_id=str(payload["session_id"]))


class Silent(Frontend):
    name = "silent"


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
