from __future__ import annotations

from typing import TYPE_CHECKING

from fai_core import Frontend, FrontendCapability
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.pi import Pi

if TYPE_CHECKING:
    from collections.abc import Callable

_FACTS = ("capabilities", "hook_context_prefix", "headless_env")


def test_claude_code_declares_completion_wakes_and_hook_output() -> None:
    assert FrontendCapability.COMPLETION_WAKES in ClaudeCode.capabilities
    assert FrontendCapability.USER_SEES_HOOK_OUTPUT in ClaudeCode.capabilities


def test_claude_code_headless_env() -> None:
    assert ClaudeCode.headless_env == ("CLAUDE_CODE_ENTRYPOINT", frozenset({"sdk-cli", "sdk-ts", "sdk-py"}))


def test_only_pi_has_no_default_shell_timeout(shipped_frontend: type[Frontend]) -> None:
    has_it = FrontendCapability.SHELL_NO_DEFAULT_TIMEOUT in shipped_frontend.capabilities
    assert has_it is (shipped_frontend is Pi)


def test_other_frontends_lack_claude_code_runtime_facts(shipped_frontend: type[Frontend]) -> None:
    if shipped_frontend is ClaudeCode:
        return
    assert FrontendCapability.COMPLETION_WAKES not in shipped_frontend.capabilities
    assert FrontendCapability.USER_SEES_HOOK_OUTPUT not in shipped_frontend.capabilities
    assert shipped_frontend.hook_context_prefix is None
    assert shipped_frontend.headless_env is None


def test_frontend_like_copies_runtime_facts(frontend_like: Callable[..., type[Frontend]]) -> None:
    for original in (ClaudeCode, Pi):
        copy = frontend_like(original)
        for fact in _FACTS:
            assert getattr(copy, fact) == getattr(original, fact)
