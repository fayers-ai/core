"""The kiro frontend."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from fai_core import ConditionKind, FileFormat, Frontend, InstallKind

if TYPE_CHECKING:
    from collections.abc import Mapping


class Kiro(Frontend):
    """The kiro frontend."""

    name = "kiro"

    condition_kinds = frozenset({ConditionKind.PATH})

    base_path = ".kiro"
    base_dir_env = "KIRO_HOME"

    install_subdirs: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: "steering",
        InstallKind.SKILLS: "skills",
    }

    formats = frozenset({FileFormat.MARKDOWN, FileFormat.JSON})
