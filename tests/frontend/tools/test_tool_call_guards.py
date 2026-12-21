from __future__ import annotations

from typing import TYPE_CHECKING

from fai_core import Frontend, FrontendCapability
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.pi import Pi

if TYPE_CHECKING:
    from collections.abc import Callable


def test_the_tool_call_guards_value_looks_up_the_capability() -> None:
    assert FrontendCapability("tool-call-guards") is FrontendCapability.TOOL_CALL_GUARDS


def test_pi_and_claude_code_can_guard_tool_calls() -> None:
    assert FrontendCapability.TOOL_CALL_GUARDS in Pi.capabilities
    assert FrontendCapability.TOOL_CALL_GUARDS in ClaudeCode.capabilities


def test_no_other_shipped_frontend_can_guard_tool_calls(shipped_frontend: type[Frontend]) -> None:
    if shipped_frontend in {Pi, ClaudeCode}:
        return

    assert FrontendCapability.TOOL_CALL_GUARDS not in shipped_frontend.capabilities


def test_a_frontend_like_pi_can_drop_tool_call_guards(frontend_like: Callable[..., type[Frontend]]) -> None:
    dropped = frontend_like(Pi, capabilities=Pi.capabilities - {FrontendCapability.TOOL_CALL_GUARDS})

    assert FrontendCapability.TOOL_CALL_GUARDS not in dropped.capabilities
