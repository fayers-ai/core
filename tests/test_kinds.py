from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

import fai_core
from fai_core import CommonCapability, Definition, Model, ModelProvider, Notifier, OperatingSystem, Terminal

if TYPE_CHECKING:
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
    "Terminal",
    "OperatingSystem",
]


def test_every_definition_kind_has_a_base_class() -> None:
    for kind in KINDS:
        assert issubclass(getattr(fai_core, kind), Definition), kind


class ExampleProvider(ModelProvider):
    name = "example"


class Frontier(Model):
    capabilities = frozenset({CommonCapability.SUBAGENTS})


class Large(Frontier):
    provider = ExampleProvider


class LargeNext(Large):
    name = "large-next"


def test_model_inherits_capabilities_and_provider_from_its_parent() -> None:
    assert LargeNext.has(CommonCapability.SUBAGENTS)
    assert LargeNext.provider is ExampleProvider


@pytest.mark.parametrize("kind", [Notifier, Terminal, OperatingSystem])
def test_a_multi_word_class_name_derives_a_kebab_case_name(kind: type[DerivedName]) -> None:
    multi_word: type[DerivedName] = type("MultiWordExample", (kind,), {})

    assert multi_word.name == "multi-word-example"
