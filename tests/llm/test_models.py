from __future__ import annotations

from importlib.metadata import EntryPoint
import sys
from typing import TYPE_CHECKING

import pytest

from fai_core import (
    ENTRY_POINT_GROUP,
    CommonCapability,
    Model,
    UnknownDefinitionError,
    discover,
    get,
)
from fai_core.definitions.model_providers.anthropic import Anthropic
from fai_core.definitions.models.claude.claude import Claude
from fai_core.definitions.models.claude.haiku.v5_5 import ClaudeHaiku55
from fai_core.definitions.models.claude.opus.opus import ClaudeOpus
from fai_core.definitions.models.claude.opus.v5_5 import ClaudeOpus55
from fai_core.definitions.models.claude.sonnet.v5_5 import ClaudeSonnet55
from fai_core.definitions.models.levels import Frontier, Low, Mid

if TYPE_CHECKING:
    from pathlib import Path


def test_model_provider_must_be_a_provider_class() -> None:
    with pytest.raises(TypeError, match="provider must be a ModelProvider"):

        class Bad(Model):
            name = "bad"
            provider = str  # type: ignore[assignment]


def test_model_of_an_unregistered_provider_fails_discovery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "stray.py").write_text(
        "from fai_core import Model, ModelProvider\n"
        "class Stray(ModelProvider):\n    name = 'stray'\n"
        "class Lost(Model):\n    name = 'lost'\n    provider = Stray\n"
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
    assert "provider" in vars(Claude)
    assert "tier" in vars(ClaudeOpus)
    assert "tier" not in vars(opus)
    assert {"version", "id", "has_long_context_variant", "long_context_id"} <= vars(opus).keys()


def test_versions_inherit_family_and_tier_traits() -> None:
    sonnet = get(Model, ClaudeSonnet55.name)
    assert sonnet.tier == "sonnet"
    assert sonnet.provider is Anthropic
    assert sonnet.has(CommonCapability.THINKING)
    assert sonnet.has(CommonCapability.PROMPT_CACHING)
    assert sonnet.has_long_context_variant
    assert sonnet.long_context_id == "claude-sonnet-5-5[1m]"


def test_long_context_id_is_none_without_the_flag() -> None:
    class Plain(Model):
        provider = Anthropic
        family = "x"
        tier = "y"
        version = "1"

    assert Plain.long_context_id is None


def test_long_context_id_can_be_overridden() -> None:
    class Custom(Model):
        provider = Anthropic
        family = "x"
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
