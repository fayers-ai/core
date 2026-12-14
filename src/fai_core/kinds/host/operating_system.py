"""The operating system kind."""

from typing import ClassVar

from fai_core.definition import Definition, KebabName


class OperatingSystem(KebabName, Definition):
    """An operating system that fai runs on.

    Attributes:
        supported: Whether core supports running on this system.
    """

    supported: ClassVar[bool] = True
