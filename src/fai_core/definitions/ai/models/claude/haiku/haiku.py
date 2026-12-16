"""The traits every claude haiku model shares."""

from fai_core.definitions.ai.models.claude.claude import Claude
from fai_core.definitions.ai.models.levels import Low


class ClaudeHaiku(Claude, Low):
    """A claude haiku model."""

    tier = "haiku"
