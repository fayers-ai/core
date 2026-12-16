"""The claude opus 4.8 model."""

from fai_core import ModelTrait
from fai_core.definitions.ai.models.claude.opus.opus import ClaudeOpus


class ClaudeOpus48(ClaudeOpus):
    """The claude opus 4.8 model."""

    version = "4.8"
    traits = frozenset({ModelTrait.YAPPY})
