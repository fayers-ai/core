"""The traits every claude opus model shares."""

from fai_core.definitions.models.claude.claude import Claude
from fai_core.definitions.models.levels import Frontier


class ClaudeOpus(Claude, Frontier):
    """A claude opus model."""

    tier = "opus"
