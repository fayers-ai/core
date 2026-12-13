import pytest

from fai_core import Provider, UnknownDefinitionError, discover, get
from fai_core.definitions.providers import anthropic

SHIPPED = ["amazon-bedrock", "anthropic", "google", "openai"]


def test_discover_returns_every_shipped_provider() -> None:
    assert sorted(d.name for d in discover() if issubclass(d, Provider)) == SHIPPED


def test_get_returns_the_named_provider() -> None:
    assert get(Provider, "anthropic") is anthropic.Anthropic


def test_get_reports_an_unknown_name() -> None:
    with pytest.raises(UnknownDefinitionError, match="no provider named 'nope'"):
        get(Provider, "nope")


def test_get_filters_by_kind() -> None:
    with pytest.raises(UnknownDefinitionError):
        get(Provider, "pi")
