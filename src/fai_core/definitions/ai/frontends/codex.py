"""The codex frontend."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from fai_core import FileFormat, Frontend, FrontendCapability, InstallKind, McpConfig, ToolRole
from fai_core.definitions.ai.frontends.claude_code import parse_claude_style_event
from fai_core.definitions.ai.model_providers.openai import OpenAI
from fai_core.kinds.frontend.enums import HookInstall
from fai_core.kinds.frontend.frontend import RulesLayout

if TYPE_CHECKING:
    from collections.abc import Mapping

    from fai_core.hooks.event import HookEvent

# Codex reuses Claude Code's payload shape, with its own tool names.
_GENERIC_TOOL_NAMES = {
    ToolRole.SHELL: "shell",
    ToolRole.EDIT: "edit",
    ToolRole.SPAWN_AGENT: "spawn_agent",
    ToolRole.ASK_QUESTION: "ask_followup_question",
}


class Codex(Frontend):
    """The codex frontend."""

    name = "codex"
    display_name = "Codex"
    rules_label = "AGENTS.md"
    rules_layout = RulesLayout("AGENTS.md")

    capabilities = frozenset({FrontendCapability.CLEAR_COMMAND})

    model_providers = frozenset({OpenAI})

    native_tools: ClassVar[Mapping[ToolRole, str]] = {
        ToolRole.SHELL: "exec_command",
        ToolRole.EDIT: "apply_patch",
        ToolRole.SPAWN_AGENT: "spawn_agent",
        ToolRole.ASK_QUESTION: "request_user_input",
    }

    base_path = ".codex"
    base_dir_env = "CODEX_HOME"

    install_subdirs: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: "",
        InstallKind.SKILLS: "skills",
    }

    mcp_config = McpConfig("config.toml", FileFormat.TOML, ("mcp_servers",))

    formats = frozenset({FileFormat.MARKDOWN, FileFormat.TOML})

    rules_size_limit = 32768
    hook_install = HookInstall.AFTER_INSTALL

    def parse_event(self, payload: Mapping[str, object]) -> HookEvent:
        """Turn a Codex hook payload into an event.

        Returns:
            The event.

        Raises:
            ValueError: If the payload names a hook this frontend does not register.
        """
        tool_names = {raw: _GENERIC_TOOL_NAMES[role] for role, raw in self.native_tools.items()}
        # Codex reports native shell hooks as "Bash" even when the model called exec_command.
        tool_names["Bash"] = _GENERIC_TOOL_NAMES[ToolRole.SHELL]
        return parse_claude_style_event(payload, tool_names)
