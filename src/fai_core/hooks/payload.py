"""Helpers that turn a standard snake_case hook payload into a `HookEvent`."""

from __future__ import annotations

import hashlib
import json
from typing import TYPE_CHECKING, Any

from fai_core.hooks.event import HookEvent, HookName

if TYPE_CHECKING:
    from collections.abc import Mapping

MCP_TOOL = "use_mcp_tool"


def as_dict(value: object) -> dict[str, Any]:
    """Return `value` as a dict, parsing a JSON string, or {} for anything else.

    Returns:
        The dict, or an empty dict.
    """
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except ValueError:
            return {}
        return parsed if isinstance(parsed, dict) else {}
    return {}


def _search_replace(search: object, replace: object) -> str:
    search_lines = f"{search}\n" if search else ""
    return f"------- SEARCH\n{search_lines}=======\n{replace or ''}\n+++++++ REPLACE"


def edit_diff(
    tool_input: Mapping[str, Any], *, old_key: str, new_keys: tuple[str, ...], list_key: str = "edits"
) -> str:
    """Render an edit or write input as SEARCH/REPLACE blocks, or "" where it carries none.

    Returns:
        The blocks, or an empty string.
    """
    edits = tool_input.get(list_key)
    blocks = [
        _search_replace(edit.get(old_key), edit.get(new_keys[0]))
        for edit in (edits if isinstance(edits, list) else [])
        if isinstance(edit, dict)
    ]
    if blocks:
        return "\n".join(blocks)
    for key in new_keys:
        content = tool_input.get(key)
        if content:
            return _search_replace(tool_input.get(old_key), content)
    return ""


def line_range(tool_input: Mapping[str, Any]) -> dict[str, Any]:
    """Convert a 1-indexed `offset` and `limit` into `start_line` and `end_line`.

    Returns:
        The line bounds the input sets.
    """
    offset, limit = tool_input.get("offset"), tool_input.get("limit")
    if not isinstance(limit, int):
        return {} if offset is None else {"start_line": offset}
    start = offset if isinstance(offset, int) else 1
    return {"start_line": start, "end_line": start + limit - 1}


def mcp_parameters(native_name: str, tool_input: Mapping[str, Any], prefix: str, separator: str) -> dict[str, Any]:
    """Build `use_mcp_tool` parameters from a native MCP tool name.

    Returns:
        The server name, tool name and JSON arguments.
    """
    server, _, tool = native_name.removeprefix(prefix).partition(separator)
    return {"server_name": server, "tool_name": tool, "arguments": json.dumps(tool_input)}


def envelope(payload: Mapping[str, Any], hook_name: HookName) -> dict[str, Any]:
    """Return the `HookEvent` keyword arguments every standard payload carries.

    Returns:
        The keyword arguments.
    """
    cwd = payload.get("cwd") or ""
    task_id = payload.get("session_id") or (hashlib.sha256(cwd.encode()).hexdigest()[:16] if cwd else "")
    anchors = payload.get("context_anchors")
    return {
        "hook_name": hook_name,
        "task_id": task_id,
        "workspace_roots": (cwd,) if cwd else (),
        "transcript_path": payload.get("transcript_path") or "",
        "agent_type": payload.get("agent_type") or "",
        "agent_id": payload.get("agent_id") or None,
        "headless": bool(payload.get("headless", False)),
        "anchor_id": payload.get("anchor_id"),
        "context_anchors": tuple(anchors) if isinstance(anchors, list) else None,
    }


def build_event(
    payload: Mapping[str, Any],
    hook_name: HookName,
    fields: Mapping[str, Any],
    *,
    raw: Mapping[str, Any],
) -> HookEvent:
    """Build the event from the envelope and the hook's own fields.

    `raw` is the payload exactly as the frontend sent it. `payload` may be reduced or rewritten.

    Returns:
        The event.
    """
    return HookEvent(**envelope(payload, hook_name), fields=dict(fields), raw=dict(raw))
