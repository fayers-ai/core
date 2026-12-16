from pathlib import Path
from typing import ClassVar

import pytest

from fai_core import (
    FaiTool,
    FileFormat,
    Frontend,
    FrontendCapability,
    InstallKind,
    discover,
    supporting,
)
from fai_core.definitions.ai.frontends.antigravity import Antigravity
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.codex import Codex
from fai_core.definitions.ai.frontends.kiro import Kiro
from fai_core.definitions.ai.frontends.opencode import Opencode
from fai_core.definitions.ai.frontends.pi import Pi

SHIPPED = ["antigravity", "claude-code", "codex", "kiro", "opencode", "pi"]


def _frontends() -> dict[str, type[Frontend]]:
    return {d.name: d for d in discover() if issubclass(d, Frontend)}


def test_discover_returns_every_shipped_frontend() -> None:
    assert sorted(_frontends()) == SHIPPED


def test_pi_install_dirs_follow_the_agent_dir_override() -> None:
    pi = Pi
    assert pi.formats == {FileFormat.MARKDOWN, FileFormat.JSON}
    home = Path("/home/u")
    assert pi.install_dirs(home, {})[InstallKind.SKILLS] == home / ".pi/agent/skills"
    env = {"PI_CODING_AGENT_DIR": "/data/pi"}
    dirs = pi.install_dirs(home, env)
    assert dirs[InstallKind.RULES] == Path("/data/pi")
    assert dirs[InstallKind.WORKFLOWS] == Path("/data/pi/prompts")
    assert pi.install_dirs(home, {"PI_CODING_AGENT_DIR": "~/x"})[InstallKind.RULES] == home / "x"
    assert pi.install_dirs(home, {"PI_CODING_AGENT_DIR": ""})[InstallKind.RULES] == home / ".pi/agent"


def test_opencode_install_dirs_follow_the_config_dir_overrides() -> None:
    opencode = Opencode
    assert opencode.formats == {FileFormat.MARKDOWN}
    home = Path("/home/u")
    assert opencode.install_dirs(home, {})[InstallKind.RULES] == home / ".config/opencode"
    xdg = {"XDG_CONFIG_HOME": "/xdg"}
    assert opencode.install_dirs(home, xdg)[InstallKind.SKILLS] == Path("/xdg/opencode/skills")
    both = {**xdg, "OPENCODE_CONFIG_DIR": "~/oc"}
    assert opencode.install_dirs(home, both)[InstallKind.RULES] == home / "oc"


def test_claude_code_install_dirs_follow_the_config_dir_override() -> None:
    claude = ClaudeCode
    home = Path("/home/u")
    assert claude.install_dirs(home, {})[InstallKind.AGENTS] == home / ".claude/agents"
    dirs = claude.install_dirs(home, {"CLAUDE_CONFIG_DIR": "/data/c"})
    assert dirs[InstallKind.RULES] == Path("/data/c/rules")
    assert dirs[InstallKind.AGENTS] == Path("/data/c/agents")
    assert dirs[InstallKind.SKILLS] == Path("/data/c/skills")


def test_codex_install_dirs_follow_the_home_override() -> None:
    codex = Codex
    home = Path("/home/u")
    dirs = codex.install_dirs(home, {"CODEX_HOME": "~/cx"})
    assert dirs[InstallKind.RULES] == home / "cx"
    assert dirs[InstallKind.SKILLS] == home / "cx/skills"


def test_kiro_install_dirs_follow_the_home_override() -> None:
    kiro = Kiro
    dirs = kiro.install_dirs(Path("/home/u"), {"KIRO_HOME": "/data/k"})
    assert dirs[InstallKind.RULES] == Path("/data/k/steering")
    assert dirs[InstallKind.SKILLS] == Path("/data/k/skills")


def test_antigravity_ignores_environment_overrides() -> None:
    antigravity = Antigravity
    home = Path("/home/u")
    env = {"GEMINI_HOME": "/x", "XDG_CONFIG_HOME": "/y"}
    assert antigravity.install_dirs(home, env) == antigravity.install_dirs(home, {})


def test_install_paths_stay_relative_to_the_home_directory() -> None:
    assert Pi.install_paths[InstallKind.SKILLS] == ".pi/agent/skills"
    assert Opencode.install_paths[InstallKind.RULES] == ".config/opencode"


def test_a_frontend_with_only_install_paths_resolves_its_install_dirs() -> None:
    class Custom(Frontend):
        name = "custom"
        install_paths: ClassVar[dict[InstallKind, str]] = {InstallKind.SKILLS: ".custom/skills"}

    assert Custom.install_dirs(Path("/home/u"), {}) == {InstallKind.SKILLS: Path("/home/u/.custom/skills")}


def test_a_frontend_supports_a_capability_or_an_install_kind() -> None:
    assert Pi.supports(FrontendCapability.ROLE_BUNDLES)
    assert Pi.supports(InstallKind.AGENTS)
    assert not Opencode.supports(FrontendCapability.ROLE_BUNDLES)
    assert not Opencode.supports(InstallKind.AGENTS)


def test_supporting_keeps_the_frontends_that_support_a_feature() -> None:
    assert supporting([Opencode, Pi, Codex], FrontendCapability.ROLE_BUNDLES) == (Pi,)


def test_a_frontend_has_the_fai_tools_it_declares() -> None:
    assert Pi.has_tool("work")
    assert ClaudeCode.has_tool(FaiTool.WORK)
    assert not Codex.has_tool("work")


def test_only_pi_has_the_process_and_fork_steer_tools() -> None:
    assert [f for f in (Opencode, Pi, Codex, ClaudeCode) if f.has_tool("process")] == [Pi]
    assert [f for f in (Opencode, Pi, Codex, ClaudeCode) if f.has_tool("fork_steer")] == [Pi]


def test_an_unknown_fai_tool_raises() -> None:
    with pytest.raises(ValueError, match="no_such_tool"):
        Pi.has_tool("no_such_tool")


def test_a_frontend_with_an_mcp_config_supports_mcp_servers() -> None:
    assert Pi.supports(FrontendCapability.MCP_SERVERS)


def test_a_frontend_without_an_mcp_config_has_no_mcp_path() -> None:
    class Bare(Frontend):
        name = "bare"
        base_path = ".bare"

    assert not Bare.supports(FrontendCapability.MCP_SERVERS)
    assert Bare.mcp_config_path(Path("/h"), {}) is None


def test_mcp_config_path_follows_the_base_dir_override() -> None:
    assert Pi.mcp_config_path(Path("/h"), {"PI_CODING_AGENT_DIR": "/x"}) == Path("/x/mcp.json")
    assert ClaudeCode.mcp_config_path(Path("/h"), {"CLAUDE_CONFIG_DIR": "/x"}) == Path("/h/.claude.json")
