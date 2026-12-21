from __future__ import annotations

from typing import TYPE_CHECKING

from fai_core import Frontend, discover
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.pi import Pi

if TYPE_CHECKING:
    from collections.abc import Callable


def test_other_frontends_set_no_shell_env(shipped_frontend: type[Frontend]) -> None:
    if shipped_frontend in {Pi, ClaudeCode}:
        return
    assert shipped_frontend.shell_env is None


def test_shell_envs_are_distinct() -> None:
    values = [cls.shell_env for cls in discover() if issubclass(cls, Frontend) and cls.shell_env]
    assert len(values) == len(set(values))


def test_frontend_like_can_clear_shell_env(frontend_like: Callable[..., type[Frontend]]) -> None:
    assert frontend_like(Pi, shell_env=None).shell_env is None
