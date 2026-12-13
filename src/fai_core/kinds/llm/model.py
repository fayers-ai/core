"""The model kind."""

from typing import ClassVar

from fai_core.capability import Capability
from fai_core.definition import Definition, DerivedName
from fai_core.kinds.llm.model_provider import ModelProvider


class ModelCapability(Capability):
    """One user-visible behaviour a model supports."""

    THINKING = "thinking"
    PROMPT_CACHING = "prompt-caching"


class Model(DerivedName, Definition):
    """The model itself, such as a specific LLM. A `ModelProvider` serves it.

    A model class inherits capabilities and traits from its parent model class.
    """

    capability_type = ModelCapability
    provider: ClassVar[type[ModelProvider]]
    """The provider that serves the model. Discovery checks it is registered."""
    family: ClassVar[str]
    """The model family, such as claude. It prefixes the derived id."""
    tier: ClassVar[str]
    """The family tier, such as opus. Engines pick a model by tier."""
    version: ClassVar[str]
    id: ClassVar[str]
    """The id the provider serves the model under. Defaults to family, tier and version, such as claude-opus-5-5."""
    has_long_context_variant: ClassVar[bool] = False
    """Whether the model has a long-context variant. Its id defaults to the id plus `[1m]`."""
    long_context_id: ClassVar[str | None] = None
    """The id of the long-context variant. Set it to override the derived id."""

    @classmethod
    def _derives_name(cls) -> bool:
        return "version" in cls.__dict__

    @classmethod
    def _derived_name(cls) -> str:
        return cls.id

    def __init_subclass__(cls) -> None:
        if "version" in cls.__dict__ and "id" not in cls.__dict__:
            cls.id = f"{cls.family}-{cls.tier}-{cls.version.replace('.', '-')}"
        super().__init_subclass__()
        if "long_context_id" not in cls.__dict__ and cls.has_long_context_variant:
            cls.long_context_id = f"{cls.id}[1m]"
        provider = getattr(cls, "provider", None)
        if provider is not None and not (isinstance(provider, type) and issubclass(provider, ModelProvider)):
            msg = f"{cls.__name__} provider must be a ModelProvider class, got {provider!r}"
            raise TypeError(msg)
