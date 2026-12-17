"""The canonical hook event every frontend's payload parses to."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Mapping


class HookName(StrEnum):
    """Frontend-agnostic hook event name."""

    PRE_TOOL_USE = "PreToolUse"
    POST_TOOL_USE = "PostToolUse"
    TASK_START = "TaskStart"
    TASK_RESUME = "TaskResume"
    TASK_CANCEL = "TaskCancel"
    TASK_COMPLETE = "TaskComplete"
    USER_PROMPT_SUBMIT = "UserPromptSubmit"
    PRE_COMPACT = "PreCompact"
    STOP = "Stop"
    AGENT_IDLE = "AgentIdle"
    SUBAGENT_START = "SubagentStart"
    SUBAGENT_STOP = "SubagentStop"
    SESSION_END = "SessionEnd"


@dataclass(frozen=True)
class HookEvent:
    """One hook event, with the same shape for every frontend."""

    hook_name: HookName
    task_id: str = ""
    workspace_roots: tuple[str, ...] = ()
    transcript_path: str = ""
    agent_type: str = ""
    agent_id: str | None = None
    headless: bool = False
    anchor_id: str | None = None
    context_anchors: tuple[str, ...] | None = None
    fields: Mapping[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    """Data specific to this hook, such as the tool name and input."""
    raw: Mapping[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    """The payload as the frontend sent it, for data only that frontend carries."""

    @property
    def state_key(self) -> str:
        """The per-agent state key: `task_id`, or `task_id:agent_id` for a subagent."""
        return f"{self.task_id}:{self.agent_id}" if self.agent_id else self.task_id
