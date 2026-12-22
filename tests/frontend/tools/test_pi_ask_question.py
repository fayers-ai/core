from __future__ import annotations

import pytest

from fai_core import FrontendCapability, ToolRole
from fai_core.definitions.ai.frontends.pi import Pi


@pytest.mark.parametrize("role", [ToolRole.ASK_QUESTION, ToolRole.SPAWN_AGENT])
def test_pi_has_no_native_tool_for_a_role_llm_prompts_provides(role: ToolRole) -> None:
    assert Pi.tool_name(role) is None


@pytest.mark.parametrize(("raw_tool", "tool"), [("ask_user", "ask_user"), ("fork", "spawn_agent")])
def test_pi_hook_events_still_name_the_llm_prompts_tools(raw_tool: str, tool: str) -> None:
    event = Pi().parse_event({"hook_event_name": "tool_call", "tool_name": raw_tool, "tool_input": {}})

    assert event.fields["tool_name"] == tool


def test_pi_has_no_native_fork_params() -> None:
    assert not Pi.fork_params


def test_pi_has_no_native_subagents() -> None:
    assert FrontendCapability.SUBAGENTS not in Pi.capabilities
