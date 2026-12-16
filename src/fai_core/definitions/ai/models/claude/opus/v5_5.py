"""The claude opus 5.5 model."""

from fai_core import ModelTrait
from fai_core.definitions.ai.models.claude.opus.opus import ClaudeOpus


class ClaudeOpus55(ClaudeOpus):
    """The claude opus 5.5 model."""

    version = "5.5"
    traits = frozenset({ModelTrait.INSTRUCTION_FOLLOWING})
    has_long_context_variant = True
