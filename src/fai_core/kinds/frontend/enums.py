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
    BACKGROUND_PROCESSES = "background-processes"
    """The frontend can run and watch long-running commands in the background while the agent keeps working."""
    PROCESS_TOOL = "process-tool"
    """The frontend has a `process` tool that starts, lists, stops and reads background commands."""
    DEFERRED_TOOL_LOADING = "deferred-tool-loading"
    """The frontend defers some tool schemas and loads them on demand with a tool-search call."""
    AGENT_MESSAGING = "agent-messaging"
    """The frontend can send a message to another named agent session."""
    BACKGROUND_SESSIONS = "background-sessions"
    """The frontend runs unattended background sessions that get a job directory."""
    CODE_MODE = "code-mode"
    """The frontend has an opt-in Code Mode.

    Tools run from a `REPL` script.
    The main session waits with a `Poll` tool that ends before the prompt cache expires.
    """
