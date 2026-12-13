"""The notifier kind."""

from fai_core.definition import Definition


class Notifier(Definition):
    """A channel that sends notifications."""

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        if "name" not in cls.__dict__:
            cls.name = cls.__name__.lower()
