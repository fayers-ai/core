"""The operating system kind."""

from typing import ClassVar

from fai_core.definition import Definition


class OperatingSystem(Definition):
    """An operating system that fai runs on.

    Attributes:
        supported: Whether core supports running on this system.
    """

    supported: ClassVar[bool] = True

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        if "name" not in cls.__dict__:
            cls.name = cls.__name__.lower()
