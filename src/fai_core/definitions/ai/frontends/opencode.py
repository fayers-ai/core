"""The opencode frontend."""

from __future__ import annotations

import os
from pathlib import Path
import re
from typing import TYPE_CHECKING, Any, ClassVar

from fai_core import FileFormat, Frontend, FrontendCapability, InstallKind, McpConfig, ToolRole
from fai_core.hooks.event import HookEvent, HookName
from fai_core.hooks.payload import MCP_TOOL, as_dict, build_event, edit_diff, line_range, mcp_parameters
from fai_core.kinds.frontend.enums import HookInstall
from fai_core.kinds.frontend.frontend import McpToolNaming, RulesLayout, expand_home

if TYPE_CHECKING:
    from collections.abc import Mapping

_HOOK_NAMES = {
    "tool.execute.before": HookName.PRE_TOOL_USE,
    "tool.execute.after": HookName.POST_TOOL_USE,
    "session.start": HookName.TASK_START,
    "session.prompt": HookName.USER_PROMPT_SUBMIT,
    "session.compaction": HookName.PRE_COMPACT,
    "session.idle": HookName.STOP,
}
_TOOL_NAMES = {
    "shell": "shell",
    "read": "read",
    "edit": "edit",
    "patch": "edit",
    "write": "write",
    "skill": "skill",
    "subagent": "spawn_agent",
    "webfetch": "web_fetch",
    "websearch": "web_search",
    "todowrite": "bookkeeping",
    "question": "ask_followup_question",
}
_MCP_PREFIX = "mcp__"
_PATCH_FILE = re.compile(r"^\*\*\* (Add|Update|Delete) File: (.+)$")


def _search_replace(search: list[str], replace: list[str]) -> str:
    return "------- SEARCH\n{}=======\n{}+++++++ REPLACE".format(
        "".join(f"{line}\n" for line in search), "".join(f"{line}\n" for line in replace)
    )


def _patch_file(patch_text: str) -> tuple[str, str | None] | None:
    """Return the first file a `patch` call touches and its change as SEARCH/REPLACE blocks."""
    lines = patch_text.splitlines()
    found = next(((i, m) for i, line in enumerate(lines) if (m := _PATCH_FILE.match(line))), None)
    if found is None:
        return None
    start, match = found
    kind, path = match.group(1), match.group(2).strip()
    if kind == "Delete":
        return path, None
    blocks: list[str] = []
    search: list[str] = []
    replace: list[str] = []
    for line in lines[start + 1 :]:
        if _PATCH_FILE.match(line) or line.startswith("*** End Patch"):
            break
        if line.startswith("@@") and (search or replace):
            blocks.append(_search_replace(search, replace))
            search, replace = [], []
        elif line[:1] in {" ", "-"} and kind == "Update":
            search.append(line[1:])
            if line[:1] == " ":
                replace.append(line[1:])
        elif line[:1] == "+":
            replace.append(line[1:])
    if search or replace:
        blocks.append(_search_replace(search, replace))
    return path, "\n".join(blocks) or None


def _edit_parameters(tool_input: dict[str, Any]) -> dict[str, Any]:
    if "patchText" in tool_input:
        parsed = _patch_file(str(tool_input["patchText"] or ""))
        if parsed is None:
            return {}
        return {"path": parsed[0], **({"diff": parsed[1]} if parsed[1] else {})}
    diff = edit_diff(tool_input, old_key="oldString", new_keys=("newString", "content"))
    return {"path": tool_input.get("path"), **({"diff": diff} if diff else {})}


def _post_fields(payload: Mapping[str, object]) -> dict[str, Any]:
    response = as_dict(payload.get("tool_response"))
    result = response.get("result", response.get("stdout"))
    return {
        "success": bool(response.get("success", True)),
        "result": result if result is None or isinstance(result, str) else str(result),
        "execution_time_ms": payload.get("duration_ms") or 0,
        "notes_delivered": bool(payload.get("notes_delivered", False)),
    }


def _tool_parameters(raw_tool: str, tool: str, tool_input: dict[str, Any]) -> dict[str, Any]:
    if tool == MCP_TOOL:
        return mcp_parameters(raw_tool, tool_input, _MCP_PREFIX, "__")
    if tool == "read":
        return {"path": tool_input.get("path", ""), **line_range(tool_input)}
    if tool in {"edit", "write"}:
        return _edit_parameters(tool_input)
    if tool == "shell":
        return {"command": tool_input.get("command", "")}
    if tool == "skill":
        return {"skill": tool_input.get("id", "")}
    return tool_input


class Opencode(Frontend):
    """The opencode frontend."""

    name = "opencode"
    display_name = "OpenCode"
    rules_label = "AGENTS.md"
    rules_layout = RulesLayout("AGENTS.md")

    capabilities = frozenset({FrontendCapability.SUBAGENTS})

    native_tools: ClassVar[Mapping[ToolRole, str]] = {
        ToolRole.SHELL: "shell",
        ToolRole.READ: "read",
        ToolRole.EDIT: "edit",
        ToolRole.WRITE: "write",
        ToolRole.SPAWN_AGENT: "subagent",
        ToolRole.ASK_QUESTION: "question",
    }

    base_path = ".config/opencode"

    install_subdirs: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: "",
        InstallKind.SKILLS: "skills",
    }

    mcp_config = McpConfig("opencode.json", FileFormat.JSON, ("mcp", "servers"))
    mcp_tool_naming = McpToolNaming(_MCP_PREFIX, "__")

    formats = frozenset({FileFormat.MARKDOWN})

    hook_install = HookInstall.AFTER_INSTALL

    def parse_event(self, payload: Mapping[str, object]) -> HookEvent:
        """Turn a bridge plugin payload into an event.

        Returns:
            The event.

        Raises:
            ValueError: If the payload names a hook this frontend does not register.
        """
        native = str(payload.get("hook_event_name", ""))
        hook = _HOOK_NAMES.get(native)
        if hook is None:
            raise ValueError(f"unsupported hook event {native!r}")
        envelope = dict(payload)
        fields: dict[str, Any] = {}
        raw_tool = payload.get("tool_name")
        if hook in {HookName.PRE_TOOL_USE, HookName.POST_TOOL_USE} and isinstance(raw_tool, str) and raw_tool:
            tool = MCP_TOOL if raw_tool.startswith(_MCP_PREFIX) else _TOOL_NAMES.get(raw_tool, raw_tool)
            tool_input = as_dict(payload.get("tool_input"))
            workdir = tool_input.get("workdir")
            if tool == "shell" and isinstance(workdir, str) and workdir:
                envelope["cwd"] = os.path.normpath(Path(str(payload.get("cwd") or ""), workdir))
            fields = {"tool_name": tool, "raw_tool_name": raw_tool}
            fields["parameters"] = _tool_parameters(raw_tool, tool, tool_input)
            if hook is HookName.POST_TOOL_USE:
                fields |= _post_fields(payload)
        elif hook is HookName.TASK_START:
            fields = {"task": payload.get("task") or "", "source": payload.get("source") or ""}
        elif hook is HookName.PRE_COMPACT:
            fields = {
                "conversation_length": payload.get("conversationLength") or 0,
                "estimated_tokens": payload.get("estimatedTokens") or 0,
            }
        elif hook is HookName.USER_PROMPT_SUBMIT:
            fields = {"user_message": payload.get("prompt") or ""}
        elif hook is HookName.STOP:
            fields = {
                "stop_hook_active": bool(payload.get("stop_hook_active", False)),
                "last_assistant_message": payload.get("last_assistant_message") or "",
            }
        return build_event(envelope, hook, fields, raw=payload)

    @classmethod
    def base_dir_override(cls, home: Path, env: Mapping[str, str]) -> Path | None:
        """Return the directory `OPENCODE_CONFIG_DIR` or `XDG_CONFIG_HOME` sets."""
        if value := env.get("OPENCODE_CONFIG_DIR", ""):
            return expand_home(home, value)
        if value := env.get("XDG_CONFIG_HOME", ""):
            return expand_home(home, value) / cls.name
        return None
