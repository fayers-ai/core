"""The traits every claude model shares."""

from fai_core import Model, ModelAuthor, ModelCapability
from fai_core.definitions.model_providers.amazon_bedrock import AmazonBedrock
from fai_core.definitions.model_providers.anthropic import Anthropic


class Claude(Model):
    author = ModelAuthor.ANTHROPIC
    providers = frozenset({Anthropic, AmazonBedrock})
    family = "claude"
    capabilities = frozenset({ModelCapability.THINKING, ModelCapability.PROMPT_CACHING})
