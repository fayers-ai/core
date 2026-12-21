from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.codex import Codex
from fai_core.definitions.ai.frontends.kiro import Kiro

if TYPE_CHECKING:
    from collections.abc import Callable

    from fai_core import Frontend

    FrontendLike = Callable[..., type[Frontend]]


def test_claude_code_names_a_server_tool_with_double_underscores() -> None:
    assert ClaudeCode.mcp_tool_name("s", "t") == "mcp__s__t"


def test_kiro_names_a_server_tool_with_a_slash() -> None:
    assert Kiro.mcp_tool_name("s", "t") == "@s/t"


def test_a_frontend_with_no_mcp_naming_raises_an_error() -> None:
    with pytest.raises(ValueError, match="MCP"):
        Codex.mcp_tool_name("s", "t")


def test_a_frontend_like_another_names_a_tool_the_same_way(frontend_like: FrontendLike) -> None:
    assert frontend_like(ClaudeCode).mcp_tool_name("s", "t") == ClaudeCode.mcp_tool_name("s", "t")
