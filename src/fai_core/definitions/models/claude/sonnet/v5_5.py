"""The claude sonnet 5.5 model."""

from fai_core.definitions.models.claude.sonnet.sonnet import ClaudeSonnet


class ClaudeSonnet55(ClaudeSonnet):
    """The claude sonnet 5.5 model."""

    version = "5.5"
    long_context_id = "claude-sonnet-5-5[1m]"
