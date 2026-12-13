"""The model kind."""

from typing import ClassVar

from fai_core.definition import Definition
from fai_core.kinds.llm.model_provider import ModelProvider  # ruff: ignore[typing-only-first-party-import]


class Model(Definition):
    """The model itself, such as a specific LLM. A `ModelProvider` serves it.

    A model class inherits capabilities and traits from its parent model class.
    """

    provider: ClassVar[type[ModelProvider]]
