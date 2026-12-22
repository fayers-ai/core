from __future__ import annotations

from typing import TYPE_CHECKING

from fai_core import Frontend, FrontendCapability, ToolRole, discover
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.pi import Pi

if TYPE_CHECKING:
    from collections.abc import Callable

    FrontendLike = Callable[..., type[Frontend]]


def test_frontend_like_has_every_capability_of_the_frontend_it_copies(frontend_like: FrontendLike) -> None:
    assert frontend_like(Pi).capabilities == Pi.capabilities


def test_frontend_like_is_not_a_subclass_of_the_frontend_it_copies(frontend_like: FrontendLike) -> None:
    assert not issubclass(frontend_like(Pi), Pi)


def test_frontend_like_keeps_the_native_tool_names_of_the_frontend_it_copies(frontend_like: FrontendLike) -> None:
    assert frontend_like(ClaudeCode).tool_name(ToolRole.SHELL) == ClaudeCode.tool_name(ToolRole.SHELL)


def test_frontend_like_with_empty_capabilities_drops_a_capability_the_original_holds(
    frontend_like: FrontendLike,
) -> None:
    assert FrontendCapability.SUBAGENTS in ClaudeCode.capabilities
    like = frontend_like(ClaudeCode, capabilities=frozenset(), code_mode_env=None)
    assert FrontendCapability.SUBAGENTS not in like.capabilities


def test_frontend_like_without_mcp_config_drops_the_derived_mcp_servers_capability(
    frontend_like: FrontendLike,
) -> None:
    assert FrontendCapability.MCP_SERVERS in Pi.capabilities
    assert FrontendCapability.MCP_SERVERS not in frontend_like(Pi, mcp_config=None).capabilities


def test_frontend_like_gives_each_call_a_name_no_shipped_frontend_uses(frontend_like: FrontendLike) -> None:
    first = frontend_like(Pi)
    second = frontend_like(Pi)
    shipped = {frontend.name for frontend in discover() if issubclass(frontend, Frontend)}
    assert first.name != second.name
    assert not {first.name, second.name} & shipped


def test_discover_does_not_return_a_class_frontend_like_built(frontend_like: FrontendLike) -> None:
    built = frontend_like(Pi)
    assert built not in discover()


def test_shipped_frontend_is_a_discovered_frontend(shipped_frontend: type[Frontend]) -> None:
    assert shipped_frontend in discover()
