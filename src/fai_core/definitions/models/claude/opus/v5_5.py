"""The claude opus 5.5 model."""

from fai_core.definitions.models.claude.opus.opus import ClaudeOpus


class ClaudeOpus55(ClaudeOpus):
    """The claude opus 5.5 model."""

    version = "5.5"
    long_context_id = "claude-opus-5-5[1m]"
