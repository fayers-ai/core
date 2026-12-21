"""The claude-code frontend."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar

from fai_core import (
    ConditionKind,
    FileFormat,
    ForkParam,
    Frontend,
    FrontendCapability,
    InstallKind,
    McpConfig,
    McpConfigBase,
    ToolRole,
)
from fai_core.definitions.ai.fai_tools.asks import Asks
from fai_core.definitions.ai.fai_tools.context.compact_now import CompactNow
from fai_core.definitions.ai.fai_tools.fork import Fork
from fai_core.definitions.ai.fai_tools.fork_list import ForkList
from fai_core.definitions.ai.fai_tools.fork_resume import ForkResume
from fai_core.definitions.ai.fai_tools.work import Work
from fai_core.definitions.ai.model_providers.amazon_bedrock import AmazonBedrock
from fai_core.definitions.ai.model_providers.anthropic import Anthropic
from fai_core.hooks.event import HookEvent, HookName
from fai_core.hooks.payload import MCP_TOOL, as_dict, build_event, edit_diff, line_range, mcp_parameters
from fai_core.kinds.frontend.enums import HookInstall
from fai_core.kinds.frontend.fai_tool import DeprecatedTools
from fai_core.kinds.frontend.frontend import AgentDialect, CliFacts, McpToolNaming, RuleFrontmatter, RulesLayout

if TYPE_CHECKING:
    from collections.abc import Mapping

_HOOK_NAMES = {
    "SessionStart": HookName.TASK_START,
    "UserPromptSubmit": HookName.USER_PROMPT_SUBMIT,
    "PreToolUse": HookName.PRE_TOOL_USE,
    "PostToolUse": HookName.POST_TOOL_USE,
    "Stop": HookName.STOP,
    "SubagentStart": HookName.SUBAGENT_START,
    "SubagentStop": HookName.SUBAGENT_STOP,
    "SessionEnd": HookName.SESSION_END,
}
CLAUDE_TOOL_NAMES = {
    "Bash": "shell",
    "Read": "read",
    "Edit": "edit",
    "MultiEdit": "edit",
    "NotebookEdit": "edit",
    "Write": "write",
    "Skill": "skill",
    "Task": "spawn_agent",
    "Agent": "spawn_agent",
    "Workflow": "spawn_agent",
    "ExitPlanMode": "exit_plan_mode",
    "WebFetch": "web_fetch",
    "WebSearch": "web_search",
    "SendMessage": "send_message",
    "TaskCreate": "bookkeeping",
    "TaskUpdate": "bookkeeping",
    "TaskList": "bookkeeping",
    "TaskGet": "bookkeeping",
    "ToolSearch": "bookkeeping",
    "AskUserQuestion": "ask_followup_question",
}
_MCP_PREFIX = "mcp__"


def _tool_parameters(raw_tool: str, tool: str, tool_input: dict[str, Any]) -> dict[str, Any]:
    if tool == MCP_TOOL:
        return mcp_parameters(raw_tool, tool_input, _MCP_PREFIX, "__")
    if tool == "read":
        return {"path": tool_input.get("file_path", ""), **line_range(tool_input)}
    if tool in {"edit", "write"}:
        params: dict[str, Any] = {"path": tool_input.get("file_path", tool_input.get("notebook_path"))}
        diff = edit_diff(tool_input, old_key="old_string", new_keys=("new_string", "content", "new_source"))
        return {**params, **({"diff": diff} if diff else {})}
    if tool == "shell":
        return {"command": tool_input.get("command", "")}
    return tool_input


_WITHHELD_MARKER = "without delivering a report through SubagentHandback"
_ORPHANED_MARKER = "the agent that spawned you is no longer running"


def _withheld_report_agent_id(response: Mapping[str, Any]) -> str:
    agent_id, content = response.get("agentId"), response.get("content")
    if not isinstance(agent_id, str) or not isinstance(content, list):
        return ""
    withheld = any(
        isinstance(block, dict) and isinstance(block.get("text"), str) and _WITHHELD_MARKER in block["text"]
        for block in content
    )
    return agent_id if withheld else ""


def parse_claude_style_event(payload: Mapping[str, object], tool_names: Mapping[str, str]) -> HookEvent:
    """Turn a hook payload in Claude Code's shape into an event.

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
        tool = MCP_TOOL if raw_tool.startswith(_MCP_PREFIX) else tool_names.get(raw_tool, raw_tool)
        tool_input = as_dict(payload.get("tool_input"))
        fields = {
            "tool_name": tool,
            "raw_tool_name": raw_tool,
            "parameters": _tool_parameters(raw_tool, tool, tool_input),
        }
        if hook is HookName.POST_TOOL_USE:
            response = as_dict(payload.get("tool_response"))
            result = response.get("result", response.get("stdout"))
            fields["success"] = bool(response.get("success", True))
            fields["result"] = result if result is None or isinstance(result, str) else str(result)
            fields["execution_time_ms"] = payload.get("duration_ms") or 0
            fields["withheld_report_agent_id"] = _withheld_report_agent_id(response)
            fields["orphaned_handback"] = raw_tool == "SubagentHandback" and _ORPHANED_MARKER in str(
                response.get("message", "")
            )
    elif hook is HookName.TASK_START:
        fields = {"task": payload.get("task") or "", "source": payload.get("source") or ""}
    elif hook is HookName.USER_PROMPT_SUBMIT:
        fields = {"user_message": payload.get("prompt") or ""}
    elif hook in {HookName.STOP, HookName.SUBAGENT_STOP}:
        fields = {
            "stop_hook_active": bool(payload.get("stop_hook_active", False)),
            "last_assistant_message": payload.get("last_assistant_message") or "",
        }
    return build_event(payload, hook, fields, raw=payload)


class _ClaudeCodeRuleFrontmatter(RuleFrontmatter):
    def render(self, frontmatter: Mapping[str, str]) -> str:
        globs = [glob.strip() for glob in frontmatter.get("paths", "").split(",") if glob.strip()]
        if not globs:
            return ""
        return "\n".join(["---", "paths:", *(f'  - "{glob}"' for glob in globs), "---"]) + "\n"


class ClaudeCode(Frontend):
    """The claude-code frontend."""

    name = "claude-code"
    display_name = "Claude Code"
    rules_label = "rules"
    rules_layout = RulesLayout("llm-prompts.md", scoped_apart=True)

    capabilities = frozenset({
        FrontendCapability.SUBAGENTS,
        FrontendCapability.BACKGROUND_PROCESSES,
        FrontendCapability.DEFERRED_TOOL_LOADING,
        FrontendCapability.BACKGROUND_SESSIONS,
        FrontendCapability.CODE_MODE,
        FrontendCapability.TASK_LIST,
        FrontendCapability.PLAN_MODE,
        FrontendCapability.CLEAR_COMMAND,
        FrontendCapability.COMPLETION_WAKES,
        FrontendCapability.USER_SEES_HOOK_OUTPUT,
        FrontendCapability.TOOL_CALL_GUARDS,
    })

    hook_context_prefix = "<Event> hook additional context"
    headless_env = ("CLAUDE_CODE_ENTRYPOINT", frozenset({"sdk-cli", "sdk-ts", "sdk-py"}))

    code_mode_env = "CLAUDE_CODE_EXPERIMENTAL_CODE_MODE"

    model_providers = frozenset({Anthropic, AmazonBedrock})

    native_tools: ClassVar[Mapping[ToolRole, str]] = {
        ToolRole.SHELL: "Bash",
        ToolRole.READ: "Read",
        ToolRole.EDIT: "Edit",
        ToolRole.WRITE: "Write",
        ToolRole.SEARCH: "Grep",
        ToolRole.FIND: "Glob",
        ToolRole.SPAWN_AGENT: "Agent",
        ToolRole.ASK_QUESTION: "AskUserQuestion",
        ToolRole.WORKFLOW: "Workflow",
        ToolRole.STOP_AGENT: "TaskStop",
        ToolRole.NOTEBOOK_EDIT: "NotebookEdit",
        ToolRole.SEND_MESSAGE: "SendMessage",
        ToolRole.LIST_AGENTS: "ListAgents",
        ToolRole.ENTER_PLAN_MODE: "EnterPlanMode",
        ToolRole.EXIT_PLAN_MODE: "ExitPlanMode",
        ToolRole.TOOL_SEARCH: "ToolSearch",
        ToolRole.CODE_RUN: "REPL",
        ToolRole.TASK_CREATE: "TaskCreate",
        ToolRole.TASK_LIST: "TaskList",
        ToolRole.TASK_UPDATE: "TaskUpdate",
        ToolRole.TASK_GET: "TaskGet",
    }
    workflow_script_arg = "script"

    fork_params = frozenset({ForkParam.NAME})
    rule_frontmatter = _ClaudeCodeRuleFrontmatter()

    # The fai mod registers these tools.
    tools = DeprecatedTools(frozenset({Work, Asks, CompactNow, Fork, ForkResume, ForkList}))

    condition_kinds = frozenset({ConditionKind.PATH})

    base_path = ".claude"
    base_dir_env = "CLAUDE_CONFIG_DIR"
    settings_file = "settings.json"
    builtin_subagents = (
        "general-purpose",
        "Plan",
        "statusline-setup",
        "output-style-setup",
        "claude-code-guide",
        "Explore",
    )
    task_list_env = "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS"
    shell_env = "CLAUDECODE"

    install_subdirs: ClassVar[Mapping[InstallKind, str]] = {
        InstallKind.RULES: "rules",
        InstallKind.AGENTS: "agents",
        InstallKind.SKILLS: "skills",
        InstallKind.PLUGINS: "skills",
        InstallKind.STATUSLINE: "",
        InstallKind.PERMISSIONS: "",
    }

    mcp_config = McpConfig(".claude.json", FileFormat.JSON, ("mcpServers",), base=McpConfigBase.HOME)
    mcp_tool_naming = McpToolNaming(_MCP_PREFIX, "__")

    agent_dialect = AgentDialect("Agent")

    formats = frozenset({FileFormat.MARKDOWN, FileFormat.JSON})

    hook_install = HookInstall.AFTER_INSTALL

    @classmethod
    def cli(cls) -> CliFacts:
        """Return Claude Code's CLI facts."""
        return CliFacts(
            binary="claude",
            tools_flag="--tools",
            headless_flags=("--permission-mode", "acceptEdits"),
        )

    def parse_event(self, payload: Mapping[str, object]) -> HookEvent:
        """Turn a Claude Code hook payload into an event.

        Returns:
            The event.

        Raises:
            ValueError: If the payload names a hook this frontend does not register.
        """
        return parse_claude_style_event(payload, CLAUDE_TOOL_NAMES)
