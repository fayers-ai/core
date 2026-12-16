"""The traits every claude opus model shares."""

from fai_core.definitions.ai.models.claude.claude import Claude
from fai_core.definitions.ai.models.levels import Frontier


class ClaudeOpus(Claude, Frontier):
    """A claude opus model."""

    tier = "opus"
