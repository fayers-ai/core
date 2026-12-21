from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from fai_core.definitions.ai.frontends.antigravity import Antigravity
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.codex import Codex
from fai_core.definitions.ai.frontends.kiro import Kiro
from fai_core.definitions.ai.frontends.opencode import Opencode
from fai_core.definitions.ai.frontends.pi import Pi

if TYPE_CHECKING:
    from collections.abc import Callable

    from fai_core import Frontend

_WITHOUT_CLI_FACTS = [Codex, Kiro, Antigravity, Opencode]


@pytest.mark.parametrize("frontend", [Pi, *_WITHOUT_CLI_FACTS], ids=lambda cls: cls.name)
def test_the_cli_binary_defaults_to_the_frontend_name(frontend: type[Frontend]) -> None:
    assert frontend.cli().binary == frontend.name


def test_a_frontend_that_sets_no_cli_facts_uses_its_name_as_the_binary(
    frontend_like: Callable[..., type[Frontend]],
) -> None:
    frontend = frontend_like(Codex)
    assert frontend.cli().binary == frontend.name


def test_claude_code_runs_the_claude_binary() -> None:
    assert ClaudeCode.cli().binary == "claude"


def test_pi_installs_from_its_npm_package() -> None:
    assert Pi.cli().npm_package == "@earendil-works/pi-coding-agent"


def test_pi_lists_models_offline() -> None:
    assert Pi.cli().list_models == ("--offline", "--list-models")


@pytest.mark.parametrize("frontend", [Pi, ClaudeCode], ids=lambda cls: cls.name)
def test_the_tools_flag_limits_a_headless_run(frontend: type[Frontend]) -> None:
    assert frontend.cli().tools_flag == "--tools"


def test_only_claude_code_needs_headless_flags_to_edit_files() -> None:
    assert ClaudeCode.cli().headless_flags == ("--permission-mode", "acceptEdits")
    assert Pi.cli().headless_flags == ()


@pytest.mark.parametrize("frontend", _WITHOUT_CLI_FACTS, ids=lambda cls: cls.name)
def test_a_frontend_with_no_cli_facts_has_empty_extras(frontend: type[Frontend]) -> None:
    cli = frontend.cli()
    assert (cli.npm_package, cli.tools_flag, cli.headless_flags, cli.list_models) == (None, None, (), ())
