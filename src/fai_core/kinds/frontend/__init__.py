"""The frontend kind and its enums."""

from fai_core.kinds.frontend.enums import (
    ConditionKind,
    FileFormat,
    ForkParam,
    FrontendCapability,
    InstallKind,
    ToolRole,
)
from fai_core.kinds.frontend.fai_tool import FaiTool
from fai_core.kinds.frontend.frontend import Frontend, McpConfig, McpConfigBase, supporting

__all__ = [
    "ConditionKind",
    "FaiTool",
    "FileFormat",
    "ForkParam",
    "Frontend",
    "FrontendCapability",
    "InstallKind",
    "McpConfig",
    "McpConfigBase",
    "ToolRole",
    "supporting",
]
