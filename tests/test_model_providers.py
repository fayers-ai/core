from typing import ClassVar, get_type_hints

import pytest

from fai_core import Model, ModelProvider, UnknownDefinitionError, discover, get
from fai_core.definitions.ai.model_providers import anthropic

SHIPPED = ["amazon-bedrock", "anthropic", "google", "openai"]


def test_discover_returns_every_shipped_provider() -> None:
    assert sorted(d.name for d in discover() if issubclass(d, ModelProvider)) == SHIPPED


def test_get_returns_the_named_provider() -> None:
    assert get(ModelProvider, "anthropic") is anthropic.Anthropic


def test_get_reports_an_unknown_name() -> None:
    with pytest.raises(UnknownDefinitionError, match="no modelprovider named 'nope'"):
        get(ModelProvider, "nope")


def test_get_filters_by_kind() -> None:
    with pytest.raises(UnknownDefinitionError):
        get(ModelProvider, "pi")


def test_model_annotations_resolve() -> None:
    assert get_type_hints(Model)["providers"] == ClassVar[frozenset[type[ModelProvider]]]
