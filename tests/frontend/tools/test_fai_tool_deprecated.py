from __future__ import annotations

import subprocess
import sys
from typing import TYPE_CHECKING

import pytest

from fai_core.definitions.ai.fai_tools.asks import Asks
from fai_core.definitions.ai.fai_tools.context.compact_now import CompactNow
from fai_core.definitions.ai.fai_tools.fork import Fork
from fai_core.definitions.ai.fai_tools.fork_list import ForkList
from fai_core.definitions.ai.fai_tools.fork_resume import ForkResume
from fai_core.definitions.ai.fai_tools.fork_steer import ForkSteer
from fai_core.definitions.ai.fai_tools.work import Work
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.codex import Codex
from fai_core.definitions.ai.frontends.pi import Pi
from fai_core.kinds.frontend.fai_tool import FaiTool

if TYPE_CHECKING:
    from collections.abc import Callable

    from fai_core import Frontend

    FrontendLike = Callable[..., type[Frontend]]

ALL_TOOLS = frozenset({Asks, CompactNow, Fork, ForkList, ForkResume, ForkSteer, Work})


def _expected_tools(frontend: type[Frontend]) -> frozenset[type[FaiTool]]:
    if frontend is Pi:
        return ALL_TOOLS
    if frontend is ClaudeCode:
        return ALL_TOOLS - {ForkSteer}
    return frozenset()


def test_has_tool_on_a_shipped_frontend_warns() -> None:
    with pytest.warns(DeprecationWarning, match="deprecated"):
        Pi.has_tool(Work)


def test_has_tool_gives_the_same_answer_as_before(shipped_frontend: type[Frontend]) -> None:
    expected = _expected_tools(shipped_frontend)

    with pytest.warns(DeprecationWarning, match="deprecated"):
        answers = {tool: shipped_frontend.has_tool(tool) for tool in ALL_TOOLS}

    assert answers == {tool: tool in expected for tool in ALL_TOOLS}


def test_has_tool_is_false_on_a_frontend_like_codex(frontend_like: FrontendLike) -> None:
    like = frontend_like(Codex)

    with pytest.warns(DeprecationWarning, match="deprecated"):
        answers = [like.has_tool(tool) for tool in ALL_TOOLS]

    assert answers == [False] * len(ALL_TOOLS)


def test_reading_tools_on_a_shipped_frontend_warns() -> None:
    with pytest.warns(DeprecationWarning, match="deprecated"):
        _ = Pi.tools


def test_tools_gives_the_same_set_as_before(shipped_frontend: type[Frontend]) -> None:
    with pytest.warns(DeprecationWarning, match="deprecated"):
        tools = shipped_frontend.tools

    assert tools == _expected_tools(shipped_frontend)


def test_defining_a_fai_tool_outside_fai_core_warns() -> None:
    with pytest.warns(DeprecationWarning, match="deprecated"):

        class _OutsideTool(FaiTool):
            pass


def test_importing_and_discovering_emits_no_deprecation_warning() -> None:
    code = "import fai_core; fai_core.discover()"

    result = subprocess.run(
        [sys.executable, "-W", "error::DeprecationWarning", "-c", code],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("raw_tool", [Fork.name, ForkResume.name])
def test_a_pi_fork_tool_call_parses_to_the_spawn_agent_tool(raw_tool: str) -> None:
    event = Pi().parse_event({"hook_event_name": "tool_call", "tool_name": raw_tool, "tool_input": {}})

    assert event.fields["tool_name"] == "spawn_agent"
