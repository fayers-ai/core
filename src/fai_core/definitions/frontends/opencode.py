"""The opencode frontend."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from fai_core import Capability, FileFormat, Frontend, InstallKind
from fai_core.kinds.frontend.frontend import expand_home

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


class Opencode(Frontend):
    """The opencode frontend."""

    name = "opencode"

    capabilities = frozenset({Capability.SUBAGENTS})

    base_path = ".config/opencode"

    install_subdirs: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: "",
        InstallKind.SKILLS: "skills",
    }

    formats = frozenset({FileFormat.MARKDOWN, FileFormat.JSON})

    @classmethod
    def base_dir_override(cls, home: Path, env: Mapping[str, str]) -> Path | None:
        """Return the directory `OPENCODE_CONFIG_DIR` or `XDG_CONFIG_HOME` sets."""
        if value := env.get("OPENCODE_CONFIG_DIR", ""):
            return expand_home(home, value)
        if value := env.get("XDG_CONFIG_HOME", ""):
            return expand_home(home, value) / "opencode"
        return None
