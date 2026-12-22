"""The kiro frontend."""
# pylint: disable=duplicate-code

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any, ClassVar

from fai_core import ConditionKind, FileFormat, Frontend, FrontendCapability, InstallKind, McpConfig, ToolRole
from fai_core.hooks.event import HookEvent, HookName
from fai_core.hooks.payload import MCP_TOOL, as_dict, build_event, edit_diff, mcp_parameters
from fai_core.kinds.frontend.enums import HookInstall
from fai_core.kinds.frontend.frontend import McpToolNaming, RuleFrontmatter, RulesLayout

if TYPE_CHECKING:
    from collections.abc import Mapping

_HOOK_NAMES = {
    "agentSpawn": HookName.TASK_START,
    "userPromptSubmit": HookName.USER_PROMPT_SUBMIT,
    "preToolUse": HookName.PRE_TOOL_USE,
    "postToolUse": HookName.POST_TOOL_USE,
    "stop": HookName.STOP,
}
_TOOL_NAMES = {
    "shell": "shell",
    "execute_bash": "shell",
    "use_aws": "shell",
    "call_aws": "shell",
    "read": "read",
    "fs_read": "read",
    "grep": "read",
    "write": "edit",
    "fs_write": "edit",
}
_MCP_PREFIX = "@"


def _tool_parameters(raw_tool: str, tool: str, tool_input: dict[str, Any]) -> dict[str, Any]:
    if tool == MCP_TOOL:
        return mcp_parameters(raw_tool, tool_input, _MCP_PREFIX, "/")
    if tool == "read":
        operations = tool_input.get("operations")
        first = operations[0] if isinstance(operations, list) and operations else None
        return {**tool_input, "path": first.get("path") if isinstance(first, dict) else None}
    if tool == "edit":
        diff = edit_diff(tool_input, old_key="oldStr", new_keys=("newStr", "content"))
        return {"path": tool_input.get("path"), **({"diff": diff} if diff else {})}
    if tool == "shell":
        return {**tool_input, "command": tool_input.get("command", "")}
    return tool_input


class _KiroRuleFrontmatter(RuleFrontmatter):
    def render(self, frontmatter: Mapping[str, str]) -> str:
        inclusion = frontmatter.get("inclusion")
        lines: list[str] = []
        if inclusion:
            lines.append(f"inclusion: {inclusion}")
            if inclusion == "auto":
                lines.extend(
                    f"{key}: {json.dumps(frontmatter[key])}" for key in ("name", "description") if key in frontmatter
                )
        elif frontmatter.get("paths"):
            globs = [glob.strip() for glob in frontmatter["paths"].split(",") if glob.strip()]
            quoted = [f"'{glob}'" for glob in globs]
            pattern = quoted[0] if len(quoted) == 1 else f"[{', '.join(quoted)}]"
            lines.extend(["inclusion: fileMatch", f"fileMatchPattern: {pattern}"])
        if not lines:
            return ""
        return "\n".join(["---", *lines, "---"]) + "\n"


class Kiro(Frontend):
    """The kiro frontend."""

    name = "kiro"
    display_name = "Kiro"
    rules_label = "steering files"
    rules_layout = RulesLayout()

    capabilities = frozenset({FrontendCapability.CLEAR_COMMAND})

    native_tools: ClassVar[Mapping[ToolRole, str]] = {
        ToolRole.SHELL: "shell",
        ToolRole.READ: "read",
        ToolRole.EDIT: "write",
        ToolRole.SEARCH: "grep",
    }

    condition_kinds = frozenset({ConditionKind.PATH})

    base_path = ".kiro"
    base_dir_env = "KIRO_HOME"

    install_subdirs: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: "steering",
        InstallKind.SKILLS: "skills",
    }

    mcp_config = McpConfig("settings/mcp.json", FileFormat.JSON, ("mcpServers",))
    mcp_tool_naming = McpToolNaming(_MCP_PREFIX, "/")

    rule_frontmatter = _KiroRuleFrontmatter()

    formats = frozenset({FileFormat.MARKDOWN, FileFormat.JSON})

    session_env_keys = ("KIRO_SESSION_ID",)

    hook_install = HookInstall.AGENT_CONFIG
    agent_config_path = ".kiro/agents"

    def parse_event(self, payload: Mapping[str, object]) -> HookEvent:
        """Turn a Kiro hook payload into an event.

        Returns:
            The event.

        Raises:
            ValueError: If the payload names a hook this frontend does not register.
        """
        native = str(payload.get("hook_event_name", ""))
        hook = _HOOK_NAMES.get(native)
        if hook is None:
            raise ValueError(f"unsupported hook event {native!r}")
        fields: dict[str, Any] = {}
        raw_tool = payload.get("tool_name")
        if hook in {HookName.PRE_TOOL_USE, HookName.POST_TOOL_USE} and isinstance(raw_tool, str) and raw_tool:
            tool = MCP_TOOL if raw_tool.startswith(_MCP_PREFIX) else _TOOL_NAMES.get(raw_tool, raw_tool)
            fields = {
                "tool_name": tool,
                "raw_tool_name": raw_tool,
                "parameters": _tool_parameters(raw_tool, tool, as_dict(payload.get("tool_input"))),
            }
            if hook is HookName.POST_TOOL_USE:
                response = as_dict(payload.get("tool_response"))
                result = response.get("result", response.get("stdout"))
                fields["success"] = bool(response.get("success", True))
                fields["result"] = result if result is None or isinstance(result, str) else str(result)
                fields["execution_time_ms"] = payload.get("duration_ms") or 0
        elif hook is HookName.TASK_START:
            fields = {"task": payload.get("task") or "", "source": payload.get("source") or ""}
        elif hook is HookName.USER_PROMPT_SUBMIT:
            fields = {"user_message": payload.get("prompt") or ""}
        elif hook is HookName.STOP:
            fields = {
                "stop_hook_active": bool(payload.get("stop_hook_active", False)),
                "last_assistant_message": payload.get("assistant_response") or "",
            }
        return build_event(payload, hook, fields, raw=payload)
