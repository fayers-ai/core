"""The frontend kind."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar
import warnings

from fai_core.definition import Definition
from fai_core.kinds.frontend.enums import FrontendCapability, ToolRole
from fai_core.kinds.frontend.fai_tool import DeprecatedTools

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from fai_core.capability import Capability
    from fai_core.hooks.event import HookEvent
    from fai_core.kinds.frontend.enums import ConditionKind, FileFormat, ForkParam, HookInstall, InstallKind
    from fai_core.kinds.frontend.fai_tool import FaiTool
    from fai_core.kinds.llm.model import Model
    from fai_core.kinds.llm.model_author import ModelAuthor
    from fai_core.kinds.llm.model_provider import ModelProvider


def expand_home(home: Path, value: str) -> Path:
    """Resolve a leading `~` in `value` against `home`.

    Returns:
        The expanded path.
    """
    if value == "~" or value.startswith("~/"):
        return home / value[2:]
    return Path(value)


class McpConfigBase(StrEnum):
    """The directory an MCP config path is relative to."""

    FRONTEND_DIR = "frontend_dir"
    """The frontend's base directory, which an environment override can move."""
    HOME = "home"
    """The home directory."""


@dataclass(frozen=True)
class McpConfig:
    """Where and how a frontend stores its MCP server registrations."""

    path: str
    """The config file, relative to `base`."""
    format: FileFormat
    """The file format."""
    servers_key: tuple[str, ...]
    """The key path to the server table inside the file."""
    base: McpConfigBase = McpConfigBase.FRONTEND_DIR
    """The directory `path` is relative to."""


@dataclass(frozen=True)
class McpToolNaming:
    """How a frontend names the tool of an MCP server."""

    prefix: str
    """The text before the server name."""
    separator: str
    """The text between the server name and the tool name."""


@dataclass(frozen=True)
class AgentDialect:
    """How a frontend reads agent files, which are written in Claude Code's agent frontmatter."""

    spawn_tool: str
    """The spawn tool name inside the frontend's agent files."""
    keys: Mapping[str, str | None] | None = None
    """The native key per source key, or None for a dropped key. None means every key is kept as it is."""

    def native_key(self, key: str) -> str | None:
        """Return the native frontmatter key for a source key.

        Returns:
            The same key when kept, the new key when renamed, None when dropped.

        Raises:
            ValueError: If the dialect neither keeps, renames nor drops the key.
        """
        if self.keys is None:
            return key
        if key not in self.keys:
            msg = f"unknown agent key {key!r}"
            raise ValueError(msg)
        return self.keys[key]


class RuleFrontmatter(ABC):
    """How a frontend writes the frontmatter of a rule file."""

    @abstractmethod
    def render(self, frontmatter: Mapping[str, str]) -> str:
        """Turn a rule's generic frontmatter keys into the frontend's native block.

        Returns:
            The block from the opening `---` line to the closing one, with a trailing newline.
            An empty string when the rule needs none.
        """


@dataclass(frozen=True)
class RulesLayout:
    """How a frontend's rule files are laid out on disk."""

    joined_file: str | None = None
    """The file name every joined rule goes into. None means one file per rule."""
    scoped_apart: bool = False
    """Whether a path-scoped rule stays its own file instead of joining."""


@dataclass(frozen=True)
class CliFacts:
    """The command line of a frontend."""

    binary: str
    """The CLI command name."""
    npm_package: str | None = None
    """The npm package that installs the CLI."""
    tools_flag: str | None = None
    """The flag that limits a headless run to a comma-separated tool list."""
    headless_flags: tuple[str, ...] = ()
    """The extra arguments a headless run that edits files needs."""
    list_models: tuple[str, ...] = ()
    """The arguments after the binary that print the model list. Empty when the CLI has none."""


class Frontend(Definition):
    """An agent frontend that fai installs into."""

    capability_type = FrontendCapability
    condition_kinds: ClassVar[frozenset[ConditionKind]] = frozenset()
    display_name: ClassVar[str]
    """The name a reader sees, such as "Claude Code"."""
    rules_label: ClassVar[str]
    """What the frontend calls its rule files, such as "steering files"."""
    base_path: ClassVar[str]
    """The root install directory, relative to the home directory."""
    base_dir_env: ClassVar[str | None] = None
    """The environment variable that replaces the base directory."""
    shell_env: ClassVar[str | None] = None
    """The environment variable the frontend sets in every shell it starts. None means the frontend sets none."""
    install_subdirs: ClassVar[Mapping[InstallKind, str]] = {}
    """Install directory per content kind, relative to the base directory. Empty means the base itself."""
    install_paths: ClassVar[Mapping[InstallKind, str]] = {}
    """Install directory per content kind, relative to the home directory. Derived from `base_path`."""
    formats: ClassVar[frozenset[FileFormat]] = frozenset()
    """File formats the frontend reads."""
    rules_size_limit: ClassVar[int | None] = None
    """The byte size at which the frontend truncates its rules file. None means it reads the whole file."""
    rule_frontmatter: ClassVar[RuleFrontmatter | None] = None
    """How the frontend writes rule file frontmatter. None means its rule files have none."""
    mcp_config: ClassVar[McpConfig | None] = None
    """The MCP server config. Setting it adds the MCP_SERVERS capability."""
    agent_dialect: ClassVar[AgentDialect | None] = None
    """How the frontend reads agent files. None means it installs none."""
    mcp_tool_naming: ClassVar[McpToolNaming | None] = None
    """How the frontend names an MCP server tool. None means it has no MCP tool naming."""
    native_tools: ClassVar[Mapping[ToolRole, str]] = {}
    """Each tool role the frontend has, mapped to its own tool name. A role it lacks is absent."""
    workflow_script_arg: ClassVar[str | None] = None
    """The argument name that passes a script path to the workflow tool."""
    code_mode_env: ClassVar[str | None] = None
    """The environment variable that turns code mode on. None means code mode is always on where declared."""
    fork_params: ClassVar[frozenset[ForkParam]] = frozenset()
    """The options the frontend accepts when it starts a delegate."""
    settings_file: ClassVar[str | None] = None
    """The user settings file, relative to the base directory. None means the frontend has none."""
    builtin_subagents: ClassVar[tuple[str, ...]] = ()
    """The subagent type names the frontend ships."""
    task_list_env: ClassVar[str | None] = None
    """The environment variable that turns the task list on."""
    tools: ClassVar[DeprecatedTools] = DeprecatedTools(frozenset())
    """The fai tools the frontend gives the agent. Deprecated: it goes in fai-core 0.10.0."""
    session_env_keys: ClassVar[tuple[str, ...]] = ()
    """Environment variables holding the session id, in priority order, for hook payloads that omit it."""
    hook_install: ClassVar[HookInstall | None] = None
    """How the hooks bridge is installed. None means the frontend has no hooks."""
    agent_config_path: ClassVar[str | None] = None
    """The folder of per-agent config files, relative to the home directory."""
    model_providers: ClassVar[frozenset[type[ModelProvider]]] = frozenset()
    """The providers whose models the frontend reaches. Empty means not stated."""
    hook_context_prefix: ClassVar[str | None] = None
    """The heading the frontend puts on hook context text."""
    headless_env: ClassVar[tuple[str, frozenset[str]] | None] = None
    """The environment variable and the values that mark a headless session."""
    rules_layout: ClassVar[RulesLayout] = RulesLayout()
    """How the rule files are laid out."""
    role_bundle_files: ClassVar[Mapping[str, str]] = {}
    """The rule bundle file per role (main, delegate, reader, writer). Setting it adds the ROLE_BUNDLES capability."""

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        derived = set()
        if cls.parse_event is not Frontend.parse_event:
            derived.add(FrontendCapability.HOOKS)
        if cls.condition_kinds:
            derived.add(FrontendCapability.CONDITIONAL_LOADING)
        if cls.mcp_config is not None:
            derived.add(FrontendCapability.MCP_SERVERS)
        if cls.role_bundle_files:
            derived.add(FrontendCapability.ROLE_BUNDLES)
        if ToolRole.SEND_MESSAGE in cls.native_tools:
            derived.add(FrontendCapability.AGENT_MESSAGING)
        cls.capabilities |= derived
        for attr in ("display_name", "rules_label"):
            if not hasattr(cls, attr):
                msg = f"{cls.__name__} must set {attr}"
                raise ValueError(msg)
        if cls.code_mode_env is not None and not cls.has(FrontendCapability.CODE_MODE):
            msg = f"{cls.__name__} sets code_mode_env without the CODE_MODE capability"
            raise ValueError(msg)
        if "install_subdirs" in cls.__dict__:
            cls.install_paths = {kind: str(Path(cls.base_path) / sub) for kind, sub in cls.install_subdirs.items()}

    @classmethod
    def has(cls, capability: Capability) -> bool:
        """Return whether this frontend supports `capability`. Asking for CROSS_PROVIDER_DELEGATES is deprecated."""
        if capability == FrontendCapability.CROSS_PROVIDER_DELEGATES:
            warnings.warn(
                "FrontendCapability.CROSS_PROVIDER_DELEGATES is deprecated and is removed in 0.10.0."
                " Use Frontend.model_authors() instead.",
                DeprecationWarning,
                stacklevel=2,
            )
        return super().has(capability)

    @classmethod
    def reachable_models(cls) -> frozenset[type[Model]]:
        """Return every core model that one of the frontend's `model_providers` serves."""
        from fai_core.discovery import discover  # ruff: ignore[import-outside-top-level]
        from fai_core.kinds.llm.model import Model  # ruff: ignore[import-outside-top-level]

        return frozenset(
            definition
            for definition in discover()
            if issubclass(definition, Model) and definition.providers & cls.model_providers
        )

    @classmethod
    def model_authors(cls) -> frozenset[ModelAuthor]:
        """Return the authors of the models the frontend reaches."""
        return frozenset(model.author for model in cls.reachable_models())

    @classmethod
    def has_tool(cls, tool: type[FaiTool]) -> bool:
        """Return whether the frontend gives the agent `tool`. Deprecated: it goes in fai-core 0.10.0."""
        warnings.warn("Frontend.has_tool is deprecated and goes in fai-core 0.10.0", DeprecationWarning, stacklevel=2)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            return tool in cls.tools

    @classmethod
    def cli(cls) -> CliFacts:
        """Return the frontend's CLI facts. The binary defaults to the frontend's name."""
        return CliFacts(binary=cls.name)

    @classmethod
    def tool_name(cls, role: ToolRole) -> str | None:
        """Return the frontend's native name for `role`, or None when it lacks the role."""
        return cls.native_tools.get(role)

    @classmethod
    def mcp_tool_name(cls, server: str, tool: str) -> str:
        """Return the name the frontend gives the tool `tool` of the MCP server `server`.

        Returns:
            The tool name.

        Raises:
            ValueError: If the frontend has no MCP tool naming.
        """
        if cls.mcp_tool_naming is None:
            msg = f"{cls.display_name} has no MCP tool naming"
            raise ValueError(msg)
        return f"{cls.mcp_tool_naming.prefix}{server}{cls.mcp_tool_naming.separator}{tool}"

    @classmethod
    def supports(cls, feature: FrontendCapability | InstallKind) -> bool:
        """Return whether this frontend has the capability or installs the content kind."""
        if isinstance(feature, FrontendCapability):
            return cls.has(feature)
        return feature in cls.install_paths

    @classmethod
    def base_dir_override(cls, home: Path, env: Mapping[str, str]) -> Path | None:
        """Return the base directory an environment variable sets, or None.

        Must be pure. A leading `~` stands for `home`.
        The caller decides when an override applies. A rooted install must pass
        an empty `env`. The caller also treats an override equal to the account
        default as unset.
        """
        value = env.get(cls.base_dir_env, "") if cls.base_dir_env else ""
        return expand_home(home, value) if value else None

    @classmethod
    def mcp_config_path(cls, home: Path, env: Mapping[str, str]) -> Path | None:
        """Return the MCP config file, or None when the frontend has none. Must be pure.

        Takes the same `home` and `env` as `install_dirs`.
        """
        if cls.mcp_config is None:
            return None
        if cls.mcp_config.base is McpConfigBase.HOME:
            return home / cls.mcp_config.path
        return (cls.base_dir_override(home, env) or home / cls.base_path) / cls.mcp_config.path

    @classmethod
    def install_dirs(cls, home: Path, env: Mapping[str, str]) -> Mapping[InstallKind, Path]:
        """Return the install directory per content kind. Must be pure.

        The caller passes the home directory and the environment.
        A rooted install must pass an empty `env`, because overrides apply only
        to account installs. The caller handles the rooted check and the check
        for an override equal to the account default.
        """
        if not cls.install_subdirs or not hasattr(cls, "base_path"):
            return {kind: home / path for kind, path in cls.install_paths.items()}
        base = cls.base_dir_override(home, env) or home / cls.base_path
        return {kind: base / sub for kind, sub in cls.install_subdirs.items()}

    def parse_event(self, payload: Mapping[str, object]) -> HookEvent:
        """Turn one raw hook payload into an event. Must be pure.

        A frontend supports hooks when it overrides this method.
        """
        raise NotImplementedError(f"{type(self).__name__} does not support hooks")


def supporting[F: type[Frontend]](frontends: Iterable[F], feature: FrontendCapability | InstallKind) -> tuple[F, ...]:
    """Return the frontends that support `feature`, in order."""
    return tuple(frontend for frontend in frontends if frontend.supports(feature))
