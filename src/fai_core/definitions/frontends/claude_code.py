"""The claude-code frontend."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from fai_core import ConditionKind, FileFormat, Frontend, FrontendCapability, InstallKind

if TYPE_CHECKING:
    from collections.abc import Mapping


class ClaudeCode(Frontend):
    """The claude-code frontend."""

    name = "claude-code"

    capabilities = frozenset({FrontendCapability.SUBAGENTS, FrontendCapability.ROLE_BUNDLES})

    condition_kinds = frozenset({ConditionKind.PATH})

    base_path = ".claude"
    base_dir_env = "CLAUDE_CONFIG_DIR"

    install_subdirs: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: "rules",
        InstallKind.AGENTS: "agents",
        InstallKind.SKILLS: "skills",
    }

    formats = frozenset({FileFormat.MARKDOWN, FileFormat.JSON})
