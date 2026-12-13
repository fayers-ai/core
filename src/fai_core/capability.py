"""Capabilities a definition can declare, across every kind."""

from enum import StrEnum


class Capability(StrEnum):
    """One user-visible behaviour a definition supports."""

    HOOKS = "hooks"
    SUBAGENTS = "subagents"
    CONDITIONAL_LOADING = "conditional-loading"
    ROLE_BUNDLES = "role-bundles"
    """The frontend loads a separate rule bundle per agent role."""
    THINKING = "thinking"
    PROMPT_CACHING = "prompt-caching"
