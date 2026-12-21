from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from fai_core import InstallKind, supporting
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.pi import Pi

if TYPE_CHECKING:
    from collections.abc import Callable

    from fai_core import Frontend

    FrontendLike = Callable[..., type[Frontend]]

HOME = Path("/home/u")


def _kinds(*names: str) -> tuple[InstallKind, ...]:
    return tuple(InstallKind[name] for name in names)


def test_pi_installs_extensions_seed_settings_and_packages_under_its_base_directory() -> None:
    dirs = Pi.install_dirs(HOME, {})
    assert dirs[InstallKind.EXTENSIONS] == HOME / ".pi/agent/extensions"
    assert dirs[InstallKind.SEED_SETTINGS] == HOME / ".pi/agent"
    assert dirs[InstallKind.PACKAGES] == HOME / ".pi/agent/npm/node_modules"


def test_claude_code_installs_plugins_statusline_and_permissions_under_its_base_directory() -> None:
    dirs = ClaudeCode.install_dirs(HOME, {})
    assert dirs[InstallKind.PLUGINS] == HOME / ".claude/skills"
    assert dirs[InstallKind.STATUSLINE] == HOME / ".claude"
    assert dirs[InstallKind.PERMISSIONS] == HOME / ".claude"


def test_pi_plugin_content_follows_the_agent_dir_override() -> None:
    dirs = Pi.install_dirs(HOME, {"PI_CODING_AGENT_DIR": str(HOME / "alt")})
    assert dirs[InstallKind.EXTENSIONS] == HOME / "alt/extensions"


def test_only_the_frontend_that_installs_a_plugin_content_kind_supports_it(shipped_frontend: type[Frontend]) -> None:
    for kind in _kinds("EXTENSIONS", "SEED_SETTINGS", "PACKAGES"):
        assert (shipped_frontend in supporting([shipped_frontend], kind)) is (shipped_frontend is Pi)
    for kind in _kinds("PLUGINS", "STATUSLINE", "PERMISSIONS"):
        assert (shipped_frontend in supporting([shipped_frontend], kind)) is (shipped_frontend is ClaudeCode)


def test_a_frontend_that_sets_no_plugin_content_kinds_supports_none_of_them(frontend_like: FrontendLike) -> None:
    bare = frontend_like(Pi, install_subdirs={InstallKind.RULES: ""})
    assert not any(
        bare.supports(kind)
        for kind in _kinds("EXTENSIONS", "SEED_SETTINGS", "PACKAGES", "PLUGINS", "STATUSLINE", "PERMISSIONS")
    )


def test_the_content_kinds_keep_their_folders() -> None:
    pi = Pi.install_dirs(HOME, {})
    assert pi[InstallKind.RULES] == HOME / ".pi/agent"
    assert pi[InstallKind.SKILLS] == HOME / ".pi/agent/skills"
    assert pi[InstallKind.AGENTS] == HOME / ".pi/agent/agents"
    assert pi[InstallKind.WORKFLOWS] == HOME / ".pi/agent/prompts"
    claude = ClaudeCode.install_dirs(HOME, {})
    assert claude[InstallKind.RULES] == HOME / ".claude/rules"
    assert claude[InstallKind.AGENTS] == HOME / ".claude/agents"
    assert claude[InstallKind.SKILLS] == HOME / ".claude/skills"
