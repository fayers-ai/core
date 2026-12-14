"""The code host kind."""

from fai_core.definition import Definition, KebabName


class CodeHost(KebabName, Definition):
    """A host for code repositories."""

    @classmethod
    def _derived_name(cls) -> str:
        """Return the lowercased class name, so `GitHub` is one word."""
        return cls.__name__.lower()
