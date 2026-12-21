"""The claude haiku 5.5 model."""

from fai_core import ModelTrait
from fai_core.definitions.ai.models.claude.haiku.haiku import ClaudeHaiku


class ClaudeHaiku55(ClaudeHaiku):
    """The claude haiku 5.5 model."""

    version = "5.5"
    traits = frozenset({ModelTrait.FAST, ModelTrait.THINKING_OFF})
