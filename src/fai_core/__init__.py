"""Shared base classes and definitions for the fai tools."""

from fai_core.capability import Capability, ConditionKind
from fai_core.definition import Definition
from fai_core.kinds import (
    CI,
    CodeHost,
    CodeReview,
    Frontend,
    IssueTracker,
    Model,
    Notifier,
    OperatingSystem,
    Provider,
    ReleaseTarget,
    TelemetryBackend,
    Terminal,
)

__all__ = [
    "CI",
    "Capability",
    "CodeHost",
    "CodeReview",
    "ConditionKind",
    "Definition",
    "Frontend",
    "IssueTracker",
    "Model",
    "Notifier",
    "OperatingSystem",
    "Provider",
    "ReleaseTarget",
    "TelemetryBackend",
    "Terminal",
]
