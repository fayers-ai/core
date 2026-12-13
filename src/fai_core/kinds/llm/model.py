"""The model kind."""

from typing import ClassVar

from fai_core.definition import Definition
from fai_core.kinds.llm.model_provider import ModelProvider


class Model(Definition):
    """The model itself, such as a specific LLM. A `ModelProvider` serves it.

    A model class inherits capabilities and traits from its parent model class.
    """

    provider: ClassVar[type[ModelProvider]]
    """The provider that serves the model. Discovery checks it is registered."""

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        provider = getattr(cls, "provider", None)
        if provider is not None and not (isinstance(provider, type) and issubclass(provider, ModelProvider)):
            msg = f"{cls.__name__} provider must be a ModelProvider class, got {provider!r}"
            raise TypeError(msg)
