from __future__ import annotations

from typing import TYPE_CHECKING

from fai_core import ForkParam, Frontend
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.pi import Pi

if TYPE_CHECKING:
    from collections.abc import Callable

    FrontendLike = Callable[..., type[Frontend]]


def test_fork_param_is_found_by_the_value_name() -> None:
    assert ForkParam("name") is ForkParam.NAME


def test_claude_code_fork_params_contain_name() -> None:
    assert ForkParam.NAME in ClaudeCode.fork_params


def test_no_other_shipped_frontend_has_the_name_fork_param(shipped_frontend: type[Frontend]) -> None:
    if shipped_frontend.name == ClaudeCode.name:
        return
    assert ForkParam.NAME not in shipped_frontend.fork_params


def test_pi_fork_params_are_every_member_but_name() -> None:
    assert Pi.fork_params == frozenset(ForkParam) - {ForkParam.NAME}


def test_frontend_like_with_empty_fork_params_builds_a_class_with_none(frontend_like: FrontendLike) -> None:
    assert frontend_like(ClaudeCode, fork_params=frozenset()).fork_params == frozenset()
