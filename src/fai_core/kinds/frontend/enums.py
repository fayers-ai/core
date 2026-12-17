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
    """A kind of content a frontend installs.

    `WORKFLOWS` is deprecated. Skills replace it. It will be removed in 0.3.0.
    """

    RULES = "rules"
    SKILLS = "skills"
    AGENTS = "agents"
    WORKFLOWS = "workflows"  # Deprecated: use SKILLS. To be removed in 0.3.0.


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
    MCP_SERVERS = "mcp-servers"
    """The frontend registers MCP servers in a config file."""


class FaiTool(StrEnum):
    """A tool the fai setup gives the agent, named as the agent calls it.

    A frontend lists the ones it provides in `Frontend.tools`.
    """

    WORK = "work"
    """Track the asks the agent works on."""
    ASKS = "asks"
    """Pin the questions that wait on the user."""
    FORK = "fork"
    """Start a delegate in its own context."""
    FORK_RESUME = "fork_resume"
    """Send a finished delegate back to work."""
    FORK_STEER = "fork_steer"
    """Steer a running delegate."""
    FORK_LIST = "fork_list"
    """List the delegates."""
    COMPACT_NOW = "compact_now"
    """Compact the session context."""
    CONSULT = "consult"
    """Get a second opinion from a fresh context."""
    PROCESS = "process"
    """Run and watch long-running background commands."""
