"""The pi frontend."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from fai_core import Capability, ConditionKind, FileFormat, Frontend, InstallKind

if TYPE_CHECKING:
    from collections.abc import Mapping


class Pi(Frontend):
    """The pi frontend."""

    name = "pi"

    capabilities = frozenset({Capability.SUBAGENTS, Capability.ROLE_BUNDLES})

    condition_kinds = frozenset({
        ConditionKind.PATH,
        ConditionKind.ENV,
        ConditionKind.TOOL,
        ConditionKind.CWD,
        ConditionKind.UI_NONE,
    })

    install_paths: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: ".pi/agent",
        InstallKind.SKILLS: ".pi/agent/skills",
        InstallKind.AGENTS: ".pi/agent/agents",
        InstallKind.WORKFLOWS: ".pi/agent/prompts",
    }

    formats = frozenset({FileFormat.MARKDOWN, FileFormat.JSON})
