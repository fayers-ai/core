from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from fai_core import Frontend, FrontendCapability
from fai_core.definitions.ai.frontends.antigravity import Antigravity
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.codex import Codex
from fai_core.definitions.ai.frontends.kiro import Kiro
from fai_core.definitions.ai.frontends.opencode import Opencode
from fai_core.definitions.ai.frontends.pi import Pi
from fai_core.kinds.frontend.enums import HookInstall

if TYPE_CHECKING:
    from collections.abc import Callable


@pytest.mark.parametrize("frontend", [ClaudeCode, Codex, Antigravity, Opencode], ids=lambda cls: cls.name)
def test_hooks_install_after_the_prompts_install(frontend: type[Frontend]) -> None:
    assert frontend.hook_install is HookInstall.AFTER_INSTALL


def test_pi_installs_hooks_inside_the_prompts_install() -> None:
    assert Pi.hook_install is HookInstall.IN_INSTALL


def test_kiro_installs_hooks_from_an_agent_config_file() -> None:
    assert Kiro.hook_install is HookInstall.AGENT_CONFIG


def test_a_frontend_without_hooks_has_no_hook_install_method(frontend_like: Callable[..., type[Frontend]]) -> None:
    frontend = frontend_like(Pi, parse_event=Frontend.parse_event, hook_install=None)
    assert frontend.hook_install is None


def test_only_kiro_has_an_agent_config_path(shipped_frontend: type[Frontend]) -> None:
    if shipped_frontend is Kiro:
        pytest.skip("Kiro is the one frontend with an agent config path")
    assert shipped_frontend.agent_config_path is None


def test_a_frontend_has_a_hook_install_method_exactly_when_it_has_hooks(shipped_frontend: type[Frontend]) -> None:
    has_hooks = FrontendCapability.HOOKS in shipped_frontend.capabilities
    assert (shipped_frontend.hook_install is not None) is has_hooks
