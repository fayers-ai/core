"""The codex frontend."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from fai_core import FileFormat, Frontend, InstallKind

if TYPE_CHECKING:
    from collections.abc import Mapping


class Codex(Frontend):
    """The codex frontend."""

    name = "codex"

    base_path = ".codex"
    base_dir_env = "CODEX_HOME"

    install_subdirs: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: "",
        InstallKind.SKILLS: "skills",
    }

    formats = frozenset({FileFormat.MARKDOWN, FileFormat.TOML})
