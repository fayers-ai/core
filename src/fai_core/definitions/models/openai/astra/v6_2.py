"""The openai astra 6.2 model."""

from fai_core import ModelTrait
from fai_core.definitions.model_providers.openai import OpenAI
from fai_core.definitions.models.openai.astra.astra import OpenAIAstra


class OpenAIAstra62(OpenAIAstra):
    """The openai astra 6.2 model."""

    version = "6.2"
    id = f"{OpenAI.name}.gpt-6.2-astra"
    traits = frozenset({ModelTrait.PROSE})
