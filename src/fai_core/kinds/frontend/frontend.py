"""The frontend kind."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar

from fai_core.definition import Definition
from fai_core.kinds.frontend.enums import FrontendCapability

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from fai_core.hooks.event import HookEvent
    from fai_core.kinds.frontend.enums import ConditionKind, FileFormat, InstallKind
    from fai_core.kinds.frontend.fai_tool import FaiTool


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


class Frontend(Definition):
    """An agent frontend that fai installs into."""

    capability_type = FrontendCapability
    condition_kinds: ClassVar[frozenset[ConditionKind]] = frozenset()
    base_path: ClassVar[str]
    """The root install directory, relative to the home directory."""
    base_dir_env: ClassVar[str | None] = None
    """The environment variable that replaces the base directory."""
    install_subdirs: ClassVar[Mapping[InstallKind, str]] = {}
    """Install directory per content kind, relative to the base directory. Empty means the base itself."""
    install_paths: ClassVar[Mapping[InstallKind, str]] = {}
    """Install directory per content kind, relative to the home directory. Derived from `base_path`."""
    formats: ClassVar[frozenset[FileFormat]] = frozenset()
    """File formats the frontend reads."""
    mcp_config: ClassVar[McpConfig | None] = None
    """The MCP server config. Setting it adds the MCP_SERVERS capability."""
    tools: ClassVar[frozenset[type[FaiTool]]] = frozenset()
    session_env_keys: ClassVar[tuple[str, ...]] = ()
    """Environment variables holding the session id, in priority order, for hook payloads that omit it."""
    """The fai tools the frontend gives the agent."""

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        derived = set()
        if cls.parse_event is not Frontend.parse_event:
            derived.add(FrontendCapability.HOOKS)
        if cls.condition_kinds:
            derived.add(FrontendCapability.CONDITIONAL_LOADING)
        if cls.mcp_config is not None:
            derived.add(FrontendCapability.MCP_SERVERS)
        cls.capabilities |= derived
        if "install_subdirs" in cls.__dict__:
            cls.install_paths = {kind: str(Path(cls.base_path) / sub) for kind, sub in cls.install_subdirs.items()}

    @classmethod
    def has_tool(cls, tool: type[FaiTool]) -> bool:
        """Return whether the frontend gives the agent `tool`."""
        return tool in cls.tools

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
