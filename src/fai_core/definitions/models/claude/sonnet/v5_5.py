"""The claude sonnet 5.5 model."""

from fai_core.definitions.models.claude.sonnet.sonnet import ClaudeSonnet


class ClaudeSonnet55(ClaudeSonnet):
    """The claude sonnet 5.5 model."""

    version = "5.5"
    has_long_context_variant = True
