"""The model kind."""

from enum import StrEnum
from typing import ClassVar

from fai_core.capability import Capability
from fai_core.definition import Definition, KebabName
from fai_core.kinds.llm.model_author import ModelAuthor
from fai_core.kinds.llm.model_provider import ModelProvider


class ModelCapability(Capability):
    """One user-visible behaviour a model supports."""

    THINKING = "thinking"
    PROMPT_CACHING = "prompt-caching"


class ModelTrait(StrEnum):
    """One way a model stands out. Engines pick a model by trait."""

    INSTRUCTION_FOLLOWING = "instruction-following"
    """Follows long, detailed instructions closely."""
    CODING = "coding"
    """Strong at writing and editing code."""
    FAST = "fast"
    """Responds quickly."""
    YAPPY = "yappy"
    """Produces long output."""
    PROSE = "prose"
    """Strong at natural-language writing."""
    THINKING_OFF = "thinking-off"
    """Runs with thinking off where the frontend has `THINKING_CONTROL`."""


class Model(KebabName, Definition):
    """The model itself, such as a specific LLM. One `ModelAuthor` released it. Any number of `ModelProvider`s serve it.

    A model class inherits capabilities and traits from its parent model class.
    """

    capability_type = ModelCapability
    traits: ClassVar[frozenset[ModelTrait]] = frozenset()
    """The traits the model has. A child class adds to its parents' traits."""
    author: ClassVar[ModelAuthor]
    """Who released the model. Engines use it to pick a reviewer from a different author."""
    providers: ClassVar[frozenset[type[ModelProvider]]]
    """The providers that serve the model. Discovery checks each is registered."""
    family: ClassVar[str]
    """The model family, such as claude."""
    tier: ClassVar[str]
    """The family tier, such as opus. Engines pick a model by tier."""
    version: ClassVar[str]
    id: ClassVar[str]
    """The id the provider serves the model under. A provider base class derives it from family, tier and version."""
    long_context_id: ClassVar[str | None] = None
    """The id of the long-context variant, if the model has one."""

    @classmethod
    def thinking_off(cls) -> bool:
        """Report whether the model runs with thinking off where the frontend has `THINKING_CONTROL`.

        Returns:
            Whether the model has the `THINKING_OFF` trait.
        """
        return ModelTrait.THINKING_OFF in cls.traits

    @classmethod
    def _derives_name(cls) -> bool:
        return "version" in cls.__dict__

    @classmethod
    def _derived_name(cls) -> str:
        return cls.id

    @classmethod
    def _derived_id(cls) -> str:
        """Derive the id the provider serves the model under. A provider base class overrides this.

        Raises:
            TypeError: The model has no provider base class that derives an id.
        """
        msg = f"{cls.__name__} must set id or inherit a base class that derives it"
        raise TypeError(msg)

    def __init_subclass__(cls) -> None:
        if "version" in cls.__dict__ and "id" not in cls.__dict__:
            cls.id = cls._derived_id()
        super().__init_subclass__()
        bad = sorted(repr(t) for t in cls.traits if not isinstance(t, ModelTrait))
        if bad:
            msg = f"{cls.__name__} traits must be ModelTrait members: " + ", ".join(bad)
            raise TypeError(msg)
        overlap = sorted(t for t in cls.traits if t in {c.value for c in ModelCapability})
        if overlap:
            msg = f"{cls.__name__} traits overlap capabilities: " + ", ".join(overlap)
            raise TypeError(msg)
        inherited = (base.traits for base in cls.__bases__ if issubclass(base, Model))
        cls.traits = cls.traits.union(*inherited)
        author = getattr(cls, "author", None)
        if author is not None and not isinstance(author, ModelAuthor):
            msg = f"{cls.__name__} author must be a ModelAuthor, got {author!r}"
            raise TypeError(msg)
        providers = getattr(cls, "providers", None)
        if providers is not None and not (
            isinstance(providers, frozenset)
            and all(isinstance(p, type) and issubclass(p, ModelProvider) for p in providers)
        ):
            msg = f"{cls.__name__} providers must be a frozenset of ModelProvider classes, got {providers!r}"
            raise TypeError(msg)
