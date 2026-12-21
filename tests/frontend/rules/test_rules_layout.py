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

if TYPE_CHECKING:
    from collections.abc import Callable

    FrontendLike = Callable[..., type[Frontend]]


@pytest.mark.parametrize("frontend", [Pi, Codex, Antigravity, Opencode])
def test_frontends_that_join_every_rule_use_agents_md(frontend: type[Frontend]) -> None:
    assert frontend.rules_layout.joined_file == "AGENTS.md"
    assert not frontend.rules_layout.scoped_apart


def test_claude_code_joins_rules_into_llm_prompts_md() -> None:
    assert ClaudeCode.rules_layout.joined_file == "llm-prompts.md"


def test_claude_code_keeps_a_path_scoped_rule_apart() -> None:
    assert ClaudeCode.rules_layout.scoped_apart


def test_a_frontend_with_no_joined_file_writes_one_file_per_rule(frontend_like: FrontendLike) -> None:
    unset = frontend_like(Pi, rules_layout=Frontend.rules_layout)
    assert Kiro.rules_layout.joined_file is None
    assert unset.rules_layout.joined_file is None


def test_pi_maps_each_role_to_its_rule_bundle_file() -> None:
    assert dict(Pi.role_bundle_files) == {
        "main": "AGENTS.md",
        "delegate": "AGENTS.delegate.md",
        "reader": "AGENTS.reader.md",
        "writer": "AGENTS.writer.md",
    }


def test_role_bundle_files_add_the_role_bundles_capability(frontend_like: FrontendLike) -> None:
    like = frontend_like(Pi, capabilities=frozenset(), role_bundle_files={"main": "RULES.md"})
    assert FrontendCapability.ROLE_BUNDLES in like.capabilities


def test_no_role_bundle_files_means_no_role_bundles_capability(frontend_like: FrontendLike) -> None:
    like = frontend_like(Pi, role_bundle_files={})
    assert FrontendCapability.ROLE_BUNDLES not in like.capabilities


def test_every_frontend_has_role_bundles_exactly_when_it_has_role_bundle_files(
    shipped_frontend: type[Frontend],
) -> None:
    has_files = bool(shipped_frontend.role_bundle_files)
    assert shipped_frontend.supports(FrontendCapability.ROLE_BUNDLES) == has_files
