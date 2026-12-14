"""The traits every openai astra model shares."""

from fai_core.definitions.models.levels import Frontier
from fai_core.definitions.models.openai.openai import OpenAIModel


class OpenAIAstra(OpenAIModel, Frontier):
    """An openai astra model."""

    tier = "astra"
