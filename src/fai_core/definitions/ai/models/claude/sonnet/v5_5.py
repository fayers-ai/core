"""The claude sonnet 5.5 model."""

from fai_core import ModelTrait
from fai_core.definitions.ai.models.claude.sonnet.sonnet import ClaudeSonnet


class ClaudeSonnet55(ClaudeSonnet):
    """The claude sonnet 5.5 model."""

    version = "5.5"
    traits = frozenset({ModelTrait.CODING})
    has_long_context_variant = True
