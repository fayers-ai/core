"""The pi frontend."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any, ClassVar

from fai_core import (
    ConditionKind,
    FileFormat,
    ForkParam,
    Frontend,
    FrontendCapability,
    InstallKind,
    McpConfig,
    ToolRole,
)
from fai_core.definitions.ai.fai_tools.asks import Asks
from fai_core.definitions.ai.fai_tools.context.compact_now import CompactNow
from fai_core.definitions.ai.fai_tools.fork import Fork
from fai_core.definitions.ai.fai_tools.fork_list import ForkList
from fai_core.definitions.ai.fai_tools.fork_resume import ForkResume
from fai_core.definitions.ai.fai_tools.fork_steer import ForkSteer
from fai_core.definitions.ai.fai_tools.work import Work
from fai_core.definitions.ai.model_providers.amazon_bedrock import AmazonBedrock
from fai_core.definitions.ai.model_providers.anthropic import Anthropic
from fai_core.definitions.ai.model_providers.google import Google
from fai_core.definitions.ai.model_providers.openai import OpenAI
from fai_core.hooks.event import HookEvent, HookName
from fai_core.hooks.payload import MCP_TOOL, as_dict, build_event, edit_diff, line_range, mcp_parameters
from fai_core.kinds.frontend.enums import HookInstall
from fai_core.kinds.frontend.fai_tool import DeprecatedTools
from fai_core.kinds.frontend.frontend import AgentDialect, CliFacts, McpToolNaming, RulesLayout

if TYPE_CHECKING:
    from collections.abc import Mapping

_HOOK_NAMES = {
    "session_start": HookName.TASK_START,
    "before_agent_start": HookName.USER_PROMPT_SUBMIT,
    "tool_call": HookName.PRE_TOOL_USE,
    "tool_result": HookName.POST_TOOL_USE,
    "session_before_compact": HookName.PRE_COMPACT,
    "agent_end": HookName.STOP,
    "agent_settled": HookName.AGENT_IDLE,
    "session_shutdown": HookName.SUBAGENT_STOP,
}
_TOOL_NAMES = {
    "delegate_agent": "spawn_agent",
    "continue_agent": "spawn_agent",
    "bash": "shell",
    "process": "shell",
    "background_command": "shell",
    "read": "read",
    "edit": "edit",
    "write": "write",
    "Agent": "spawn_agent",
    "SubagentWorkflow": "spawn_agent",
    "fork": "spawn_agent",
    "fork_resume": "spawn_agent",
    "plan_mode_complete": "plan_mode_respond",
    "fetch_content": "web_fetch",
    "get_search_content": "web_fetch",
    "source_check": "web_search",
    "tower_do": "bookkeeping",
    "tower_do_patch": "bookkeeping",
    "tower_do_status": "bookkeeping",
    "tower_do_talk": "bookkeeping",
    "ask_user": "ask_user",
}
_MCP_PREFIX = "mcp__"
# pi-subagents names a child session `<agent type>#<first 8 hex chars of its agent id>`.
_SUBAGENT_SESSION_NAME = re.compile(r"(?P<agent_type>.+)#(?P<agent_id>[0-9a-f]{8})")
# pi session_start reasons that keep their own name as the task start source. Any other reason continues a conversation.
_OWN_SOURCES = frozenset({"startup", "new", "resume"})


def _tool_parameters(raw_tool: str, tool: str, tool_input: dict[str, Any]) -> dict[str, Any]:
    if tool == MCP_TOOL:
        separator = "__" if "__" in raw_tool.removeprefix(_MCP_PREFIX) else "_"
        return mcp_parameters(raw_tool, tool_input, _MCP_PREFIX, separator)
    if tool == "read":
        return {"path": tool_input.get("path", ""), **line_range(tool_input)}
    if tool in {"edit", "write"}:
        diff = edit_diff(tool_input, old_key="oldText", new_keys=("newText", "content"))
        return {"path": tool_input.get("path"), **({"diff": diff} if diff else {})}
    return tool_input


class Pi(Frontend):
    """The pi frontend."""

    name = "pi"
    display_name = "Pi"
    rules_label = "AGENTS.md"
    rules_layout = RulesLayout("AGENTS.md")
    role_bundle_files: ClassVar[Mapping[str, str]] = {
        "main": "AGENTS.md",
        "delegate": "AGENTS.delegate.md",
        "reader": "AGENTS.reader.md",
        "writer": "AGENTS.writer.md",
    }

    capabilities = frozenset({
        FrontendCapability.SUBAGENTS,
        FrontendCapability.BACKGROUND_PROCESSES,
        FrontendCapability.PROCESS_TOOL,
        FrontendCapability.CODE_MODE,
        FrontendCapability.CROSS_PROVIDER_DELEGATES,
        FrontendCapability.THINKING_CONTROL,
        FrontendCapability.WORK_REFUSES_HELD_ISSUE,
        FrontendCapability.SHELL_NO_DEFAULT_TIMEOUT,
        FrontendCapability.TOOL_CALL_GUARDS,
    })

    native_tools: ClassVar[Mapping[ToolRole, str]] = {
        ToolRole.SHELL: "bash",
        ToolRole.READ: "read",
        ToolRole.EDIT: "edit",
        ToolRole.WRITE: "write",
        ToolRole.SEARCH: "grep",
        ToolRole.FIND: "find",
        ToolRole.SPAWN_AGENT: "fork",
        ToolRole.ASK_QUESTION: "ask_user",
        ToolRole.CODE_RUN: "codemode",
    }

    fork_params = frozenset({
        ForkParam.AGENT,
        ForkParam.MODEL,
        ForkParam.BRANCH,
        ForkParam.BASE,
        ForkParam.TARGET,
        ForkParam.FROM,
    })

    tools = DeprecatedTools(frozenset({Work, Asks, CompactNow, Fork, ForkResume, ForkSteer, ForkList}))

    model_providers = frozenset({Anthropic, AmazonBedrock, OpenAI, Google})

    condition_kinds = frozenset({
        ConditionKind.PATH,
        ConditionKind.ENV,
        ConditionKind.TOOL,
        ConditionKind.CWD,
        ConditionKind.UI_NONE,
    })

    base_path = ".pi/agent"
    base_dir_env = "PI_CODING_AGENT_DIR"
    settings_file = "settings.json"
    shell_env = "PI_CODING_AGENT"

    install_subdirs: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: "",
        InstallKind.SKILLS: "skills",
        InstallKind.AGENTS: "agents",
        InstallKind.WORKFLOWS: "prompts",
        InstallKind.EXTENSIONS: "extensions",
        InstallKind.SEED_SETTINGS: "",
        InstallKind.PACKAGES: "npm/node_modules",
    }

    mcp_config = McpConfig("mcp.json", FileFormat.JSON, ("mcpServers",))
    mcp_tool_naming = McpToolNaming(_MCP_PREFIX, "__")

    agent_dialect = AgentDialect(
        "agent",
        {
            "name": "name",
            "description": "description",
            "model": "model",
            "tools": "tools",
            "effort": "thinking",
            "disallowedTools": "excludeTools",
            "allowed_subagents": "agents",
            "subagent_skills": "skills",
            "color": None,
            "omitClaudeMd": None,
            "skills": None,
            "mcp_read_only": None,
            "extensions": None,
        },
    )

    formats = frozenset({FileFormat.MARKDOWN, FileFormat.JSON})

    hook_install = HookInstall.IN_INSTALL

    @classmethod
    def cli(cls) -> CliFacts:
        """Return pi's CLI facts."""
        return CliFacts(
            binary=cls.name,
            npm_package="@earendil-works/pi-coding-agent",
            tools_flag="--tools",
            list_models=("--offline", "--list-models"),
        )

    # pylint: disable=duplicate-code
    def parse_event(self, payload: Mapping[str, object]) -> HookEvent:
        """Turn a pi bridge extension payload into an event.

        Returns:
            The event.

        Raises:
            ValueError: If the payload names a pi event this frontend does not register.
        """
        native = str(payload.get("hook_event_name", ""))
        hook = _HOOK_NAMES.get(native)
        if hook is None:
            raise ValueError(f"unsupported hook event {native!r}")
        fields: dict[str, Any] = {}
        raw_tool = payload.get("tool_name")
        if hook in {HookName.PRE_TOOL_USE, HookName.POST_TOOL_USE} and isinstance(raw_tool, str) and raw_tool:
            tool = MCP_TOOL if raw_tool.startswith(_MCP_PREFIX) else _TOOL_NAMES.get(raw_tool, raw_tool)
            tool_input = as_dict(payload.get("tool_input"))
            fields = {
                "tool_name": tool,
                "raw_tool_name": raw_tool,
                "parameters": _tool_parameters(raw_tool, tool, tool_input),
                "parent_tool_call_id": payload.get("parent_tool_call_id"),
            }
            if hook is HookName.POST_TOOL_USE:
                response = as_dict(payload.get("tool_response"))
                result = response.get("result", response.get("stdout"))
                fields["result"] = result if result is None or isinstance(result, str) else str(result)
                fields["success"] = bool(response.get("success", True))
                fields["execution_time_ms"] = payload.get("duration_ms") or 0
                fields["context_window"] = payload.get("context_window")
                fields["context_tokens"] = payload.get("context_tokens")
                changed = payload.get("changed_paths")
                fields["changed_paths"] = list(changed) if isinstance(changed, (list, tuple)) else []
                fields["changed_paths_skipped"] = bool(payload.get("changed_paths_skipped", False))
        elif hook is HookName.TASK_START:
            source = str(payload.get("source") or "")
            fields = {
                "task": payload.get("task") or "",
                "source": source if not source or source in _OWN_SOURCES else "resume",
            }
        elif hook is HookName.USER_PROMPT_SUBMIT:
            fields = {
                "user_message": payload.get("prompt") or "",
                "context_window": payload.get("context_window"),
                "context_tokens": payload.get("context_tokens"),
            }
        elif hook is HookName.PRE_COMPACT:
            fields = {
                "conversation_length": payload.get("conversation_length") or 0,
                "estimated_tokens": payload.get("estimated_tokens") or 0,
            }
        elif hook in {HookName.STOP, HookName.SUBAGENT_STOP}:
            fields = {
                "stop_hook_active": bool(payload.get("stop_hook_active", False)),
                "last_assistant_message": payload.get("last_assistant_message") or "",
            }
        match = _SUBAGENT_SESSION_NAME.fullmatch(str(payload.get("session_name") or ""))
        return build_event({**payload, **match.groupdict()} if match else payload, hook, fields, raw=payload)

    # pylint: enable=duplicate-code
