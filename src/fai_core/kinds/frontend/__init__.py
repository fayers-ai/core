"""The frontend kind and its enums."""

from fai_core.kinds.frontend.enums import ConditionKind, FileFormat, FrontendCapability, InstallKind
from fai_core.kinds.frontend.fai_tool import FaiTool
from fai_core.kinds.frontend.frontend import Frontend, McpConfig, McpConfigBase, supporting

__all__ = [
    "ConditionKind",
    "FaiTool",
    "FileFormat",
    "Frontend",
    "FrontendCapability",
    "InstallKind",
    "McpConfig",
    "McpConfigBase",
    "supporting",
]
