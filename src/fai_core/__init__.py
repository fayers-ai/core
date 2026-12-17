"""Shared base classes and definitions for the fai tools."""

from fai_core.capability import Capability, Capable
from fai_core.definition import Definition
from fai_core.discovery import ENTRY_POINT_GROUP, UnknownDefinitionError, discover, get
from fai_core.hooks.event import HookEvent, HookName
from fai_core.kinds import (
    CI,
    CodeHost,
    CodeReview,
    ConditionKind,
    FaiTool,
    FileFormat,
    Frontend,
    FrontendCapability,
    InstallKind,
    IssueTracker,
    McpConfig,
    McpConfigBase,
    Model,
    ModelAuthor,
    ModelCapability,
    ModelProvider,
    ModelTrait,
    Multiplexer,
    Notifier,
    OperatingSystem,
    ReleaseTarget,
    TelemetryAuth,
    TelemetryBackend,
    Terminal,
    supporting,
)
from fai_core.kinds.frontend.conditions import Condition

# pylint: disable=duplicate-code
__all__ = [
    "CI",
    "ENTRY_POINT_GROUP",
    "Capability",
    "Capable",
    "CodeHost",
    "CodeReview",
    "Condition",
    "ConditionKind",
    "Definition",
    "FaiTool",
    "FileFormat",
    "Frontend",
    "FrontendCapability",
    "HookEvent",
    "HookName",
    "InstallKind",
    "IssueTracker",
    "McpConfig",
    "McpConfigBase",
    "Model",
    "ModelAuthor",
    "ModelCapability",
    "ModelProvider",
    "ModelTrait",
    "Multiplexer",
    "Notifier",
    "OperatingSystem",
    "ReleaseTarget",
    "TelemetryAuth",
    "TelemetryBackend",
    "Terminal",
    "UnknownDefinitionError",
    "discover",
    "get",
    "supporting",
]
# pylint: enable=duplicate-code
