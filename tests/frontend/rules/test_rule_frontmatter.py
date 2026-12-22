from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.kiro import Kiro

if TYPE_CHECKING:
    from collections.abc import Callable

    from fai_core import Frontend

    FrontendLike = Callable[..., type[Frontend]]


def _render(frontend: type[Frontend], frontmatter: dict[str, str]) -> str:
    assert frontend.rule_frontmatter is not None
    return frontend.rule_frontmatter.render(frontmatter)


def test_kiro_matches_a_single_glob_with_file_match_inclusion() -> None:
    assert _render(Kiro, {"paths": "**/*.sh"}) == "---\ninclusion: fileMatch\nfileMatchPattern: '**/*.sh'\n---\n"


def test_kiro_matches_several_globs_with_a_pattern_list() -> None:
    block = _render(Kiro, {"paths": "**/*.sh, **/*.zsh"})

    assert "fileMatchPattern: ['**/*.sh', '**/*.zsh']\n" in block


def test_kiro_explicit_inclusion_wins_over_paths() -> None:
    assert _render(Kiro, {"inclusion": "manual", "paths": "**/*.md"}) == "---\ninclusion: manual\n---\n"


def test_kiro_auto_inclusion_carries_the_name_and_description() -> None:
    block = _render(Kiro, {"inclusion": "auto", "name": "subagents", "description": "Spawn helpers"})

    assert block.splitlines() == ["---", "inclusion: auto", 'name: "subagents"', 'description: "Spawn helpers"', "---"]


def test_kiro_quotes_a_description_that_holds_yaml_syntax() -> None:
    block = _render(Kiro, {"inclusion": "auto", "name": "n", "description": "Spawn: helpers # now"})

    assert 'description: "Spawn: helpers # now"' in block.splitlines()


def test_claude_code_lists_each_glob_as_a_path() -> None:
    assert _render(ClaudeCode, {"paths": "a/*.py, b/*.py"}) == '---\npaths:\n  - "a/*.py"\n  - "b/*.py"\n---\n'


@pytest.mark.parametrize("frontend", [Kiro, ClaudeCode], ids=lambda cls: cls.name)
def test_a_rule_with_no_keys_needs_no_frontmatter(frontend: type[Frontend]) -> None:
    assert _render(frontend, {}) == ""


def test_claude_code_ignores_keys_it_has_no_form_for() -> None:
    assert _render(ClaudeCode, {"inclusion": "manual"}) == ""


def test_other_frontends_have_no_rule_frontmatter(shipped_frontend: type[Frontend]) -> None:
    if shipped_frontend in {Kiro, ClaudeCode}:
        pytest.skip("declares rule frontmatter")

    assert shipped_frontend.rule_frontmatter is None


def test_a_frontend_that_sets_no_rule_frontmatter_has_none(frontend_like: FrontendLike) -> None:
    assert frontend_like(Kiro, rule_frontmatter=None).rule_frontmatter is None
