"""The antigravity frontend."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from fai_core import FileFormat, Frontend, InstallKind

if TYPE_CHECKING:
    from collections.abc import Mapping


class Antigravity(Frontend):
    """The antigravity frontend."""

    name = "antigravity"

    install_paths: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: ".gemini/config",
        InstallKind.SKILLS: ".gemini/config/skills",
    }

    formats = frozenset({FileFormat.MARKDOWN})
