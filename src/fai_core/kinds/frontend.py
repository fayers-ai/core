"""The frontend kind and the enums only frontends use."""

from __future__ import annotations

from enum import StrEnum
from typing import TYPE_CHECKING, ClassVar

from fai_core.capability import Capability
from fai_core.definition import Definition

if TYPE_CHECKING:
    from collections.abc import Mapping


class ConditionKind(StrEnum):
    """A condition a frontend can load a definition under."""

    PATH = "path"
    SESSION = "session"


class InstallKind(StrEnum):
    """A kind of content a frontend installs."""

    RULES = "rules"
    SKILLS = "skills"
    AGENTS = "agents"
    WORKFLOWS = "workflows"


class FileFormat(StrEnum):
    """A file format a frontend reads."""

    MARKDOWN = "markdown"
    JSON = "json"
    TOML = "toml"


class Frontend(Definition):
    """An agent frontend that fai installs into."""

    condition_kinds: ClassVar[frozenset[ConditionKind]] = frozenset()
    install_paths: ClassVar[Mapping[InstallKind, str]] = {}
    """Default install directory per content kind, relative to the home directory."""
    formats: ClassVar[frozenset[FileFormat]] = frozenset()
    """File formats the frontend reads."""

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        derived = set()
        if cls.parse_event is not Frontend.parse_event:
            derived.add(Capability.HOOKS)
        if cls.condition_kinds:
            derived.add(Capability.CONDITIONAL_LOADING)
        cls.capabilities |= derived

    def parse_event(self, payload: Mapping[str, object]) -> Mapping[str, object]:
        """Turn one raw hook payload into an event. Must be pure.

        A frontend supports hooks when it overrides this method.
        """
        raise NotImplementedError(f"{type(self).__name__} does not support hooks")
