from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from fai_core import Frontend, InstallKind
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.pi import Pi

if TYPE_CHECKING:
    from collections.abc import Callable

    from fai_core.kinds.frontend.frontend import AgentDialect

    FrontendLike = Callable[..., type[Frontend]]


def _dialect(frontend: type[Frontend]) -> AgentDialect:
    dialect = frontend.agent_dialect
    assert dialect is not None
    return dialect


@pytest.mark.parametrize(
    ("source", "native"),
    [
        ("effort", "thinking"),
        ("disallowedTools", "excludeTools"),
        ("allowed_subagents", "agents"),
        ("subagent_skills", "skills"),
    ],
)
def test_pi_dialect_renames_a_renamed_key(source: str, native: str) -> None:
    assert _dialect(Pi).native_key(source) == native


@pytest.mark.parametrize("key", ["name", "description", "model", "tools"])
def test_pi_dialect_keeps_a_kept_key(key: str) -> None:
    assert _dialect(Pi).native_key(key) == key


@pytest.mark.parametrize("key", ["color", "omitClaudeMd", "skills", "mcp_read_only", "extensions"])
def test_pi_dialect_drops_a_dropped_key(key: str) -> None:
    assert _dialect(Pi).native_key(key) is None


def test_pi_dialect_rejects_an_unknown_key() -> None:
    with pytest.raises(ValueError, match="bogus"):
        _dialect(Pi).native_key("bogus")


@pytest.mark.parametrize("key", ["color", "effort", "bogus"])
def test_claude_code_dialect_keeps_every_key(key: str) -> None:
    assert _dialect(ClaudeCode).native_key(key) == key


def test_spawn_tool_names_the_native_tool_of_each_frontend() -> None:
    assert _dialect(Pi).spawn_tool == "agent"
    assert _dialect(ClaudeCode).spawn_tool == "Agent"


def test_agent_dialect_is_set_exactly_for_frontends_that_install_agents(shipped_frontend: type[Frontend]) -> None:
    assert (shipped_frontend.agent_dialect is not None) == shipped_frontend.supports(InstallKind.AGENTS)


def test_agent_dialect_defaults_to_none(frontend_like: FrontendLike) -> None:
    assert frontend_like(Pi, agent_dialect=None).agent_dialect is None
