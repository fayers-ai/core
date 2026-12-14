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
        if "long_context_id" not in cls.__dict__ and cls.has_long_context_variant:
            cls.long_context_id = f"{cls.id}[1m]"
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
