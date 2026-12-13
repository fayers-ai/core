"""The enums only frontends use."""

from enum import StrEnum

from fai_core.capability import Capability


class ConditionKind(StrEnum):
    """A condition a frontend can load a definition under."""

    PATH = "path"
    SESSION = "session"
    ENV = "env"
    TOOL = "tool"
    CWD = "cwd"
    UI_NONE = "ui:none"

    @property
    def valueless(self) -> bool:
        """Whether the condition carries no value."""
        return self is ConditionKind.UI_NONE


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


class FrontendCapability(Capability):
    """One user-visible behaviour a frontend supports."""

    HOOKS = "hooks"
    SUBAGENTS = "subagents"
    CONDITIONAL_LOADING = "conditional-loading"
    ROLE_BUNDLES = "role-bundles"
    """The frontend loads a separate rule bundle per agent role."""
