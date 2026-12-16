"""The traits every claude model shares."""

from typing import ClassVar

from fai_core import Model, ModelAuthor, ModelCapability
from fai_core.definitions.ai.model_providers.amazon_bedrock import AmazonBedrock
from fai_core.definitions.ai.model_providers.anthropic import Anthropic


class Claude(Model):
    author = ModelAuthor.ANTHROPIC
    providers = frozenset({Anthropic, AmazonBedrock})
    family = "claude"
    capabilities = frozenset({ModelCapability.THINKING, ModelCapability.PROMPT_CACHING})
    has_long_context_variant: ClassVar[bool] = False
    """Whether the model has a long-context variant. Its id defaults to the id plus `[1m]`."""

    @classmethod
    def _derived_id(cls) -> str:
        return f"{cls.family}-{cls.tier}-{cls.version.replace('.', '-')}"

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        if "long_context_id" not in cls.__dict__ and cls.has_long_context_variant:
            cls.long_context_id = f"{cls.id}[1m]"
