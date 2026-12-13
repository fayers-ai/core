"""The traits every claude model shares."""

from fai_core import CommonCapability, Model
from fai_core.definitions.model_providers.anthropic import Anthropic


class Claude(Model):
    """A claude model served by anthropic."""

    provider = Anthropic
    family = "claude"
    capabilities = frozenset({CommonCapability.THINKING, CommonCapability.PROMPT_CACHING})
