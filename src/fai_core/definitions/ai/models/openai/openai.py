"""The traits every openai model shares."""

from fai_core import Model, ModelAuthor
from fai_core.definitions.ai.model_providers.openai import OpenAI


class OpenAIModel(Model):
    author = ModelAuthor.OPENAI
    providers = frozenset({OpenAI})
    family = OpenAI.name

    @classmethod
    def _derived_id(cls) -> str:
        return f"{cls.family}.gpt-{cls.version}-{cls.tier}"
