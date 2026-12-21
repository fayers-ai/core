"""Base classes for each definition kind, one module per kind."""

from fai_core.kinds.dev.ci import CI
from fai_core.kinds.dev.code_host import CodeHost, CodeHostName
from fai_core.kinds.dev.code_review import CodeReview
from fai_core.kinds.dev.issue_tracker import IssueTracker
from fai_core.kinds.dev.release_target import ReleaseTarget
from fai_core.kinds.frontend import (
    AgentDialect,
    CliFacts,
    ConditionKind,
    FaiTool,
    FileFormat,
    ForkParam,
    Frontend,
    FrontendCapability,
    HookInstall,
    InstallKind,
    McpConfig,
    McpConfigBase,
    McpToolNaming,
    RuleFrontmatter,
    RulesLayout,
    ToolRole,
    supporting,
)
from fai_core.kinds.host.multiplexer import Multiplexer
from fai_core.kinds.host.operating_system import OperatingSystem
from fai_core.kinds.host.terminal import Terminal
from fai_core.kinds.llm.model import Model, ModelCapability, ModelTrait
from fai_core.kinds.llm.model_author import ModelAuthor
from fai_core.kinds.llm.model_provider import ModelProvider
from fai_core.kinds.signal.notifier import Notifier
from fai_core.kinds.signal.telemetry_backend import TelemetryAuth, TelemetryBackend

# pylint: disable=duplicate-code
__all__ = [
    "CI",
    "AgentDialect",
    "CliFacts",
    "CodeHost",
    "CodeHostName",
    "CodeReview",
    "ConditionKind",
    "FaiTool",
    "FileFormat",
    "ForkParam",
    "Frontend",
    "FrontendCapability",
    "HookInstall",
    "InstallKind",
    "IssueTracker",
    "McpConfig",
    "McpConfigBase",
    "McpToolNaming",
    "Model",
    "ModelAuthor",
    "ModelCapability",
    "ModelProvider",
    "ModelTrait",
    "Multiplexer",
    "Notifier",
    "OperatingSystem",
    "ReleaseTarget",
    "RuleFrontmatter",
    "RulesLayout",
    "TelemetryAuth",
    "TelemetryBackend",
    "Terminal",
    "ToolRole",
    "supporting",
]
# pylint: enable=duplicate-code
