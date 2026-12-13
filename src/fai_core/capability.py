"""Capabilities a definition can declare, for kinds with no enum of their own."""

from enum import StrEnum
from typing import ClassVar


class Capability(StrEnum):
    """Base of every capability enum. It has no members, so each kind adds its own."""


class CommonCapability(Capability):
    """One user-visible behaviour a definition supports."""

    HOOKS = "hooks"
    SUBAGENTS = "subagents"
    CONDITIONAL_LOADING = "conditional-loading"
    ROLE_BUNDLES = "role-bundles"
    """The frontend loads a separate rule bundle per agent role."""
    THINKING = "thinking"
    PROMPT_CACHING = "prompt-caching"


class Capable:
    """Mixin for classes that declare typed capabilities, inherited from their bases."""

    capability_type: ClassVar[type[Capability]] = CommonCapability
    capabilities: ClassVar[frozenset[Capability]] = frozenset()

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        free_text = sorted(repr(item) for item in cls.capabilities if not isinstance(item, cls.capability_type))
        if free_text:
            msg = f"{cls.__name__} capabilities must be {cls.capability_type.__name__} members: "
            raise TypeError(msg + ", ".join(free_text))
        inherited = (base.capabilities for base in cls.__bases__ if issubclass(base, Capable))
        cls.capabilities = cls.capabilities.union(*inherited)

    @classmethod
    def has(cls, capability: Capability) -> bool:
        """Return whether this class supports `capability`."""
        return capability in cls.capabilities
