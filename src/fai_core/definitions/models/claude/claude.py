"""The traits every claude model shares."""

from fai_core import Model, ModelCapability
from fai_core.definitions.model_providers.anthropic import Anthropic


class Claude(Model):
    """A claude model served by anthropic."""

    provider = Anthropic
    family = "claude"
    capabilities = frozenset({ModelCapability.THINKING, ModelCapability.PROMPT_CACHING})
