import fai_core
from fai_core import Capability, Definition, Model, ModelProvider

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
    capabilities = frozenset({Capability.SUBAGENTS})


class Large(Frontier):
    provider = ExampleProvider


class LargeNext(Large):
    name = "large-next"


def test_model_inherits_capabilities_and_provider_from_its_parent() -> None:
    assert LargeNext.has(Capability.SUBAGENTS)
    assert LargeNext.provider is ExampleProvider
