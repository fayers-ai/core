"""Base classes for each definition kind."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from fai_core.capability import Capability, ConditionKind, FileFormat, InstallKind
from fai_core.definition import Definition

if TYPE_CHECKING:
    from collections.abc import Mapping


class Frontend(Definition):
    """An agent frontend that fai installs into."""

    condition_kinds: ClassVar[frozenset[ConditionKind]] = frozenset()
    install_paths: ClassVar[Mapping[InstallKind, str]] = {}
    """Default install directory per content kind, relative to the home directory."""
    formats: ClassVar[frozenset[FileFormat]] = frozenset()
    """File formats the frontend reads."""

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        derived = set()
        if cls.parse_event is not Frontend.parse_event:
            derived.add(Capability.HOOKS)
        if cls.condition_kinds:
            derived.add(Capability.CONDITIONAL_LOADING)
        cls.capabilities |= derived

    def parse_event(self, payload: Mapping[str, object]) -> Mapping[str, object]:
        """Turn one raw hook payload into an event. Must be pure.

        A frontend supports hooks when it overrides this method.
        """
        raise NotImplementedError(f"{type(self).__name__} does not support hooks")


class Provider(Definition):
    """A service that serves models."""


class Model(Definition):
    """A model, served by one provider.

    A model class inherits capabilities and traits from its parent model class.
    """

    provider: ClassVar[type[Provider]]


class CodeHost(Definition):
    """A host for code repositories."""


class CI(Definition):
    """A continuous integration system."""


class CodeReview(Definition):
    """A code review system."""


class IssueTracker(Definition):
    """An issue tracker."""


class ReleaseTarget(Definition):
    """A place that releases are published to."""


class TelemetryBackend(Definition):
    """A backend that receives telemetry."""


class Notifier(Definition):
    """A channel that sends notifications."""


class Terminal(Definition):
    """A terminal that agents run in."""


class OperatingSystem(Definition):
    """An operating system that fai runs on."""
