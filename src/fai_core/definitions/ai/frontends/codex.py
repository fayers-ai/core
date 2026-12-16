"""The codex frontend."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from fai_core import FileFormat, Frontend, InstallKind, McpConfig
from fai_core.definitions.ai.frontends.claude_code import CLAUDE_TOOL_NAMES, parse_claude_style_event

if TYPE_CHECKING:
    from collections.abc import Mapping

    from fai_core.hooks.event import HookEvent

# Codex reuses Claude Code's payload shape and tool names, except its own ask tool.
_TOOL_NAMES = {
    **{raw: tool for raw, tool in CLAUDE_TOOL_NAMES.items() if tool != "ask_followup_question"},
    "request_user_input": "ask_followup_question",
}


class Codex(Frontend):
    """The codex frontend."""

    name = "codex"

    base_path = ".codex"
    base_dir_env = "CODEX_HOME"

    install_subdirs: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: "",
        InstallKind.SKILLS: "skills",
    }

    mcp_config = McpConfig("config.toml", FileFormat.TOML, ("mcp_servers",))

    formats = frozenset({FileFormat.MARKDOWN, FileFormat.TOML})

    def parse_event(self, payload: Mapping[str, object]) -> HookEvent:
        """Turn a Codex hook payload into an event.

        Returns:
            The event.

        Raises:
            ValueError: If the payload names a hook this frontend does not register.
        """
        return parse_claude_style_event(payload, _TOOL_NAMES)
