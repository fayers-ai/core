"""The opencode frontend."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from fai_core import Capability, FileFormat, Frontend, InstallKind

if TYPE_CHECKING:
    from collections.abc import Mapping


class Opencode(Frontend):
    """The opencode frontend."""

    name = "opencode"

    capabilities = frozenset({Capability.SUBAGENTS})

    install_paths: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: ".config/opencode",
        InstallKind.SKILLS: ".config/opencode/skills",
    }

    formats = frozenset({FileFormat.MARKDOWN, FileFormat.JSON})
