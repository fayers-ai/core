"""The pi frontend."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from fai_core import CommonCapability, ConditionKind, FileFormat, Frontend, InstallKind

if TYPE_CHECKING:
    from collections.abc import Mapping


class Pi(Frontend):
    """The pi frontend."""

    name = "pi"

    capabilities = frozenset({CommonCapability.SUBAGENTS, CommonCapability.ROLE_BUNDLES})

    condition_kinds = frozenset({
        ConditionKind.PATH,
        ConditionKind.ENV,
        ConditionKind.TOOL,
        ConditionKind.CWD,
        ConditionKind.UI_NONE,
    })

    base_path = ".pi/agent"
    base_dir_env = "PI_CODING_AGENT_DIR"

    install_subdirs: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: "",
        InstallKind.SKILLS: "skills",
        InstallKind.AGENTS: "agents",
        InstallKind.WORKFLOWS: "prompts",
    }

    formats = frozenset({FileFormat.MARKDOWN, FileFormat.JSON})
