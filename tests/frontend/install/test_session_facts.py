from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from fai_core import Frontend, FrontendCapability
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.codex import Codex
from fai_core.definitions.ai.frontends.pi import Pi

if TYPE_CHECKING:
    from collections.abc import Callable

    FrontendLike = Callable[..., type[Frontend]]


def test_frontends_without_a_settings_file_declare_none(shipped_frontend: type[Frontend]) -> None:
    if shipped_frontend in (Pi, ClaudeCode):
        pytest.skip("covered by the settings.json test")
    assert shipped_frontend.settings_file is None


def test_other_frontends_ship_no_builtin_subagents(shipped_frontend: type[Frontend]) -> None:
    if shipped_frontend is ClaudeCode:
        pytest.skip("Claude Code ships the subagents")
    assert shipped_frontend.builtin_subagents == ()


def test_task_list_env_is_set_only_with_the_task_list_capability(shipped_frontend: type[Frontend]) -> None:
    has_env = shipped_frontend.task_list_env is not None
    assert has_env <= (FrontendCapability.TASK_LIST in shipped_frontend.capabilities)


def test_frontend_like_without_session_facts_has_none(frontend_like: FrontendLike) -> None:
    like = frontend_like(Codex)
    assert (like.settings_file, like.builtin_subagents, like.task_list_env) == (None, (), None)
