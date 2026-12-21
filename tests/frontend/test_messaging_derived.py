from __future__ import annotations

from typing import TYPE_CHECKING

from fai_core import Frontend, FrontendCapability, ToolRole
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.pi import Pi

if TYPE_CHECKING:
    from collections.abc import Callable


def test_a_frontend_with_a_send_message_tool_can_message_agents(frontend_like: Callable[..., type[Frontend]]) -> None:
    built = frontend_like(Pi, native_tools={**Pi.native_tools, ToolRole.SEND_MESSAGE: "message"})

    assert FrontendCapability.AGENT_MESSAGING in built.capabilities


def test_a_frontend_without_a_send_message_tool_cannot_message_agents(
    frontend_like: Callable[..., type[Frontend]],
) -> None:
    native_tools = {role: name for role, name in ClaudeCode.native_tools.items() if role is not ToolRole.SEND_MESSAGE}
    built = frontend_like(ClaudeCode, native_tools=native_tools)

    assert FrontendCapability.AGENT_MESSAGING not in built.capabilities


def test_no_other_shipped_frontend_can_message_agents(shipped_frontend: type[Frontend]) -> None:
    if shipped_frontend is ClaudeCode:
        return

    assert FrontendCapability.AGENT_MESSAGING not in shipped_frontend.capabilities
