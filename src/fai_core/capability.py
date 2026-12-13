"""Base capability enum and the `Capable` mixin that checks declared capabilities against a kind's enum."""

from enum import StrEnum
from typing import ClassVar


class Capability(StrEnum):
    """Base of every capability enum. It has no members, so each kind adds its own."""


class Capable:
    """Mixin for classes that declare typed capabilities, inherited from their bases."""

    capability_type: ClassVar[type[Capability]] = Capability
    capabilities: ClassVar[frozenset[Capability]] = frozenset()

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        base_only = cls.capability_type is Capability
        free_text = sorted(
            repr(item) for item in cls.capabilities if base_only or not isinstance(item, cls.capability_type)
        )
        if free_text:
            msg = f"{cls.__name__} capabilities must be {cls.capability_type.__name__} members: "
            raise TypeError(msg + ", ".join(free_text))
        inherited = (base.capabilities for base in cls.__bases__ if issubclass(base, Capable))
        cls.capabilities = cls.capabilities.union(*inherited)

    @classmethod
    def has(cls, capability: Capability) -> bool:
        """Return whether this class supports `capability`."""
        return capability in cls.capabilities
