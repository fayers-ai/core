"""The antigravity frontend."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING, Any, ClassVar

from fai_core import FileFormat, Frontend, InstallKind, McpConfig, ToolRole
from fai_core.hooks.event import HookEvent, HookName
from fai_core.hooks.payload import as_dict, build_event, edit_diff
from fai_core.kinds.frontend.enums import HookInstall
from fai_core.kinds.frontend.frontend import RulesLayout

if TYPE_CHECKING:
    from collections.abc import Mapping

_TOOL_NAMES = {
    "run_command": "shell",
    "view_file": "read",
    "write_to_file": "write",
    "replace_file_content": "edit",
    "multi_replace_file_content": "edit",
    "read_url_content": "web_fetch",
    "search_web": "web_search",
    "invoke_subagent": "spawn_agent",
}


def _hook_name(payload: Mapping[str, object]) -> HookName:
    """Name the event from the one field only it carries, since no payload names one.

    Returns:
        The hook name.

    Raises:
        ValueError: If the payload carries no field that identifies an event.
    """
    if "fullyIdle" in payload:
        return HookName.STOP
    if "toolCall" not in payload:
        raise ValueError("unsupported antigravity payload: no event field")
    return HookName.POST_TOOL_USE if "error" in payload else HookName.PRE_TOOL_USE


def _tool_parameters(tool: str, args: dict[str, Any]) -> dict[str, Any]:
    if tool == "read":
        bounds = {"start_line": args.get("StartLine"), "end_line": args.get("EndLine")}
        return {"path": args.get("AbsolutePath"), **{k: v for k, v in bounds.items() if v is not None}}
    if tool in {"edit", "write"}:
        diff = edit_diff(
            args,
            old_key="TargetContent",
            new_keys=("ReplacementContent", "CodeContent"),
            list_key="ReplacementChunks",
        )
        return {"path": args.get("TargetFile"), **({"diff": diff} if diff else {})}
    if tool == "shell":
        return {"command": args.get("CommandLine", "")}
    if tool in {"web_fetch", "web_search"}:
        return {k: v for k, v in {"url": args.get("Url"), "query": args.get("query")}.items() if v is not None}
    return args


class Antigravity(Frontend):
    """The antigravity frontend."""

    name = "antigravity"
    display_name = "Antigravity"
    rules_label = "AGENTS.md"
    rules_layout = RulesLayout("AGENTS.md")

    native_tools: ClassVar[Mapping[ToolRole, str]] = {
        ToolRole.SHELL: "run_command",
        ToolRole.READ: "view_file",
        ToolRole.EDIT: "replace_file_content",
        ToolRole.WRITE: "write_to_file",
        ToolRole.SPAWN_AGENT: "invoke_subagent",
    }

    base_path = ".gemini/config"

    install_subdirs: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: "",
        InstallKind.SKILLS: "skills",
    }

    mcp_config = McpConfig("mcp_config.json", FileFormat.JSON, ("mcpServers",))

    formats = frozenset({FileFormat.MARKDOWN})

    hook_install = HookInstall.AFTER_INSTALL

    def parse_event(self, payload: Mapping[str, object]) -> HookEvent:
        """Turn an Antigravity hook payload into an event.

        Returns:
            The event.
        """
        hook = _hook_name(payload)
        roots = payload.get("workspacePaths")
        roots = tuple(str(r) for r in roots) if isinstance(roots, list) else ()
        envelope = {
            "session_id": payload.get("conversationId"),
            "cwd": roots[0] if roots else "",
            "transcript_path": payload.get("transcriptPath"),
            "agent_type": payload.get("modelName"),
        }
        fields: dict[str, Any] = {}
        if hook is not HookName.STOP:
            call = as_dict(payload.get("toolCall"))
            raw_tool = str(call.get("name", ""))
            tool = _TOOL_NAMES.get(raw_tool, raw_tool)
            fields = {
                "tool_name": tool,
                "raw_tool_name": raw_tool,
                "parameters": _tool_parameters(tool, as_dict(call.get("args"))),
            }
            if hook is HookName.POST_TOOL_USE:
                error = payload.get("error") or ""
                fields["success"] = not error
                fields["result"] = str(error) or None
                fields["execution_time_ms"] = 0
        return replace(build_event(envelope, hook, fields, raw=payload), workspace_roots=roots)
