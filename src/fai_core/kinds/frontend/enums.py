"""The enums only frontends use."""

from enum import StrEnum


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
