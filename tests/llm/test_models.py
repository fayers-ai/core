from __future__ import annotations

from importlib.metadata import EntryPoint
import sys
from typing import TYPE_CHECKING

import pytest

from fai_core import (
    ENTRY_POINT_GROUP,
    Model,
    ModelAuthor,
    ModelCapability,
    ModelTrait,
    UnknownDefinitionError,
    discover,
    get,
)
from fai_core.definitions.ai.model_providers.amazon_bedrock import AmazonBedrock
from fai_core.definitions.ai.model_providers.anthropic import Anthropic
from fai_core.definitions.ai.model_providers.openai import OpenAI
from fai_core.definitions.ai.models.claude.claude import Claude
from fai_core.definitions.ai.models.claude.haiku.v5_5 import ClaudeHaiku55
from fai_core.definitions.ai.models.claude.opus.opus import ClaudeOpus
from fai_core.definitions.ai.models.claude.opus.v4_8 import ClaudeOpus48
from fai_core.definitions.ai.models.claude.opus.v5_5 import ClaudeOpus55
from fai_core.definitions.ai.models.claude.sonnet.v5_5 import ClaudeSonnet55
from fai_core.definitions.ai.models.levels import Frontier, Low, Mid
from fai_core.definitions.ai.models.openai.astra.astra import OpenAIAstra
from fai_core.definitions.ai.models.openai.astra.v6_2 import OpenAIAstra62

if TYPE_CHECKING:
    from pathlib import Path


def test_model_providers_must_be_provider_classes() -> None:
    with pytest.raises(TypeError, match="providers must be a frozenset of ModelProvider"):

        class Bad(Model):
            name = "bad"
            providers = frozenset({str})  # type: ignore[arg-type]


def test_model_author_must_be_a_model_author() -> None:
    with pytest.raises(TypeError, match="author must be a ModelAuthor"):

        class Bad(Model):
            name = "bad"
            author = "acme"  # type: ignore[assignment]


def test_model_without_an_author_fails_discovery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "noauthor.py").write_text("from fai_core import Model\nclass Anon(Model):\n    name = 'anon'\n")
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, "noauthor", raising=False)
    entry = EntryPoint("anon", "noauthor:Anon", ENTRY_POINT_GROUP)
    with pytest.raises(ValueError, match="declares no author"):
        discover(entry_points=[entry])


def test_model_with_an_author_but_no_providers_fails_discovery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "noprov.py").write_text(
        "from fai_core import Model, ModelAuthor\n"
        "class Bare(Model):\n    name = 'bare'\n    author = ModelAuthor.ANTHROPIC\n"
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, "noprov", raising=False)
    entry = EntryPoint("bare", "noprov:Bare", ENTRY_POINT_GROUP)
    with pytest.raises(ValueError, match="no providers"):
        discover(entry_points=[entry])


def test_model_of_an_unregistered_provider_fails_discovery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "stray.py").write_text(
        "from fai_core import Model, ModelAuthor, ModelProvider\n"
        "class Stray(ModelProvider):\n    name = 'stray'\n"
        "class Lost(Model):\n    name = 'lost'\n    author = ModelAuthor.ANTHROPIC\n"
        "    providers = frozenset({Stray})\n"
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, "stray", raising=False)
    entry = EntryPoint("lost", "stray:Lost", ENTRY_POINT_GROUP)
    with pytest.raises(ValueError, match="provider 'stray' is not registered"):
        discover(entry_points=[entry])


def test_shipped_models_are_the_leaf_version_classes() -> None:
    models = [d for d in discover() if issubclass(d, Model)]
    assert models
    for model in models:
        assert "name" in vars(model)
        assert not any(issubclass(other, model) for other in models if other is not model)
        for parent in model.__mro__[1:]:
            if parent is not Model and issubclass(parent, Model):
                assert "name" not in vars(parent)


def test_claude_hierarchy_is_family_then_tier_then_version() -> None:
    opus = get(Model, ClaudeOpus55.name)
    assert [c.__name__ for c in opus.__mro__[:5]] == [
        "ClaudeOpus55",
        "ClaudeOpus",
        "Claude",
        "Frontier",
        "Model",
    ]
    assert {"author", "providers"} <= vars(Claude).keys()
    assert "tier" in vars(ClaudeOpus)
    assert "tier" not in vars(opus)
    assert {"version", "id", "has_long_context_variant", "long_context_id"} <= vars(opus).keys()


def test_versions_inherit_family_and_tier_traits() -> None:
    sonnet = get(Model, ClaudeSonnet55.name)
    assert sonnet.tier == "sonnet"
    assert sonnet.author is ModelAuthor.ANTHROPIC
    assert sonnet.providers == {Anthropic, AmazonBedrock}
    assert sonnet.has(ModelCapability.THINKING)
    assert sonnet.has(ModelCapability.PROMPT_CACHING)
    assert ClaudeSonnet55.has_long_context_variant
    assert sonnet.long_context_id == "claude-sonnet-5-5[1m]"


def test_base_model_has_no_long_context_default() -> None:
    class Plain(Model):
        author = ModelAuthor.ANTHROPIC
        providers = frozenset({Anthropic})
        family = "x"
        tier = "y"
        version = "1"
        id = "x-y-1"
        has_long_context_variant = True

    assert Plain.long_context_id is None


def test_long_context_id_can_be_overridden() -> None:
    class Custom(Claude):
        tier = "y"
        version = "1"
        has_long_context_variant = True
        long_context_id = "x-y-1-long"

    assert Custom.long_context_id == "x-y-1-long"


def test_each_tier_sits_at_its_level() -> None:
    levels = {ClaudeHaiku55.name: Low, ClaudeSonnet55.name: Mid, ClaudeOpus55.name: Frontier}
    for name, level in levels.items():
        model = get(Model, name)
        assert issubclass(model, level)
        assert not any(issubclass(model, other) for other in (Low, Mid, Frontier) if other is not level)


def test_get_reports_an_unknown_model() -> None:
    with pytest.raises(UnknownDefinitionError, match="no model named 'nope'"):
        get(Model, "nope")


def test_id_derives_from_family_tier_and_version_unless_overridden() -> None:
    class Derived(ClaudeOpus):
        version = "9.1"

    class Overridden(ClaudeOpus):
        version = "9.2"
        id = "custom-id"

    assert Derived.id == "claude-opus-9-1"
    assert Overridden.id == "custom-id"
    assert ClaudeOpus55.name == ClaudeOpus55.id


def test_traits_are_declared_per_model() -> None:
    assert ClaudeOpus55.traits == {ModelTrait.INSTRUCTION_FOLLOWING}
    assert ClaudeSonnet55.traits == {ModelTrait.CODING}
    assert ClaudeHaiku55.traits == {ModelTrait.FAST, ModelTrait.THINKING_OFF}
    assert ClaudeOpus48.traits == {ModelTrait.YAPPY}
    assert OpenAIAstra62.traits == {ModelTrait.PROSE}
    assert OpenAIAstra62.id == f"{OpenAI.name}.gpt-6.2-astra"


def test_child_inherits_parent_traits() -> None:
    class Child(ClaudeOpus55):
        version = "9.9"
        traits = frozenset({ModelTrait.CODING})

    assert Child.traits == {ModelTrait.INSTRUCTION_FOLLOWING, ModelTrait.CODING}
    assert ClaudeOpus55.traits == {ModelTrait.INSTRUCTION_FOLLOWING}


def test_traits_must_be_trait_members() -> None:
    with pytest.raises(TypeError, match="traits must be ModelTrait members"):

        class Bad(Model):
            name = "bad"
            traits = frozenset({"fast"})  # type: ignore[arg-type]


def test_trait_values_must_not_overlap_capability_values() -> None:
    assert not {t.value for t in ModelTrait} & {c.value for c in ModelCapability}


def test_every_shipped_model_has_exactly_one_level() -> None:
    models = [d for d in discover() if issubclass(d, Model)]
    assert models
    for model in models:
        assert sum(issubclass(model, level) for level in (Low, Mid, Frontier)) == 1, model.__name__


def test_base_model_does_not_derive_an_id() -> None:
    with pytest.raises(TypeError, match="must set id"):

        class Plain(Model):
            version = "1"


def test_openai_id_is_derived_from_family_tier_and_version() -> None:
    class Derived(OpenAIAstra):
        version = "9.1"

    assert OpenAIAstra62.id == f"{OpenAI.name}.gpt-6.2-astra"
    assert Derived.id == "openai.gpt-9.1-astra"
