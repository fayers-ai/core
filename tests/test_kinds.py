from __future__ import annotations

import pytest

import fai_core
from fai_core import (
    CI,
    CodeHost,
    CodeReview,
    Definition,
    FrontendCapability,
    IssueTracker,
    Model,
    ModelAuthor,
    ModelCapability,
    ModelProvider,
    Notifier,
    OperatingSystem,
    Terminal,
)
from fai_core.definition import DerivedName

KINDS = [
    "Frontend",
    "ModelProvider",
    "Model",
    "CodeHost",
    "CI",
    "CodeReview",
    "IssueTracker",
    "ReleaseTarget",
    "TelemetryBackend",
    "Notifier",
    "Multiplexer",
    "Terminal",
    "OperatingSystem",
]


def test_every_definition_kind_has_a_base_class() -> None:
    for kind in KINDS:
        assert issubclass(getattr(fai_core, kind), Definition), kind


class ExampleProvider(ModelProvider):
    name = "example"


class Frontier(Model):
    capabilities = frozenset({ModelCapability.THINKING})


class Large(Frontier):
    author = ModelAuthor.OPENAI
    providers = frozenset({ExampleProvider})


class LargeNext(Large):
    name = "large-next"


def test_model_inherits_capabilities_author_and_providers_from_its_parent() -> None:
    assert LargeNext.has(ModelCapability.THINKING)
    assert LargeNext.author is ModelAuthor.OPENAI
    assert LargeNext.providers == {ExampleProvider}


@pytest.mark.parametrize("kind", [Notifier, Terminal, OperatingSystem])
def test_a_multi_word_class_name_derives_a_kebab_case_name(kind: type[DerivedName]) -> None:
    multi_word: type[DerivedName] = type("MultiWordExample", (kind,), {})

    assert multi_word.name == "multi-word-example"


def test_a_kind_base_using_plain_derived_name_stays_unnamed_while_its_definitions_are_named() -> None:
    class Widget(DerivedName, Definition):
        pass

    class BlueWidget(Widget):
        pass

    assert not hasattr(Widget, "name")
    assert BlueWidget.name == "blue-widget"


def test_a_kind_without_its_own_capability_enum_rejects_any_capability() -> None:
    with pytest.raises(TypeError):
        type("Hooked", (Notifier,), {"capabilities": frozenset({FrontendCapability.HOOKS})})


@pytest.mark.parametrize("kind", [CodeHost, CI, CodeReview, IssueTracker])
@pytest.mark.parametrize(
    ("class_name", "name"),
    [
        ("AcmeHub", "acmehub"),
        ("AcmeLab", "acmelab"),
        ("AcmeHubPullRequests", "acmehub-pull-requests"),
        ("Widget", "widget"),
    ],
)
def test_a_dev_kind_keeps_a_brand_name_in_one_word(kind: type[Definition], class_name: str, name: str) -> None:
    branded: type[Definition] = type(class_name, (kind,), {})

    assert branded.name == name


@pytest.mark.parametrize("kind", [CodeHost, CI, CodeReview, IssueTracker])
def test_a_dev_kind_base_class_has_no_name_of_its_own(kind: type[Definition]) -> None:
    assert "name" not in kind.__dict__
    assert not hasattr(kind, "name")
