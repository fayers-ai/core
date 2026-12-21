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
    EXTENSIONS = "extensions"
    PLUGINS = "plugins"
    SEED_SETTINGS = "seed-settings"
    PACKAGES = "packages"
    STATUSLINE = "statusline"
    PERMISSIONS = "permissions"


class FileFormat(StrEnum):
    """A file format a frontend reads."""

    MARKDOWN = "markdown"
    JSON = "json"
    TOML = "toml"


class ToolRole(StrEnum):
    """The job a native tool of a frontend does."""

    SHELL = "shell"
    READ = "read"
    EDIT = "edit"
    WRITE = "write"
    SEARCH = "search"
    FIND = "find"
    SPAWN_AGENT = "spawn-agent"
    ASK_QUESTION = "ask-question"
    WORKFLOW = "workflow"


class ForkParam(StrEnum):
    """An option a frontend accepts when it starts a delegate."""

    AGENT = "agent"
    MODEL = "model"
    BRANCH = "branch"
    BASE = "base"
    TARGET = "target"
    FROM = "from"
    NAME = "name"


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
    """The frontend has a code mode: tools run from a script the model writes, not one tool call at a time."""
    TASK_LIST = "task-list"
    """The frontend has a shared task list that teammates claim from."""
    PLAN_MODE = "plan-mode"
    """The frontend has a read-only planning mode that the user leaves by approving a plan."""
    CROSS_PROVIDER_DELEGATES = "cross-provider-delegates"
    """A delegate can run on another provider's model."""
    CLEAR_COMMAND = "clear-command"
    """The frontend resets its context when `/clear` is sent to it as typed input."""
    THINKING_CONTROL = "thinking-control"
    """The frontend can turn a delegate's thinking off per agent definition."""
