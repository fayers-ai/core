"""The openai astra 6.2 model."""

from fai_core import ModelTrait
from fai_core.definitions.ai.models.openai.astra.astra import OpenAIAstra


class OpenAIAstra62(OpenAIAstra):
    """The openai astra 6.2 model."""

    version = "6.2"
    traits = frozenset({ModelTrait.PROSE})
