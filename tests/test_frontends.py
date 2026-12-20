from pathlib import Path
from typing import ClassVar

from fai_core import (
    FaiTool,
    FileFormat,
    Frontend,
    FrontendCapability,
    InstallKind,
    ToolRole,
    discover,
    supporting,
)
from fai_core.definitions.ai.fai_tools.asks import Asks
from fai_core.definitions.ai.fai_tools.context.compact_now import CompactNow
from fai_core.definitions.ai.fai_tools.fork import Fork
from fai_core.definitions.ai.fai_tools.fork_list import ForkList
from fai_core.definitions.ai.fai_tools.fork_resume import ForkResume
from fai_core.definitions.ai.fai_tools.fork_steer import ForkSteer
from fai_core.definitions.ai.fai_tools.work import Work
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
        display_name = "Custom"
        rules_label = "rules"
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
    assert Pi.has_tool(Work)
    assert ClaudeCode.has_tool(Work)
    assert not Codex.has_tool(Work)


def test_only_pi_has_the_fork_steer_tool() -> None:
    assert [f for f in (Opencode, Pi, Codex, ClaudeCode) if f.has_tool(ForkSteer)] == [Pi]


def test_only_claude_code_and_pi_have_the_compact_now_tool() -> None:
    frontends = (Antigravity, ClaudeCode, Codex, Kiro, Opencode, Pi)

    assert [f for f in frontends if f.has_tool(CompactNow)] == [ClaudeCode, Pi]


def test_only_claude_code_codex_and_kiro_reset_on_a_typed_clear() -> None:
    frontends = (Antigravity, ClaudeCode, Codex, Kiro, Opencode, Pi)

    assert [f for f in frontends if f.supports(FrontendCapability.CLEAR_COMMAND)] == [ClaudeCode, Codex, Kiro]


def test_discover_returns_the_fai_tools() -> None:
    tools = {d for d in discover() if issubclass(d, FaiTool)}

    assert tools == {Asks, CompactNow, Fork, ForkList, ForkResume, ForkSteer, Work}


def test_a_fai_tool_is_named_after_its_class_in_snake_case() -> None:
    assert ForkResume.name == f"{Fork.name}_resume"


def test_pi_and_claude_code_support_background_processes() -> None:
    assert supporting([Opencode, Pi, Codex, ClaudeCode], FrontendCapability.BACKGROUND_PROCESSES) == (Pi, ClaudeCode)


def test_only_pi_supports_the_process_tool() -> None:
    assert supporting([Opencode, Pi, Codex, ClaudeCode], FrontendCapability.PROCESS_TOOL) == (Pi,)


def test_only_claude_code_supports_deferred_tool_loading() -> None:
    assert supporting([Opencode, Pi, Codex, ClaudeCode], FrontendCapability.DEFERRED_TOOL_LOADING) == (ClaudeCode,)


def test_only_claude_code_supports_agent_messaging() -> None:
    assert supporting([Opencode, Pi, Codex, ClaudeCode], FrontendCapability.AGENT_MESSAGING) == (ClaudeCode,)


def test_only_claude_code_supports_background_sessions() -> None:
    assert supporting([Opencode, Pi, Codex, ClaudeCode], FrontendCapability.BACKGROUND_SESSIONS) == (ClaudeCode,)


def test_a_frontend_with_an_mcp_config_supports_mcp_servers() -> None:
    assert Pi.supports(FrontendCapability.MCP_SERVERS)


def test_a_frontend_without_an_mcp_config_has_no_mcp_path() -> None:
    class Bare(Frontend):
        name = "bare"
        display_name = "Bare"
        rules_label = "rules"
        base_path = ".bare"

    assert not Bare.supports(FrontendCapability.MCP_SERVERS)
    assert Bare.mcp_config_path(Path("/h"), {}) is None


def test_mcp_config_path_follows_the_base_dir_override() -> None:
    assert Pi.mcp_config_path(Path("/h"), {"PI_CODING_AGENT_DIR": "/x"}) == Path("/x/mcp.json")
    assert ClaudeCode.mcp_config_path(Path("/h"), {"CLAUDE_CONFIG_DIR": "/x"}) == Path("/h/.claude.json")


def test_every_frontend_has_a_display_name_and_rules_label() -> None:
    for frontend in _frontends().values():
        assert frontend.display_name.strip(), frontend.name
        assert frontend.rules_label.strip(), frontend.name


def test_every_frontend_names_its_shell_tool() -> None:
    for frontend in _frontends().values():
        assert frontend.tool_name(ToolRole.SHELL), frontend.name


def test_a_frontend_with_subagents_names_its_spawn_agent_tool() -> None:
    for frontend in _frontends().values():
        if frontend.has(FrontendCapability.SUBAGENTS):
            assert frontend.tool_name(ToolRole.SPAWN_AGENT), frontend.name


def test_a_frontend_with_fork_params_has_subagents() -> None:
    for frontend in _frontends().values():
        if frontend.fork_params:
            assert frontend.has(FrontendCapability.SUBAGENTS), frontend.name


def test_no_two_tool_roles_of_a_frontend_share_a_tool_name() -> None:
    for frontend in _frontends().values():
        names = list(frontend.native_tools.values())
        assert len(names) == len(set(names)), frontend.name
