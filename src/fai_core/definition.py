"""Base class every definition kind inherits."""

import re
from typing import ClassVar

from fai_core.capability import Capable


class Definition(Capable):
    """A named definition with typed, inheritable attributes."""

    name: ClassVar[str]


class DerivedName:
    """Mixin for kinds whose definitions take their name from the class name.

    A class without its own `name` gets its class name in kebab case, so `HerdrApp` is `herdr-app`.
    List it before `Definition` in the bases of a kind.
    """

    name: ClassVar[str]

    @classmethod
    def _derives_name(cls) -> bool:
        """Return whether this class gets a derived name. A kind overrides it to skip abstract classes."""
        return True

    @classmethod
    def _derived_name(cls) -> str:
        """Return the name a class without its own `name` gets. A kind overrides it for another source."""
        return re.sub(r"(?<!^)(?=[A-Z])", "-", cls.__name__).lower()

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        if "name" not in cls.__dict__ and cls._derives_name():
            cls.name = cls._derived_name()


class BrandedName(DerivedName):
    """Mixin for kinds whose definitions are brand names, so `GitHubIssues` is `github-issues`.

    A capital starts a new word only when at least three lowercase letters follow it.
    """

    @classmethod
    def _derives_name(cls) -> bool:
        """Return whether this class is a concrete definition. The mixin and a direct `Definition` kind stay unnamed."""
        return issubclass(cls, Definition) and Definition not in cls.__bases__

    @classmethod
    def _derived_name(cls) -> str:
        """Return the class name in kebab case, keeping a brand's inner capitals in one word."""
        return re.sub(r"(?<=[a-z])(?=[A-Z][a-z]{3})", "-", cls.__name__).lower()
