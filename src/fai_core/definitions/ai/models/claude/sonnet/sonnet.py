"""The traits every claude sonnet model shares."""

from fai_core.definitions.ai.models.claude.claude import Claude
from fai_core.definitions.ai.models.levels import Mid


class ClaudeSonnet(Claude, Mid):
    """A claude sonnet model."""

    tier = "sonnet"
