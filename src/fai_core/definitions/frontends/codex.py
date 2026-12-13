"""The codex frontend."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from fai_core import FileFormat, Frontend, InstallKind

if TYPE_CHECKING:
    from collections.abc import Mapping


class Codex(Frontend):
    """The codex frontend."""

    name = "codex"

    install_paths: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: ".codex",
        InstallKind.SKILLS: ".codex/skills",
    }

    formats = frozenset({FileFormat.MARKDOWN, FileFormat.TOML})
