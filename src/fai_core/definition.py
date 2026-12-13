"""Base class every definition kind inherits."""

from typing import ClassVar

from fai_core.capability import Capability


class Definition:
    """A named definition with typed, inheritable attributes."""

    name: ClassVar[str]
    capabilities: ClassVar[frozenset[Capability]] = frozenset()

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        free_text = sorted(
            repr(item) for item in cls.capabilities if not isinstance(item, Capability)
        )
        if free_text:
            msg = f"{cls.__name__} capabilities must be Capability members: "
            raise TypeError(msg + ", ".join(free_text))
        inherited = (
            base.capabilities for base in cls.__bases__ if issubclass(base, Definition)
        )
        cls.capabilities = cls.capabilities.union(*inherited)

    @classmethod
    def has(cls, capability: Capability) -> bool:
        """Return whether this definition supports `capability`."""
        return capability in cls.capabilities
