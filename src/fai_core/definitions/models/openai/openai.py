"""The traits every openai model shares."""

from fai_core import Model, ModelAuthor
from fai_core.definitions.model_providers.openai import OpenAI


class OpenAIModel(Model):
    author = ModelAuthor.OPENAI
    providers = frozenset({OpenAI})
    family = OpenAI.name
