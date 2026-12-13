"""The claude-code frontend."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from fai_core import Capability, ConditionKind, FileFormat, Frontend, InstallKind

if TYPE_CHECKING:
    from collections.abc import Mapping


class ClaudeCode(Frontend):
    """The claude-code frontend."""

    name = "claude-code"

    capabilities = frozenset({Capability.SUBAGENTS, Capability.ROLE_BUNDLES})

    condition_kinds = frozenset({ConditionKind.PATH})

    install_paths: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: ".claude/rules",
        InstallKind.AGENTS: ".claude/agents",
        InstallKind.SKILLS: ".claude/skills",
    }

    formats = frozenset({FileFormat.MARKDOWN, FileFormat.JSON})
